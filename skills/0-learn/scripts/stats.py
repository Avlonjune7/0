"""Summarize the current Codex thread, an explicit Antigravity transcript, or a Codex trend."""
import argparse
from collections import Counter
import hashlib
import json
import os
import re
import sys
from pathlib import Path
from uuid import UUID

import project_sessions as reader
from skill_catalog import SKILLS

SKILL_REF_RE = re.compile(r"(?:^|[/\\\"'\s])skills[/\\]((?:0|me)-[a-z0-9-]+)[/\\](SKILL\.md|references[/\\][\w.-]+\.md)", re.I)
CMD_EXIT_RE = re.compile(r"^Command exited with code (-?\d+)\.?\s*$", re.M)
LARGE_RESULT_CHARS = 8000
ANSI_CSI_RE = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
ENV_DIAGNOSTIC_RE = re.compile(
    r"^\s*(?:"
    r"(?:\S+: )?The term '[^'\r\n]+' is not recognized as (?:the name|a name) of a cmdlet"
    r"|(?:\+\s*)?FullyQualifiedErrorId\s*:\s*CommandNotFoundException\s*$"
    r"|(?:\S+\s*[:：]\s*)?无法将[“'][^”'\r\n]+[”']项识别为\s*cmdlet"
    r"|(?:bash|zsh|sh|/bin/(?:ba)?sh): (?:line \d+: )?[^\r\n]+: command not found\s*$"
    r"|zsh: command not found: [^\r\n]+"
    r"|'[^'\r\n]+' is not recognized as an internal or external command"
    r"|ParserError\s*:"
    r")",
    re.IGNORECASE | re.MULTILINE,
)


def command_args(command: object) -> list[str]:
    if isinstance(command, list) and all(isinstance(arg, str) for arg in command):
        args = command
    elif isinstance(command, str):
        args = [command]
    else:
        return []
    # The event can carry either an argv or a shell's single script argument.
    if not args:
        return []
    program = args[0].replace("\\", "/").rsplit("/", 1)[-1].lower().removesuffix(".exe")
    if program in ("pwsh", "powershell", "bash", "sh", "zsh") and len(args) >= 3:
        if args[-2].lower() not in ("-c", "-lc", "-command"):
            return []
        script = args[-1]
    elif len(args) == 1:
        script = args[0]
    else:
        return args
    # Compound commands and quoted switches need a real parser. Leave them unclassified.
    return script.split() if not re.search(r"""[\r\n|;&<>$()`"'\\]""", script) else []


def nonzero_status(command: object, code: int, output: object) -> str:
    if isinstance(output, str):
        sample = output if len(output) <= 8192 else output[:4096] + "\n" + output[-4096:]
        if ENV_DIAGNOSTIC_RE.search(ANSI_CSI_RE.sub("", sample)):
            return "env_fail"
    args = command_args(command)
    if code == 1 and args:
        program = args[0].replace("\\", "/").rsplit("/", 1)[-1].lower().removesuffix(".exe")
        if program in ("rg", "grep") and isinstance(output, str) and not output.strip():
            return "known_status"
        if program == "git" and args[1:2] == ["diff"]:
            options = args[2:args.index("--") if "--" in args else len(args)]
            if {"--quiet", "--exit-code", "--no-index"}.intersection(options):
                return "known_status"
    return "unknown_fail"


def completed_command(event: dict, seen: set[str]) -> dict | None:
    """Codex can report the same execution through two event formats."""
    if event.get("type") == "exec_command_end":
        item = event
    elif event.get("type") == "item_completed":
        item = event.get("item")
        if not isinstance(item, dict) or item.get("type") != "CommandExecution":
            return None
    else:
        return None
    key = item.get("call_id") or item.get("id")
    if isinstance(key, str) and key:
        if key in seen:
            return None
        seen.add(key)
    return item


