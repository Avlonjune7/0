"""Index one conversation and verifiable descendants. No command text or tool output."""
import argparse
from bisect import bisect_left
from collections import Counter, deque
from datetime import datetime
import json
import os
from pathlib import Path
import re
import sys
from uuid import UUID

import project_sessions as reader
from stats import (
    CMD_EXIT_RE,
    LARGE_RESULT_CHARS,
    SESSIONS_DIR,
    CommandDiagnostics,
    completed_command,
    extract_skill_hits,
    nonzero_status,
)


def thread(value):
    try:
        return str(UUID(str(value)))
    except ValueError:
        return None


def as_dict(value):
    return value if isinstance(value, dict) else {}


def parse_timestamp(value) -> float | None:
    if not isinstance(value, str) or not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def merged_span_seconds(intervals: list[tuple[float, float]]) -> float | None:
    valid = sorted((start, end) for start, end in intervals if end >= start)
    if not valid:
        return None
    merged: list[list[float]] = []
    for start, end in valid:
        if not merged or start > merged[-1][1]:
            merged.append([start, end])
        else:
            merged[-1][1] = max(merged[-1][1], end)
    return round(sum(end - start for start, end in merged), 3)


def _normalize_reads(reads) -> dict[str, list[tuple[int, int]]]:
    if not reads:
        return {}
    if isinstance(reads, (list, tuple)) and len(reads) == 3 and not isinstance(reads[0], (list, tuple)):
        reads = [reads]
    grouped: dict[str, list[tuple[int, int]]] = {}
    for entry in reads:
        sid, start, end = entry
        grouped.setdefault(str(sid), []).append((int(start), int(end)))
    return grouped


