"""Index one conversation and verifiable descendants. No command text or tool output."""
import argparse
from collections import Counter, deque
import json
import os
from pathlib import Path
import re
import runpy
import sys
from uuid import UUID

from stats import CMD_EXIT_RE, SESSIONS_DIR, nonzero_status

# Use the same content filters and compressed-log support as the project reader.
READER_PATH = Path(__file__).resolve().parents[2] / "0-retro/scripts/project_sessions.py"
reader = runpy.run_path(str(READER_PATH)) if READER_PATH.is_file() else None
READ_ERRORS = (OSError, UnicodeError, EOFError)
if reader and reader["_zstd"]:
    READ_ERRORS += (reader["_zstd"].ZstdError,)


def thread(value):
    try:
        return str(UUID(str(value)))
    except ValueError:
        return None


def as_dict(value):
    return value if isinstance(value, dict) else {}


def scan(path, sid, parent, read, agy=False):
    events, children, issues = [], set(), Counter()
    messages, mirrors, pending = Counter(), [], set()
    completed = set()
    bound = inherited = False
    conversation = None
    lines = 0

    def message(role, text, mirror=False):
        if role == "user":
            text = reader["user_body"](text)
        if role not in ("assistant", "user") or not text.strip():
            return
        key = (role, text)
        item = [lines, role]
        if read and read[0] == sid and int(read[1]) <= lines <= int(read[2]):
            item.append(text)
        if mirror:
            mirrors.append((key, item))
        else:
            messages[key] += 1
            events.append(item)

    def tool(name):
        events.append([lines, "call", name if isinstance(name, str) and re.fullmatch(r"[\w.:-]+", name) else "?"])

    def spawn(call_id, child):
        if child:
            pending.discard(call_id)
            if child not in children:
                children.add(child)
                events.append([lines, "child", child])

    def command(item):
        key = item.get("call_id") or item.get("id")
        if isinstance(key, str):
            if key in completed:
                return
            completed.add(key)
        code = item.get("exit_code")
        if type(code) is not int:
            events.append([lines, "command", None, "unknown"])
            return
        status = nonzero_status(item.get("command"), code, item.get("aggregated_output")) if code else "ok"
        events.append([lines, "command", code, status])

    with reader["open_jsonl"](path) as stream:
        for lines, raw in enumerate(stream, 1):
            if not raw.strip():
                continue
            try:
                row = as_dict(json.loads(raw))
            except ValueError:
                row = {}
            kind = row.get("type")
            if not isinstance(kind, str):
                issues["invalid_lines"] += 1
                continue
            if agy:
                current = row.get("conversationId")
                if current and conversation and current != conversation:
                    issues["mixed_conversations"] += 1
                    break
                conversation = current or conversation
                if kind in ("USER_INPUT", "PLANNER_RESPONSE"):
                    text = reader["body"](row.get("content"), {"text"})
                    if kind == "USER_INPUT" and text.startswith("<USER_REQUEST>"):
                        text = text[len("<USER_REQUEST>"):].partition("</USER_REQUEST>")[0]
                    message("user" if kind == "USER_INPUT" else "assistant", text)
                    calls = row.get("tool_calls", [])
                    if not isinstance(calls, list):
                        issues["invalid_calls"] += 1
                        continue
                    for call in calls:
                        name = as_dict(call).get("name")
                        tool(name)
                        if name == "invoke_subagent":
                            issues["unlinked_subagent"] += 1
                elif kind in ("RUN_COMMAND", "GENERIC"):
                    header = str(row.get("content", "")).partition("Command output:")[0]
                    code = CMD_EXIT_RE.search(header)
                    status = row.get("status")
                    result = status if status in ("DONE", "ERROR", "CANCELLED") else "unknown"
                    events.append([lines, "result", int(code[1]) if code else result])
                continue

            p = as_dict(row.get("payload"))
            typ = p.get("type")
            if kind == "session_meta":
                if bound:
                    inherited |= p.get("id") != sid
                    continue
                agent = as_dict(as_dict(p.get("source")).get("subagent"))
                link = as_dict(agent.get("thread_spawn")).get("parent_thread_id")
                if (p.get("id") != sid or agent.get("other") == "guardian"
                        or (parent and link != parent)):
                    return None
                bound = True
            if not bound:
                issues["missing_header"] += 1
                continue
            if inherited:
                if kind == "event_msg" and typ == "thread_settings_applied" and p.get("thread_id") == sid:
                    inherited = False
                continue
            if kind == "compacted" or (kind == "event_msg" and typ == "context_compacted"):
                events.append([lines, "compacted"])
            elif kind == "response_item":
                if typ == "message":
                    message(p.get("role"), reader["body"](p.get("content"), {"input_text", "output_text", "text"}))
                elif typ in ("function_call", "custom_tool_call"):
                    tool(p.get("name"))
                    if p.get("name") == "spawn_agent":
                        pending.add(str(p.get("call_id")))
                elif typ in ("function_call_output", "custom_tool_call_output"):
                    events.append([lines, "result"])
                    call_id = str(p.get("call_id"))
                    if call_id in pending:
                        data = p.get("output")
                        if isinstance(data, str):
                            try:
                                data = json.loads(data)
                            except ValueError:
                                data = {}
                        spawn(call_id, thread(as_dict(data).get("agent_id")))
            elif kind == "event_msg":
                if typ in ("user_message", "agent_message") and isinstance(p.get("message"), str):
                    message("user" if typ == "user_message" else "assistant", p["message"], True)
                elif typ == "collab_agent_spawn_end":
                    spawn(str(p.get("call_id")), thread(p.get("new_thread_id")))
                elif typ == "exec_command_end":
                    command(p)
                elif typ == "patch_apply_end":
                    events.append([lines, "patch", p.get("success") is True])
                elif typ == "item_completed":
                    item = as_dict(p.get("item"))
                    if item.get("type") == "CommandExecution":
                        command(item)
    if not agy and not bound:
        return None
    # Some clients store each utterance twice. Preserve actual repeated corrections.
    for key, event in mirrors:
        if messages[key]:
            messages[key] -= 1
        else:
            events.append(event)
    if inherited:
        issues["unresolved_fork"] += 1
    if pending:
        issues["unlinked_subagent"] += len(pending)
    if not any(e[1] in ("user", "assistant") for e in events):
        issues["no_dialogue"] += 1
    return dict(id=sid, parent=parent, lines=lines, events=sorted(events, key=lambda entry: entry[0]), issues=issues), children