class CommandDiagnostics:
    def __init__(self) -> None:
        self.counts = dict.fromkeys(("env_fail", "known_status", "unknown_fail", "repeat_fail", "repeat_read"), 0)
        self.failures: set[tuple[bytes, int]] = set()
        self.reads: set[tuple[bytes, bytes]] = set()

    def observe(self, item: dict, code: int) -> None:
        command = item.get("command")
        output = item.get("aggregated_output")
        category = nonzero_status(command, code, output) if code else None
        if category:
            self.counts[category] += 1
        cwd = item.get("cwd")
        if (not command or not cwd or item.get("source") in ("unified_exec_interaction", "user_shell")
                or (code and category == "known_status")):
            return
        parsed = item.get("parsed_cmd")
        read = (code == 0 and isinstance(output, str) and bool(output)
                and isinstance(parsed, list) and len(parsed) == 1
                and isinstance(parsed[0], dict) and parsed[0].get("type") == "read" and parsed[0].get("path"))
        if not code and not read:
            return
        # Fingerprints are session-local. Never report command text, paths or output.
        scope = hashlib.sha256(json.dumps([cwd, command], sort_keys=True).encode()).digest()
        if code:
            key = (scope, code)
            if key in self.failures:
                self.counts["repeat_fail"] += 1
            self.failures.add(key)
        elif read:
            read_key = (scope, hashlib.sha256(output.encode(errors="replace")).digest())
            if read_key in self.reads:
                self.counts["repeat_read"] += 1
            self.reads.add(read_key)


def extract_skill_hits(text: str, hits: dict[str, int]) -> None:
    if not text:
        return
    for skill, rel in SKILL_REF_RE.findall(text):
        skill = skill.lower()
        if skill not in SKILLS:
            continue
        key = f"{skill}/{rel.replace(chr(92), '/')}"
        hits[key] = hits.get(key, 0) + 1


def all_skill_references() -> list[str]:
    skills_dir = Path(__file__).resolve().parents[2]
    return sorted(f"{name}/references/{p.name}" for name in SKILLS
                  for p in (skills_dir / name / "references").glob("*.md"))


class TokenUsage:
    """Codex uses cumulative counters, Antigravity per-response deltas."""
    FIELDS = ("input_tokens", "cache_read_tokens", "output_tokens")

    def __init__(self, *, agy=False):
        self.inputs = self.peak = self.outputs = None
        self.cached = None
        self.totals = {} if agy else None
        self.paired = True

    def codex(self, payload):
        step = payload.get("usage")
        if isinstance(step, dict) and type(peak := step.get("input_tokens")) is int and peak >= 0:
            self.peak = max(self.peak or 0, peak)
        total = payload.get("thread_token_usage")
        if not isinstance(total, dict):
            return
        # Never subtract a cached count from a different cumulative record.
        if type(n := total.get("input_tokens")) is int and n >= (self.inputs or 0):
            self.inputs = n
            cached = total.get("cached_input_tokens")
            self.cached = cached if type(cached) is int and 0 <= cached <= n else None
        if type(n := total.get("output_tokens")) is int and n >= 0:
            self.outputs = max(self.outputs or 0, n)

    def antigravity(self, row):
        values = {k: v for k in self.FIELDS if type(v := row.get(k)) is int and v >= 0}
        for key, value in values.items():
            self.totals[key] = self.totals.get(key, 0) + value
        self.paired &= ("input_tokens" in values) == ("cache_read_tokens" in values)
        step = values.get("input_tokens", 0) + values.get("cache_read_tokens", 0)
        if "input_tokens" in values or "cache_read_tokens" in values:
            self.peak = max(self.peak or 0, step)
            self.inputs = (self.inputs or 0) + step
        self.cached = self.totals.get("cache_read_tokens") if self.paired else None
        self.outputs = self.totals.get("output_tokens")

    def metrics(self):
        return {
            **({"totals": self.totals} if self.totals is not None else {}),
            "peak_k": self.peak / 1000 if self.paired and self.peak is not None else None,
            "in_k": self.inputs / 1000 if self.paired and self.inputs is not None else None,
            "uncached_in": self.inputs - self.cached if self.cached is not None else None,
            "cache_pct": self.cached / self.inputs * 100 if self.inputs and self.cached is not None else None,
            "out_tok": self.outputs,
        }


def complete_sum(rows, field):
    values = [r[field] for r in rows]
    return sum(values) if values and None not in values else None