def scan(path, sid, parent, read, agy=False, *, collect_stats=False):
    events, children, issues = [], set(), Counter()
    messages, mirrors, pending = Counter(), [], set()
    completed = set()
    bound = inherited = False
    conversation = None
    lines = 0
    read_ranges = _normalize_reads(read).get(sid, ())

    peak_in = total_in = total_out = 0
    cached_in = None
    commands = failed_cmds = subagent_calls = tool_calls = 0
    result_chars = large_results = large_chars = 0
    duration_ms = 0
    diagnostics = CommandDiagnostics()
    skill_hits: dict[str, int] = {}
    agy_totals: dict[str, int] = {}
    agy_paired_inputs = True
    spans: list[tuple[float, float]] = []
    agy_start = None

    def in_read_range(line_no: int) -> bool:
        return any(start <= line_no <= end for start, end in read_ranges)

    def message(role, text, mirror=False):
        if role == "user":
            text = reader.user_body(text)
        if role not in ("assistant", "user") or not text.strip():
            return
        key = (role, text)
        item = [lines, role]
        if in_read_range(lines):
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
        nonlocal commands, failed_cmds
        code = item.get("exit_code")
        if collect_stats:
            commands += 1
        if type(code) is not int:
            events.append([lines, "command", None, "unknown"])
            return
        if collect_stats:
            failed_cmds += int(code != 0)
            diagnostics.observe(item, code)
        status = nonzero_status(item.get("command"), code, item.get("aggregated_output")) if code else "ok"
        events.append([lines, "command", code, status])

    with reader.open_jsonl(path) as stream:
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
                if collect_stats:
                    ts = parse_timestamp(row.get("timestamp"))
                    if kind == "USER_INPUT":
                        agy_start = ts
                    elif (kind in ("PLANNER_RESPONSE", "RUN_COMMAND") and agy_start is not None
                          and ts is not None and ts >= agy_start):
                        spans.append((agy_start, ts))
                        agy_start = ts
                if kind in ("USER_INPUT", "PLANNER_RESPONSE"):
                    text = reader.body(row.get("content"), {"text"})
                    if kind == "USER_INPUT" and text.startswith("<USER_REQUEST>"):
                        text = text[len("<USER_REQUEST>"):].partition("</USER_REQUEST>")[0]
                    message("user" if kind == "USER_INPUT" else "assistant", text)
                    if collect_stats and kind == "PLANNER_RESPONSE":
                        step_in = 0
                        input_fields = 0
                        for field in ("input_tokens", "cache_read_tokens", "output_tokens"):
                            value = row.get(field)
                            if type(value) is int and value >= 0:
                                agy_totals[field] = agy_totals.get(field, 0) + value
                                if field in ("input_tokens", "cache_read_tokens"):
                                    step_in += value
                                    input_fields += 1
                        if input_fields == 1:
                            agy_paired_inputs = False
                        peak_in = max(peak_in, step_in)
                    calls = row.get("tool_calls", [])
                    if not isinstance(calls, list):
                        issues["invalid_calls"] += 1
                        continue
                    for call in calls:
                        cdict = as_dict(call)
                        name = cdict.get("name")
                        tool(name)
                        if collect_stats:
                            tool_calls += 1
                            if name == "invoke_subagent":
                                subagent_calls += 1
                            elif name == "run_command":
                                commands += 1
                            extract_skill_hits(json.dumps(cdict.get("args", ""), ensure_ascii=False), skill_hits)
                        if name == "invoke_subagent":
                            issues["unlinked_subagent"] += 1
                elif kind in ("RUN_COMMAND", "GENERIC"):
                    header = str(row.get("content", "")).partition("Command output:")[0]
                    code = CMD_EXIT_RE.search(header)
                    status = row.get("status")
                    result = status if status in ("DONE", "ERROR", "CANCELLED") else "unknown"
                    events.append([lines, "result", int(code[1]) if code else result])
                    if collect_stats and ((code and code[1] != "0") or (kind == "RUN_COMMAND" and status == "ERROR")):
                        failed_cmds += 1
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
                    message(p.get("role"), reader.body(p.get("content"), {"input_text", "output_text", "text"}))
                elif typ in ("function_call", "custom_tool_call"):
                    tool(p.get("name"))
                    if p.get("name") == "spawn_agent":
                        pending.add(str(p.get("call_id")))
                        if collect_stats:
                            subagent_calls += 1
                    if collect_stats:
                        tool_calls += 1
                        args_val = p.get("arguments")
                        extract_skill_hits(
                            args_val if isinstance(args_val, str) else json.dumps(p, ensure_ascii=False),
                            skill_hits,
                        )
                elif typ in ("function_call_output", "custom_tool_call_output"):
                    events.append([lines, "result"])
                    if collect_stats:
                        output = p.get("output")
                        if isinstance(output, str):
                            size = len(output)
                        elif isinstance(output, list):
                            size = sum(
                                len(item["text"]) for item in output
                                if isinstance(item, dict) and isinstance(item.get("text"), str)
                            )
                        else:
                            size = None
                        if size is not None:
                            result_chars += size
                            if size > LARGE_RESULT_CHARS:
                                large_results += 1
                                large_chars += size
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
                elif item := completed_command(p, completed):
                    command(item)
                elif typ == "item_completed" and p.get("thread_id") == sid:
                    # Newer Codex returns only a task name. The start item carries the child UUID.
                    item = as_dict(p.get("item"))
                    call_id = item.get("id")
                    if (item.get("type") == "SubAgentActivity" and item.get("kind") == "started"
                            and isinstance(call_id, str) and call_id and call_id in pending):
                        child = thread(item.get("agent_thread_id"))
                        if child and child != sid:
                            spawn(call_id, child)
                elif typ == "patch_apply_end":
                    events.append([lines, "patch", p.get("success") is True])
                elif collect_stats and typ == "task_complete":
                    duration = p.get("duration_ms")
                    if type(duration) in (int, float) and 0 <= duration < float("inf"):
                        duration_ms += duration
                        end = parse_timestamp(row.get("timestamp"))
                        if end is not None:
                            spans.append((end - duration / 1000, end))
            elif collect_stats and kind == "token_usage_record":
                usage = p.get("usage") or {}
                if isinstance(usage, dict) and type(peak := usage.get("input_tokens")) is int:
                    peak_in = max(peak_in, peak)
                tu = p.get("thread_token_usage") or {}
                if isinstance(tu, dict):
                    if isinstance(inputs := tu.get("input_tokens"), int) and inputs >= total_in:
                        total_in = inputs
                        cached = tu.get("cached_input_tokens")
                        cached_in = cached if isinstance(cached, int) and 0 <= cached <= inputs else None
                    if type(output_tokens := tu.get("output_tokens")) is int:
                        total_out = max(total_out, output_tokens)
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

    record = dict(id=sid, parent=parent, lines=lines, events=sorted(events, key=lambda entry: entry[0]), issues=issues)
    if collect_stats:
        if agy:
            agy_in = agy_totals.get("input_tokens", 0) + agy_totals.get("cache_read_tokens", 0)
            agy_cache = (agy_totals["cache_read_tokens"] / agy_in * 100) if agy_in and agy_paired_inputs else None
            metrics = {
                "id": sid,
                "parent": parent,
                "totals": agy_totals,
                "peak_k": peak_in / 1000,
                "in_k": agy_in / 1000,
                "uncached_in": agy_totals.get("input_tokens") if agy_paired_inputs and agy_totals else None,
                "cache_pct": agy_cache,
                "out_tok": agy_totals.get("output_tokens"),
                "tools": tool_calls,
                "cmds": commands,
                "fail": failed_cmds,
                "agents": subagent_calls,
                "sec": merged_span_seconds(spans),
                "skill_hits": skill_hits,
            }
        else:
            cache_pct = (cached_in / total_in * 100) if total_in and cached_in is not None else None
            metrics = {
                "id": sid,
                "parent": parent,
                "incomplete": bool(inherited),
                "peak_k": peak_in / 1000,
                "in_k": total_in / 1000,
                "uncached_in": total_in - cached_in if cached_in is not None else None,
                "cache_pct": cache_pct,
                "out_tok": total_out,
                "tools": tool_calls,
                "result_chars": result_chars,
                "large_results": large_results,
                "large_chars": large_chars,
                "cmds": commands,
                "fail": failed_cmds,
                **diagnostics.counts,
                "agents": subagent_calls,
                "sec": duration_ms / 1000,
                "skill_hits": skill_hits,
            }
        metrics["spans"] = spans
        record["_metrics"] = metrics
    return record, children