def collect(transcript, read):
    root = "agy" if transcript else thread(os.environ.get("CODEX_THREAD_ID"))
    if reader is None:
        return dict(status="unavailable", issues={"missing_retro_reader": 1}, sessions=[])
    if not root:
        return dict(status="unavailable", issues={"missing_thread_id": 1}, sessions=[])
    sessions, issues, seen = [], Counter(), set()
    queue = deque([(root, None)])
    # Index names once. Never search unrelated conversation bodies by project or keyword.
    files = {}
    if not transcript:
        for folder in (SESSIONS_DIR, SESSIONS_DIR.parent / "archived_sessions"):
            for path in folder.rglob("rollout-*.jsonl*"):
                plain = path.with_suffix("") if path.suffix == ".zst" else path
                if plain.suffix != ".jsonl" or path.is_symlink() or (path != plain and plain.exists()):
                    continue
                key = plain.stem[-36:]
                files[key] = None if key in files else path
    while queue:
        sid, parent = queue.popleft()
        if sid in seen:
            continue
        seen.add(sid)
        path = transcript or files.get(sid)
        if not path:
            issues["missing_or_ambiguous_log"] += 1
            continue
        if path.suffix == ".zst" and reader["_zstd"] is None:
            issues["compressed_unread"] += 1
            continue
        try:
            result = scan(path, sid, parent, read, bool(transcript))
        except READ_ERRORS:
            issues["unreadable_log"] += 1
            continue
        if not result:
            issues["unverified_identity"] += 1
            continue
        record, children = result
        sessions.append(record)
        issues.update(record["issues"])
        queue.extend((child, sid) for child in sorted(children))
    return dict(status=("partial" if issues else "indexed") if sessions else "unavailable",
                issues=issues, sessions=sessions)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--transcript", type=Path, help="current Antigravity transcriptPath")
    parser.add_argument("--read", nargs=3, metavar=("ID", "FIRST", "LAST"),
                        help="only return dialogue text for this indexed line range")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if args.read:
        _, start, end = args.read
        if not start.isdecimal() or not end.isdecimal() or not 1 <= int(start) <= int(end):
            parser.error("expected an inclusive positive line range")
    report = collect(args.transcript, args.read)
    if args.read:
        for record in report["sessions"]:
            record["events"] = [e for e in record["events"] if e[1] in ("user", "assistant") and len(e) == 3]
        if not any(record["events"] for record in report["sessions"]):
            report["status"] = "unavailable"
            report["issues"]["no_matching_messages"] = 1
    print(json.dumps(report, ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