def analyze_file(path: Path, project_filter: str = "", expected_id=None) -> dict | None:
    usage = TokenUsage()
    commands = failed_cmds = subagents = tool_calls = 0
    result_chars = large_results = large_chars = 0
    diagnostics = CommandDiagnostics()
    thread_id = None
    completed = set()
    replaying_parent = False
    duration_ms = None
    project = None
    root = reader.absolute_path(project_filter)
    skill_hits: dict[str, int] = {}
    try:
        with reader.open_jsonl(path) as fh:
            for line in fh:
                if not line.strip():
                    continue
                obj = json.loads(line)
                if not isinstance(obj, dict):
                    continue
                typ = obj.get("type")
                pay = obj.get("payload")
                if not isinstance(pay, dict):
                    continue
                if typ == "session_meta":
                    if thread_id is None:
                        if reader.subagent(pay).get("other") == "guardian":
                            return None
                        thread_id = pay.get("id")
                        if expected_id and thread_id != expected_id:
                            return {"issue": "unverified_identity"}
                    elif pay.get("id") != thread_id:
                        replaying_parent = True
                if replaying_parent:
                    if (typ == "event_msg" and pay.get("type") == "thread_settings_applied"
                            and pay.get("thread_id") == thread_id):
                        replaying_parent = False
                    continue
                if typ in ("session_meta", "turn_context"):
                    cwd = pay.get("cwd")
                    if not isinstance(cwd, str) or not cwd:
                        continue
                    name = Path(cwd.replace("\\", "/")).name
                    # Counters are cumulative for the whole thread, never split a mixed session.
                    if root:
                        if not reader.in_project(cwd, root):
                            return None
                        name = root.name
                    elif project_filter and name.casefold() != project_filter.casefold():
                        return None
                    project = project or name
                elif typ == "response_item":
                    pt = pay.get("type")
                    if pt in ("function_call", "custom_tool_call"):
                        tool_calls += 1
                        if pay.get("name") == "spawn_agent":
                            subagents += 1
                        args_val = pay.get("arguments")
                        extract_skill_hits(args_val if isinstance(args_val, str) else json.dumps(pay, ensure_ascii=False), skill_hits)
                    elif pt in ("function_call_output", "custom_tool_call_output"):
                        output = pay.get("output")
                        if isinstance(output, str):
                            size = len(output)
                        elif isinstance(output, list):
                            size = sum(len(item["text"]) for item in output
                                       if isinstance(item, dict) and isinstance(item.get("text"), str))
                        else:
                            continue
                        result_chars += size
                        if size > LARGE_RESULT_CHARS:
                            large_results += 1
                            large_chars += size
                elif typ == "event_msg":
                    et = pay.get("type")
                    if item := completed_command(pay, completed):
                        commands += 1
                        code = item.get("exit_code")
                        if type(code) is int:
                            failed_cmds += int(code != 0)
                            diagnostics.observe(item, code)
                    elif et == "task_complete":
                        duration = pay.get("duration_ms")
                        if type(duration) in (int, float) and 0 <= duration < float("inf"):
                            duration_ms = (duration_ms or 0) + duration
                elif typ == "token_usage_record":
                    usage.codex(pay)
    except reader.READ_ERRORS:
        return {"issue": "unreadable_log"}
    except ValueError:
        return {"issue": "invalid_json"}

    if expected_id and thread_id != expected_id:
        return {"issue": "unverified_identity"}
    if replaying_parent:
        return {"status": "incomplete", "issue": "unresolved_fork"}
    if project_filter and not project:
        return None
    if usage.inputs is None and usage.outputs is None and not tool_calls and not commands:
        return None
    return {
        "time": path.stem[8:24].replace("T", " "),
        "project": project or "-",
        **usage.metrics(),
        "tools": tool_calls,
        "result_chars": result_chars,
        "large_results": large_results,
        "large_chars": large_chars,
        "cmds": commands,
        "fail": failed_cmds,
        **diagnostics.counts,
        "agents": subagents,
        "sec": duration_ms / 1000 if duration_ms is not None else None,
        "skill_hits": skill_hits,
    }


def analyze_antigravity_transcript(path: Path) -> dict | None:
    usage = TokenUsage(agy=True)
    tools = cmds = fail = subagents = 0
    skill_hits: dict[str, int] = {}
    with path.open(encoding="utf-8-sig") as log:
        for line in log:
            if not line.strip():
                continue
            record = json.loads(line)
            if not isinstance(record, dict):
                continue
            rtype = record.get("type")
            if rtype == "PLANNER_RESPONSE":
                usage.antigravity(record)
                calls = record.get("tool_calls")
                if isinstance(calls, list):
                    tools += len(calls)
                    for call in calls:
                        if not isinstance(call, dict):
                            continue
                        cname = call.get("name")
                        if cname == "invoke_subagent":
                            subagents += 1
                        elif cname == "run_command":
                            cmds += 1
                        extract_skill_hits(json.dumps(call.get("args", ""), ensure_ascii=False), skill_hits)
            elif rtype in ("RUN_COMMAND", "GENERIC"):
                content = record.get("content")
                header = content.partition("Command output:")[0] if isinstance(content, str) else ""
                match = CMD_EXIT_RE.search(header)
                if (match and match.group(1) != "0") or (rtype == "RUN_COMMAND" and record.get("status") == "ERROR"):
                    fail += 1
    if not usage.totals:
        return None
    return {
        **usage.metrics(),
        "tools": tools,
        "cmds": cmds,
        "fail": fail,
        "agents": subagents,
        "skill_hits": skill_hits,
    }


