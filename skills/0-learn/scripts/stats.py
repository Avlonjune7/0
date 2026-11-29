"""Zero-token session efficiency & observability analyzer for Codex local rollouts.

Parses recent JSONL session transcripts in ~/.codex/sessions to measure:
- Input tokens, cached token hit rate, and output tokens
- Tool calls, shell command executions, and subagent spawns
- Wall-clock turn duration
"""
import argparse
import json
import sys
from pathlib import Path

SESSIONS_DIR = Path.home() / ".codex" / "sessions"


def analyze_file(path: Path) -> dict | None:
    input_tok = cached_tok = output_tok = 0
    commands = subagents = tool_calls = 0
    duration_ms = 0
    cwd = ""
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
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
            if et == "item_completed" and (pay.get("item") or {}).get("type") == "CommandExecution":
                commands += 1
            elif et == "task_complete":
                duration_ms += pay.get("duration_ms", 0)
        elif typ == "token_usage_record":
            tu = pay.get("thread_token_usage") or {}
            input_tok = max(input_tok, tu.get("input_tokens", 0))
            cached_tok = max(cached_tok, tu.get("cached_input_tokens", 0))
            output_tok = max(output_tok, tu.get("output_tokens", 0))
    if input_tok == 0 and tool_calls == 0:
        return None
    cache_pct = (cached_tok / input_tok * 100) if input_tok else 0.0
    return {
        "time": path.stem[8:24].replace("T", " "),
        "project": (cwd or "-")[:18],
        "in_k": input_tok / 1000,
        "cache_pct": cache_pct,
        "out_tok": output_tok,
        "tools": tool_calls,
        "cmds": commands,
        "agents": subagents,
        "sec": duration_ms / 1000,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("-n", "--limit", type=int, default=10, help="number of recent sessions to analyze (default: 10)")
    args = ap.parse_args()

    if not SESSIONS_DIR.is_dir():
        print(f"No Codex sessions directory found at {SESSIONS_DIR}")
        return 0

    files = sorted(SESSIONS_DIR.rglob("rollout-*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)
    rows = []
    for f in files:
        if len(rows) >= args.limit:
            break
        r = analyze_file(f)
        if r:
            rows.append(r)

    if not rows:
        print("No active session metrics found.")
        return 0

    print(f"{'Time':<16} {'Project':<18} {'In(K)':>7} {'Cache%':>7} {'Out':>6} {'Tools':>5} {'Cmds':>5} {'SubAg':>5} {'Time(s)':>8}")
    print("-" * 85)
    for r in rows:
        print(f"{r['time']:<16} {r['project']:<18} {r['in_k']:>7.1f} {r['cache_pct']:>6.1f}% {r['out_tok']:>6} {r['tools']:>5} {r['cmds']:>5} {r['agents']:>5} {r['sec']:>8.1f}")
    print("-" * 85)
    avg_in = sum(r["in_k"] for r in rows) / len(rows)
    avg_cache = sum(r["cache_pct"] for r in rows) / len(rows)
    avg_out = sum(r["out_tok"] for r in rows) / len(rows)
    avg_tools = sum(r["tools"] for r in rows) / len(rows)
    avg_sec = sum(r["sec"] for r in rows) / len(rows)
    print(f"{'AVERAGE':<35} {avg_in:>7.1f} {avg_cache:>6.1f}% {avg_out:>6.0f} {avg_tools:>5.1f} {'':>11} {avg_sec:>8.1f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