def _summarize_chain_stats(records: list[dict]) -> dict:
    metrics_list = [r.pop("_metrics") for r in records if "_metrics" in r]
    main_metrics = next((m for m in metrics_list if m["parent"] is None), None)
    subagents = [m for m in metrics_list if m["parent"] is not None]
    valid_subs = [m for m in subagents if not m.get("incomplete")]

    intervals = [span for m in metrics_list for span in m.pop("spans")]
    wall_sec = merged_span_seconds(intervals)
    agent_times = [m["sec"] for m in metrics_list if isinstance(m.get("sec"), (int, float))]
    agent_sum_sec = round(sum(agent_times), 3) if agent_times else None

    sub_summary = None
    if subagents:
        sub_in_k = round(sum(m["in_k"] for m in valid_subs), 3)
        sub_uncached = (
            sum(m["uncached_in"] for m in valid_subs)
            if valid_subs and all(m["uncached_in"] is not None for m in valid_subs)
            else None
        )
        sub_out = (
            sum(m["out_tok"] for m in valid_subs)
            if valid_subs and all(m["out_tok"] is not None for m in valid_subs)
            else None
        )
        sub_summary = {
            "count": len(subagents),
            "incomplete": len(subagents) - len(valid_subs),
            "in_k": sub_in_k,
            "uncached_in": sub_uncached,
            "out_tok": sub_out,
            "tools": sum(m["tools"] for m in valid_subs),
            "cmds": sum(m["cmds"] for m in valid_subs),
            "fail": sum(m["fail"] for m in valid_subs),
            "sec": round(sum(m["sec"] for m in valid_subs if isinstance(m.get("sec"), (int, float))), 3),
        }

    return {
        "main": main_metrics,
        "subagents": subagents,
        "subagents_total": sub_summary,
        "wall_sec": wall_sec,
        "agent_sum_sec": agent_sum_sec,
        "cpu_sum_sec": agent_sum_sec,  # Legacy key, never a measure of CPU consumption.
    }


def collect(transcript, read, *, include_stats=False):
    root = "agy" if transcript else thread(os.environ.get("CODEX_THREAD_ID"))
    if not root:
        return dict(status="unavailable", issues={"missing_thread_id": 1}, sessions=[])
    sessions, issues, seen = [], Counter(), set()
    queue = deque([(root, None)])
    # Index names once. Never search unrelated conversation bodies by project or keyword.
    files = {}
    if not transcript:
        for folder in (SESSIONS_DIR, SESSIONS_DIR.parent / "archived_sessions"):
            if not folder.exists():
                continue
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
        if path.suffix == ".zst" and not reader.has_zstd():
            issues["compressed_unread"] += 1
            continue
        try:
            result = scan(path, sid, parent, read, bool(transcript), collect_stats=include_stats)
        except reader.READ_ERRORS:
            issues["unreadable_log"] += 1
            continue
        if not result:
            issues["unverified_identity"] += 1
            continue
        record, children = result
        sessions.append(record)
        issues.update(record["issues"])
        queue.extend((child, sid) for child in sorted(children))
    report = dict(
        status=("partial" if issues else "indexed") if sessions else "unavailable",
        issues=issues,
        sessions=sessions,
    )
    if include_stats and sessions:
        report["stats"] = _summarize_chain_stats(sessions)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--transcript", type=Path, help="current Antigravity transcriptPath")
    parser.add_argument(
        "--read",
        action="append",
        nargs=3,
        metavar=("ID", "FIRST", "LAST"),
        help="only return dialogue text for indexed line range(s); repeatable",
    )
    parser.add_argument(
        "--stats",
        action="store_true",
        help="include separated main/subagent stats and merged task duration excluding gaps between turns",
    )
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if args.read:
        for _, start, end in args.read:
            if not start.isdecimal() or not end.isdecimal() or not 1 <= int(start) <= int(end):
                parser.error("expected an inclusive positive line range")
    report = collect(args.transcript, args.read, include_stats=args.stats)
    if args.read:
        # Check each request against the final dialogue after inherited and mirrored events are removed.
        lines = {}
        for record in report["sessions"]:
            record["events"] = [e for e in record["events"] if e[1] in ("user", "assistant") and len(e) == 3]
            lines[record["id"]] = [e[0] for e in record["events"]]
        missing = []
        for i, (sid, start, end) in enumerate(args.read, 1):
            available = lines.get(sid, ())
            pos = bisect_left(available, int(start))
            if pos == len(available) or available[pos] > int(end):
                missing.append(i)
        if missing:
            report["status"] = "partial" if any(lines.values()) else "unavailable"
            report["issues"]["no_matching_messages"] = len(missing)
            report["unmatched_reads"] = missing
    print(json.dumps(report, ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
