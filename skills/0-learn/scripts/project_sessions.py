"""Collect project-scoped conversation text from local JSONL logs (read-only)."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from contextlib import nullcontext
from datetime import datetime, timezone
from functools import lru_cache, partial
import json
from math import ceil
import ntpath
import os
from pathlib import Path, PurePosixPath, PureWindowsPath
import posixpath
import sys

try:
    from compression import zstd as _zstd
except ImportError:
    _zstd = None

HAS_ZSTD = _zstd is not None
READ_ERRORS = (OSError, UnicodeError, EOFError)
if HAS_ZSTD:
    READ_ERRORS += (_zstd.ZstdError,)


def open_jsonl(path: Path):
    if path.name.endswith(".jsonl.zst"):
        return _zstd.open(path, "rt", encoding="utf-8-sig")
    return path.open(encoding="utf-8-sig")


def absolute_path(raw):
    if not isinstance(raw, str) or not raw:
        return None
    return _parse_path(raw)


@lru_cache(maxsize=128)
def _parse_path(raw):
    # A rollout repeats the same working directory across thousands of records.
    if PureWindowsPath(raw).is_absolute():
        return PureWindowsPath(ntpath.normpath(raw))
    if raw.startswith("/"):
        return PurePosixPath(posixpath.normpath(raw))
    return None


def in_project(raw, root):
    path = absolute_path(raw)
    return path is not None and path.is_relative_to(root)


def workspace_scope(paths, root):
    if not paths or not all(absolute_path(p) for p in paths):
        return None
    matches = {in_project(p, root) for p in paths}
    if len(matches) == 1:
        return min(paths)
    return None


def body(content, allowed):
    if isinstance(content, str):
        return content
    if not isinstance(content, list):
        return ""
    return "\n".join(c["text"] for c in content if isinstance(c, dict)
                     and c.get("type") in allowed and isinstance(c.get("text"), str))


def user_body(text):
    # Rollouts may bundle generated context and an actual prompt in one record.
    rest = text.strip()
    if rest.startswith("# AGENTS.md instructions") and "</INSTRUCTIONS>" in rest:
        rest = rest.partition("</INSTRUCTIONS>")[2].lstrip()
    for tag in ("environment_context", "turn_aborted"):
        if rest.startswith(f"<{tag}>") and f"</{tag}>" in rest:
            rest = rest.partition(f"</{tag}>")[2].lstrip()
    return rest


def instant(raw):
    try:
        dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        if dt.tzinfo:
            return dt.astimezone(timezone.utc)
    except (ValueError, TypeError, AttributeError, OverflowError):
        pass
    return None


def timestamp(raw):
    dt = instant(raw)
    return dt.isoformat() if dt else str(raw or "")


def boundary(value):
    dt = instant(value)
    if dt is None:
        raise argparse.ArgumentTypeError("expected ISO 8601 date and time with UTC offset")
    return dt


def scan(path, root, sessions, messages, issues, known_paths, guardians):
    sid = cwd = client = parent = None
    inherited = False
    guardian = False
    counts = Counter()
    event_turns = []
    recorded_text = Counter()
    bound = False
    claude_subagent_file = path.parent.name == "subagents" and path.name.startswith("agent-")
    file_agent_id = path.stem.removesuffix(".jsonl").removeprefix("agent-") if claude_subagent_file else ""
    agy = path.name in ("transcript.jsonl", "transcript_full.jsonl")
    if agy and path.parent.name == "logs" and path.parent.parent.name == ".system_generated":
        sid = path.parents[2].name
        client = "antigravity"
        cwd = known_paths.get(sid)

    with open_jsonl(path) as stream:
        for line in stream:
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except ValueError:
                issues["invalid_lines"] += 1
                continue
            if not isinstance(row, dict):
                issues["invalid_lines"] += 1
                continue
            kind = row.get("type")
            p = row.get("payload") or {}
            if not isinstance(p, dict):
                continue
            role = text = key = None
            if kind == "session_meta":
                if sid is None:
                    client, sid = "codex", p.get("id")
                    cwd = p.get("cwd")
                    source = p.get("source")
                    agent = source.get("subagent") if isinstance(source, dict) else None
                    guardian = isinstance(agent, dict) and agent.get("other") == "guardian"
                elif p.get("id") != sid:
                    inherited = True
            if client == "codex":
                if inherited:
                    if kind == "event_msg" and p.get("type") == "thread_settings_applied" and p.get("thread_id") == sid:
                        inherited = False
                    continue
                if kind == "turn_context" and "cwd" in p:
                    cwd = p["cwd"]
                if guardian:
                    if isinstance(sid, str) and sid and in_project(cwd, root):
                        guardians.add(sid)
                        return
                    continue
                if kind == "response_item" and p.get("type") == "message":
                    role = p.get("role")
                    text = body(p.get("content"), {"input_text", "output_text", "text"})
                    if role == "user":
                        text = user_body(text)
                elif kind == "event_msg" and p.get("type") in ("user_message", "agent_message"):
                    if isinstance(sid, str) and in_project(cwd, root) and isinstance(p.get("message"), str):
                        event_role = "user" if p["type"] == "user_message" else "assistant"
                        event_turns.append((row.get("timestamp"), event_role, p["message"]))
            elif not agy and isinstance(row.get("sessionId"), str):
                parent_sid = row["sessionId"]
                is_subagent = claude_subagent_file or row.get("isSidechain") is True
                if is_subagent:
                    agent_id = row.get("agentId") if isinstance(row.get("agentId"), str) and row.get("agentId") else file_agent_id
                    target_sid = agent_id or parent_sid
                    target_parent = parent_sid
                else:
                    target_sid = parent_sid
                    target_parent = None
                if (sid, parent) != (target_sid, target_parent):
                    cwd = known_paths.get(parent_sid)
                client, sid, parent = "claude", target_sid, target_parent
                if "cwd" in row:
                    cwd = row["cwd"]
                msg = row.get("message")
                if kind in ("user", "assistant") and isinstance(msg, dict) and not row.get("isMeta") and not row.get("isCompactSummary"):
                    role, key = kind, row.get("uuid")
                    text = body(msg.get("content"), {"text"})
            elif agy:
                client = "antigravity"
                new_id = row.get("conversationId")
                if new_id and new_id != sid:
                    sid, cwd = new_id, known_paths.get(new_id) if isinstance(new_id, str) else None
                if "workspacePaths" in row:
                    workspaces = row["workspacePaths"]
                    cwd = workspace_scope(workspaces, root) if isinstance(workspaces, list) else None
                elif "cwd" in row:
                    cwd = row["cwd"]
                role = {"USER_INPUT": "user", "PLANNER_RESPONSE": "assistant"}.get(kind)
                text = body(row.get("content"), {"text"})
                if role == "user" and text.startswith("<USER_REQUEST>") and "</USER_REQUEST>" in text:
                    text = text[len("<USER_REQUEST>"):text.index("</USER_REQUEST>")].strip()

            if role in ("user", "assistant") and text and not absolute_path(cwd):
                issues["unattributed_messages"] += 1
            if not isinstance(sid, str) or not sid or not in_project(cwd, root):
                continue
            bound = True
            session = (client, sid, parent)
            sessions.setdefault(session, [])
            if role not in ("user", "assistant") or not text or not text.strip():
                continue
            ts = timestamp(row.get("timestamp") or row.get("created_at"))
            signature = (ts, role, text)
            counts[signature] += 1
            recorded_text[role, text] += 1
            identity = (client, key) if isinstance(key, str) and key else (client, sid, parent, signature, counts[signature])
            messages.setdefault(identity, (session, {"time": ts, "role": role, "text": text}))
    for raw_time, role, text in event_turns:
        if recorded_text[role, text]:
            recorded_text[role, text] -= 1
            continue
        if text and isinstance(sid, str):
            ts = timestamp(raw_time)
            signature = (ts, role, text)
            counts[signature] += 1
            identity = (client, sid, parent, signature, counts[signature])
            messages.setdefault(identity, ((client, sid, parent), {"time": ts, "role": role, "text": text}))
    if not bound and not absolute_path(cwd):
        issues["unattributed_files"] += 1
    if inherited:
        issues["unresolved_fork_boundaries"] += 1


def defaults():
    home = Path.home()
    codex = Path(os.environ.get("CODEX_HOME") or home / ".codex")
    return [codex / "sessions", codex / "archived_sessions",
            Path(os.environ.get("CLAUDE_CONFIG_DIR") or home / ".claude") / "projects",
            *(home / ".gemini" / name / "brain" for name in
              ("antigravity", "antigravity-ide", "antigravity-cli"))]


def project_index(folder, root, sessions, issues):
    """Recover known IDs even if a transcript has disappeared."""
    locations = defaultdict(set)
    try:
        if folder.name == "brain":
            client = "antigravity"
            index = folder.parent / "cache" / "last_conversations.json"
            if index.is_file():
                mapping = json.loads(index.read_text(encoding="utf-8"))
                for cwd, sid in mapping.items():
                    if isinstance(sid, str) and absolute_path(cwd):
                        locations[sid].add(cwd)
        elif folder.name == "projects":
            client = "claude"
            index = folder.parent / "history.jsonl"
            if index.is_file():
                with index.open(encoding="utf-8") as stream:
                    for line in stream:
                        try:
                            row = json.loads(line)
                        except ValueError:
                            issues["invalid_index_lines"] += 1
                            continue
                        if isinstance(row, dict) and isinstance(row.get("sessionId"), str) and absolute_path(row.get("project")):
                            locations[row["sessionId"]].add(row["project"])
        else:
            return {}
    except (OSError, UnicodeError, ValueError, AttributeError):
        issues["unreadable_indexes"] += 1
    known = {}
    for sid, paths in locations.items():
        if any(in_project(p, root) for p in paths):
            sessions.setdefault((client, sid, None), [])
        known[sid] = workspace_scope(paths, root)
    return known


def scan_file(path, *, root, known_paths):
    sessions, messages, issues, guardians = {}, {}, Counter(), set()
    try:
        scan(path, root, sessions, messages, issues, known_paths, guardians)
    except READ_ERRORS:
        issues["unreadable_files"] += 1
    return sessions, messages, issues, guardians


def log_paths(folder, scanned, issues):
    def failed(_):
        issues["unreadable_directories"] += 1

    for directory, subdirs, names in os.walk(folder, onerror=failed):
        subdirs.sort()
        name_set = set(names)
        for name in sorted(names):
            if name == "transcript.jsonl" and "transcript_full.jsonl" in name_set:
                continue
            if name.endswith(".jsonl.zst"):
                if name[:-4] in name_set:
                    continue
                if not HAS_ZSTD:
                    issues["compressed_unread"] += 1
                    continue
            elif not name.endswith(".jsonl"):
                continue
            path = Path(directory, name).absolute()
            if path not in scanned:
                scanned.add(path)
                yield path


def use_parallel_scan(paths):
    if len(paths) < 64:
        return False
    # Windows spawn dominates small batches. Bound the extra metadata reads;
    # compressed size is not a reliable estimate of parsing work.
    if sys.platform != "win32" or len(paths) > 512:
        return True
    size = 0
    try:
        for path in paths:
            if path.suffix == ".zst":
                return True
            size += path.stat().st_size
            if size >= 8 * 1024 * 1024:
                return True
    except OSError:
        return True  # scan_file handles unreadable files and records the gap.
    return False


def collect(project, roots, *, workers=1, summary_only=False, since=None, until=None):
    windowed = since is not None or until is not None
    root = absolute_path(project) or absolute_path(str(Path(project).resolve()))
    sessions, seen, issues = {}, set(), Counter()
    scanned, guardians, available = set(), set(), []
    with ProcessPoolExecutor(max_workers=workers) if workers > 1 else nullcontext() as pool:
        for folder in roots:
            known_paths = project_index(folder, root, sessions, issues)
            if not folder.is_dir():
                continue
            available.append(str(folder))
            paths = list(log_paths(folder, scanned, issues))
            read = partial(scan_file, root=root, known_paths=known_paths)
            # Ordered results preserve first-seen UUIDs and equal-timestamp messages.
            if pool and use_parallel_scan(paths):
                # Each batch carries the directory index. Bound copies for large archives.
                chunk = max(8, ceil(len(paths) / (4 * workers))) if known_paths else 8
                results = pool.map(read, paths, chunksize=chunk)
            else:
                results = map(read, paths)
            for found, messages, problems, excluded in results:
                issues.update(problems)
                guardians.update(excluded)
                for key in found:
                    sessions.setdefault(key, [])
                for identity, (key, message) in messages.items():
                    if identity not in seen:
                        seen.add(identity)
                        if windowed:
                            dt = instant(message["time"])
                            if dt is None:
                                issues["undated_messages"] += 1
                                continue
                            if (since and dt < since) or (until and dt >= until):
                                continue
                        sessions[key].append(message)

    entries = []
    for (client, sid, parent), messages in sorted(sessions.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
        if windowed and not messages:
            continue
        messages.sort(key=lambda m: m["time"] or "~")
        entry = {"client": client, "id": sid, "messages": messages}
        if parent:
            entry["parent"] = parent
        entries.append(entry)
    result = {"project": str(root), "scanned_roots": available, "scanned_files": len(scanned), "found": len(entries),
            "with_text": sum(bool(e["messages"]) for e in entries),
            "excluded_guardians": len(guardians),
            "issues": dict(issues), "sessions": entries}
    if windowed:
        result["window"] = {"since": since and since.isoformat(), "until": until and until.isoformat()}
    if summary_only:
        result.update(summary_only=True, by_client=Counter(e["client"] for e in entries),
                      total_messages=0, total_chars=0)
        for entry in entries:
            messages = entry.pop("messages")
            chars = sum(len(m["text"]) for m in messages)
            users = sum(m["role"] == "user" for m in messages)
            first = last = ""
            for message in messages:
                time = message["time"]
                if not time:
                    continue
                try:
                    datetime.fromisoformat(time)
                except ValueError:
                    continue
                first = first or time
                last = time
            entry.update(message_count=len(messages), user_messages=users, assistant_messages=len(messages) - users,
                         chars=chars, first_time=first, last_time=last)
            result["total_messages"] += len(messages)
            result["total_chars"] += chars
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project")
    parser.add_argument("--logs", type=Path, action="append", help="explicit JSONL archive (repeatable)")
    parser.add_argument("--summary-only", action="store_true",
                        help="output session counts and metadata only, omitting conversation message text")
    parser.add_argument("--since", type=boundary, help="inclusive start (ISO 8601 with UTC offset)")
    parser.add_argument("--until", type=boundary, help="exclusive end (ISO 8601 with UTC offset)")
    args = parser.parse_args()
    if args.since and args.until and args.since >= args.until:
        parser.error("--since must precede --until")
    sys.stdout.reconfigure(encoding="utf-8")
    workers = min(6, os.cpu_count() or 1)
    print(json.dumps(collect(args.project, args.logs or defaults(), workers=workers, summary_only=args.summary_only,
                             since=args.since, until=args.until),
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