def print_skill_hits(
    hits: dict[str, int],
    show_cold: bool = False,
    scope: str = "tool-arg refs only; excludes slash-injected prompts",
) -> None:
    if hits:
        print(f"[Skill/Reference Hits] ({scope})")
        for k, v in sorted(hits.items(), key=lambda kv: (-kv[1], kv[0])):
            print(f"- {k}: {v}")
    if show_cold:
        cold = [ref for ref in all_skill_references() if hits.get(ref, 0) == 0]
        if cold:
            print(f"Cold references (0 hits): {', '.join(cold)}")


def print_antigravity_metrics(path: Path, *, as_json: bool = False) -> None:
    fields = TokenUsage.FIELDS
    try:
        data = analyze_antigravity_transcript(path)
    except (OSError, ValueError) as error:
        print(json.dumps({"mode": "antigravity", "status": "error", "error": type(error).__name__})
              if as_json else f"Skipping Antigravity metrics: {type(error).__name__}")
        return
    if not data:
        print(json.dumps({"mode": "antigravity", "status": "empty", "metrics": None})
              if as_json else "No recorded Antigravity token metrics; skipping statistics.")
        return
    scope = "Antigravity tool-arg refs only; excludes slash-injected prompts"
    if as_json:
        print(json.dumps({"mode": "antigravity", "status": "ok", "metrics": data,
                          "skill_hits_scope": scope}))
        return
    totals = data["totals"]
    print("[Antigravity transcript: recorded token totals]")
    parts = [f"{field}={totals.get(field, 'N/A')}" for field in fields]
    if data["cache_pct"] is not None:
        parts.append(f"cache_pct={data['cache_pct']:.1f}%")
    if data["peak_k"] is not None:
        parts.append(f"peak_k={data['peak_k']:.1f}")
    parts.append(f"tools={data['tools']}")
    parts.append(f"cmds_fail={data['cmds']}/{data['fail']}")
    parts.append(f"subagents={data['agents']}")
    print(" ".join(parts))
    print("[Command diagnostics] n/a for Antigravity transcripts")
    print_skill_hits(
        data["skill_hits"],
        show_cold=False,
        scope=scope,
    )


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("-n", "--limit", type=int, help="analyze this many recent Codex sessions instead of the current one")
    mode.add_argument("--transcript", type=Path, help="Antigravity transcriptPath supplied for the current conversation")
    ap.add_argument("--project", type=str, default="", help="exact directory name or absolute project root (including subdirectories)")
    ap.add_argument("--sessions-dir", type=Path, help="only search this log directory instead of active and archived sessions")
    ap.add_argument("--json", action="store_true", dest="as_json", help="output metrics as JSON instead of formatted text")
    args = ap.parse_args()

    def empty(message):
        print(json.dumps({"mode": "codex", "status": "empty", "sessions": []}) if args.as_json else message)
        return 0

    if args.transcript is not None:
        if args.project:
            ap.error("--project applies only to Codex sessions")
        print_antigravity_metrics(args.transcript.expanduser(), as_json=args.as_json)
        return 0
    if args.limit is not None and args.limit < 1:
        ap.error("--limit must be positive")
    thread_id = None
    issues = Counter()
    if args.limit is None:
        try:
            thread_id = str(UUID(os.environ.get("CODEX_THREAD_ID", "")))
        except ValueError:
            return empty("Current Codex thread ID unavailable.")
    index = reader.rollouts(args.sessions_dir)
    if thread_id:
        if thread_id not in index:
            return empty("Current Codex conversation log unavailable.")
        index = {thread_id: index[thread_id]}
    files = []
    for path in index.values():
        if path is None:
            issues["ambiguous_log"] += 1
            continue
        try:
            files.append((path.stat().st_mtime_ns, path))
        except OSError:
            issues["unreadable_log"] += 1
    rows = []
    for _, path in sorted(files, reverse=True):
        row = analyze_file(path, args.project, thread_id)
        if not row:
            continue
        if "issue" in row:
            issues[row["issue"]] += 1
            continue
        rows.append(row)
        if len(rows) >= (args.limit or 1):
            break

    if issues and not args.as_json:
        print("Incomplete:", dict(issues))
    if not rows:
        if issues:
            if args.as_json:
                print(json.dumps(dict(mode="codex", status="incomplete", sessions=[], issues=issues)))
            return 0
        return empty("No active Codex session metrics found.")

    fields = ("peak_k", "in_k", "uncached_in", "cache_pct", "out_tok", "tools", "sec")
    averages = {}
    for field in fields:
        total = complete_sum(rows, field)
        averages[field] = total / len(rows) if total is not None else None
    if averages["uncached_in"] is not None:
        averages["uncached_in"] = round(averages["uncached_in"])
    cmd_counts = (
        {key: sum(r[key] for r in rows) for key in (
            "fail", "env_fail", "known_status", "unknown_fail", "repeat_fail", "repeat_read",
        )}
        if any(r["cmds"] for r in rows) else None
    )
    total_chars = sum(r["result_chars"] for r in rows)
    large_count = sum(r["large_results"] for r in rows)
    large_chars = sum(r["large_chars"] for r in rows)
    merged_hits: dict[str, int] = {}
    for r in rows:
        for k, v in r.get("skill_hits", {}).items():
            merged_hits[k] = merged_hits.get(k, 0) + v
    show_cold = args.limit is not None and args.limit >= 10
    scope = "Codex tool-arg refs only; excludes slash-injected & other clients"

    if args.as_json:
        cold_refs = [ref for ref in all_skill_references() if merged_hits.get(ref, 0) == 0] if show_cold else []
        payload = {
            "mode": "codex",
            "status": "incomplete" if issues else "ok",
            "scope": "recent_sessions" if args.limit is not None else "current_thread_only",
            "issues": issues,
            "sessions": rows,
            "average": averages,
            "command_diagnostics": cmd_counts,
            "tool_result_text": {
                "total_chars": total_chars,
                "large_results": large_count,
                "large_chars": large_chars,
                "large_threshold_chars": LARGE_RESULT_CHARS,
                "large_share": (large_chars / total_chars) if total_chars else 0.0,
            },
            "skill_hits": merged_hits,
            "cold_references": cold_refs,
            "skill_hits_scope": scope,
        }
        print(json.dumps(payload))
        return 0

    print("[Codex Local Session Metrics]")
    print(f"{'Time':<16} {'Project':<16} {'Peak(K)':>8} {'In(K)':>8} {'Uncached':>10} {'Cache%':>7} {'Out':>6} {'Tools':>5} {'Cmd/Fail':>9} {'SubAg':>5} {'Time(s)':>8}")
    print("-" * 107)
    def print_row(row, label, tail):
        def fmt(key, spec=".1f", suffix=""):
            value = row[key]
            return format(value, spec) + suffix if value is not None else "n/a"

        print(f"{label:<33} {fmt('peak_k'):>8} {fmt('in_k'):>8} {fmt('uncached_in', ''):>10} "
              f"{fmt('cache_pct', suffix='%'):>7} {fmt('out_tok', '.0f'):>6} "
              f"{row['tools']:>5.1f} {tail:>15} {fmt('sec'):>8}")

    for r in rows:
        print_row(r, f"{r['time']:<16} {r['project']:<16.16}", f"{r['cmds']}/{r['fail']} {r['agents']:>5}")
    print("-" * 107)
    print_row(averages, "AVERAGE", "")
    if args.limit is None and any(r["agents"] for r in rows):
        print("[Scope] current thread only (excludes subagents); use timeline.py --stats for full chain.")
    if cmd_counts is not None:
        print(f"[Command diagnostics] nonzero={cmd_counts['fail']} (environment={cmd_counts['env_fail']}, "
              f"known status={cmd_counts['known_status']}, unknown={cmd_counts['unknown_fail']}); "
              f"repeat nonzero={cmd_counts['repeat_fail']}, repeat reads={cmd_counts['repeat_read']} "
              "(same cwd and command, same exit code or same recorded read output)")
    if total_chars:
        print(f"[Tool result text] {total_chars:,} chars; {large_count} results > {LARGE_RESULT_CHARS:,} chars "
              f"account for {large_chars / total_chars:.1%} of text (not tokens)")
    if args.limit is not None or merged_hits:
        print_skill_hits(
            merged_hits,
            show_cold=show_cold,
            scope=scope,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
