"""Summarize the current Codex thread, an explicit Antigravity transcript, or a Codex trend."""
import argparse
import json
import os
import sys
from pathlib import Path
from uuid import UUID

SESSIONS_DIR = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "sessions"


def analyze_file(path: Path) -> dict | None:
    peak_in = total_in = cached_in = total_out = 0
    commands = failed_cmds = subagents = tool_calls = 0
    duration_ms = 0
    cwd = ""
    try:
        with path.open("r", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if not line.strip():
                    continue
                try:
                    obj = json.loads(line)
                except ValueError:
                    continue
                typ = obj.get("type")
                pay = obj.get("payload") or {}
                if typ == "turn_context" and not cwd:
                    cwd = Path(pay.get("cwd", "")).name
                elif typ == "response_item":
                    pt = pay.get("type")
                    if pt in ("function_call", "custom_tool_call"):
                        tool_calls += 1
                        if pay.get("name") == "spawn_agent":
                            subagents += 1
                elif typ == "event_msg":
                    et = pay.get("type")
                    if et == "item_completed":
                        item = pay.get("item") or {}
                        if item.get("type") == "CommandExecution":
                            commands += 1
                            if item.get("exit_code", 0) != 0:
                                failed_cmds += 1
                    elif et == "task_complete":
                        duration_ms += pay.get("duration_ms", 0)
                elif typ == "token_usage_record":
                    usage = pay.get("usage") or {}
                    peak_in = max(peak_in, usage.get("input_tokens", 0))
                    tu = pay.get("thread_token_usage") or {}
                    total_in = max(total_in, tu.get("input_tokens", 0))
                    cached_in = max(cached_in, tu.get("cached_input_tokens", 0))
                    total_out = max(total_out, tu.get("output_tokens", 0))
    except OSError:
        return None

    if total_in == 0 and tool_calls == 0:
        return None
    cache_pct = (cached_in / total_in * 100) if total_in else 0.0
    return {
        "time": path.stem[8:24].replace("T", " "),
        "project": cwd or "-",
        "peak_k": peak_in / 1000,
        "in_k": total_in / 1000,
        "cache_pct": cache_pct,
        "out_tok": total_out,
        "tools": tool_calls,
        "cmds": commands,
        "fail": failed_cmds,
        "agents": subagents,
        "sec": duration_ms / 1000,
    }


def current_rollouts(root: Path) -> list[Path]:
    try:
        thread_id = UUID(os.environ.get("CODEX_THREAD_ID", ""))
    except ValueError:
        return []
    return sorted(root.rglob(f"rollout-*-{thread_id}.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)


def print_antigravity_metrics(path: Path) -> None:
    fields = ("input_tokens", "cache_read_tokens", "output_tokens")
    totals = {}
    try:
        with path.open(encoding="utf-8", errors="replace") as log:
            for line in log:
                try:
                    record = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(record, dict) or record.get("type") != "PLANNER_RESPONSE":
                    continue
                for field in fields:
                    value = record.get(field)
                    if type(value) is int and value >= 0:
                        totals[field] = totals.get(field, 0) + value
    except OSError as error:
        print(f"Skipping Antigravity metrics: {error}")
        return
    if totals:
        print("[Antigravity transcript: recorded token totals]")
        parts = [f"{field}={totals.get(field, 'N/A')}" for field in fields]
        total_in = totals.get("input_tokens", 0) + totals.get("cache_read_tokens", 0)
        if total_in > 0 and "cache_read_tokens" in totals:
            parts.append(f"cache_pct={totals['cache_read_tokens'] / total_in * 100:.1f}%")
        print(" ".join(parts))
    else:
        print("No recorded Antigravity token metrics; skipping statistics.")


def diagnose_rows(rows: list[dict]) -> list[str]:
    meaningful = [r for r in rows if r["in_k"] >= 20.0]
    if not meaningful:
        return []
    n = len(meaningful)
    avg_cache = sum(r["cache_pct"] for r in meaningful) / n
    avg_out = sum(r["out_tok"] for r in meaningful) / n
    avg_tools = sum(r["tools"] for r in meaningful) / n
    hints: list[str] = []
    if avg_cache < 75.0:
        hints.append(f"low cache hit ({avg_cache:.1f}% < 75%): avoid mid-session tool/prefix changes or excessive cold subagents")
    if avg_out >= 8000:
        hints.append(f"high output/reasoning ({avg_out:.0f} tok >= 8000): lower explorer/worker reasoning_effort or split task slice")
    if avg_tools >= 25:
        hints.append(f"high tool churn ({avg_tools:.1f} calls >= 25): run 0-build context_map.py first or offload broad search to explorer")
    return hints


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("-n", "--limit", type=int, help="analyze this many recent Codex sessions instead of the current one")
    mode.add_argument("--transcript", type=Path, help="Antigravity transcriptPath supplied for the current conversation")
    ap.add_argument("--project", type=str, default="", help="filter sessions by project directory name substring (case-insensitive)")
    ap.add_argument("--sessions-dir", type=Path, default=SESSIONS_DIR, help="Codex sessions root directory")
    args = ap.parse_args()

    if args.transcript is not None:
        if args.project:
            ap.error("--project applies only to Codex sessions")
        print_antigravity_metrics(args.transcript.expanduser())
        return 0
    if args.limit is not None and args.limit < 1:
        ap.error("--limit must be positive")
    if not args.sessions_dir.is_dir():
        print(f"No Codex sessions directory found at {args.sessions_dir}")
        return 0

    if args.limit is not None:
        files = sorted(args.sessions_dir.rglob("rollout-*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)
    else:
        files = current_rollouts(args.sessions_dir)
        if not files:
            print("Current Codex conversation log unavailable; skipping statistics.")
            return 0
    rows = []
    proj_filter = args.project.lower()
    for f in files:
        if len(rows) >= (args.limit or 1):
            break
        r = analyze_file(f)
        if r and (not proj_filter or proj_filter in r["project"].lower()):
            rows.append(r)

    if not rows:
        print("No active Codex session metrics found.")
        return 0

    print("[Codex Local Session Metrics]")
    print(f"{'Time':<16} {'Project':<16} {'Peak(K)':>8} {'In(K)':>8} {'Cache%':>7} {'Out':>6} {'Tools':>5} {'Cmd/Fail':>9} {'SubAg':>5} {'Time(s)':>8}")
    print("-" * 96)
    for r in rows:
        cf = f"{r['cmds']}/{r['fail']}"
        print(f"{r['time']:<16} {r['project']:<16.16} {r['peak_k']:>8.1f} {r['in_k']:>8.1f} {r['cache_pct']:>6.1f}% {r['out_tok']:>6} {r['tools']:>5} {cf:>9} {r['agents']:>5} {r['sec']:>8.1f}")
    print("-" * 96)
    n = len(rows)
    avg_peak = sum(r["peak_k"] for r in rows) / n
    avg_in = sum(r["in_k"] for r in rows) / n
    avg_cache = sum(r["cache_pct"] for r in rows) / n
    avg_out = sum(r["out_tok"] for r in rows) / n
    avg_tools = sum(r["tools"] for r in rows) / n
    avg_sec = sum(r["sec"] for r in rows) / n
    print(f"{'AVERAGE':<33} {avg_peak:>8.1f} {avg_in:>8.1f} {avg_cache:>6.1f}% {avg_out:>6.0f} {avg_tools:>5.1f} {'':>15} {avg_sec:>8.1f}")
    hints = diagnose_rows(rows)
    if hints:
        print("[Efficiency Hints]")
        for h in hints:
            print(f"- {h}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
