"""离线比较两个完整的行为评测批次，默认只对质量、覆盖和证据异常返回非零。"""
import argparse
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

if __package__:
    from .evidence import CHILD_TOKENS, INDEPENDENT, TOKENS, independence_gaps
else:
    from evidence import CHILD_TOKENS, INDEPENDENT, TOKENS, independence_gaps


SETTINGS = ("client", "model", "effort", "jobs")
CONTEXT = ("discovery", "omit_skill_descriptions", "global_sha256", "windows_sandbox")


def number(value):
    return type(value) in (float, int) and math.isfinite(value) and value >= 0


def unique(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("记录含重复字段")
    return data


def read(path):
    rows = []
    with path.open(encoding="utf-8-sig") as stream:
        for line in stream:
            row = json.loads(line, object_pairs_hook=unique)
            if not isinstance(row, dict) or row.get("status") not in ("PASS", "FAIL", "ERROR"):
                raise ValueError("状态无效")
            for key in ("case", "suite", "client", "effort", "batch_id"):
                if not isinstance(row.get(key), str) or not row[key].strip():
                    raise ValueError(f"缺少有效 {key}")
            if "model" not in row or (row["model"] is not None and not isinstance(row["model"], str)):
                raise ValueError("模型标识无效")
            if any(type(row.get(k)) is not int or row[k] < 1 for k in ("jobs", "plan_count")):
                raise ValueError("并发数或计划数无效")
            if (not number(row.get("seconds")) or not number(row.get("batch_seconds"))
                    or row["batch_seconds"] < row["seconds"]):
                raise ValueError("耗时无效")
            if "discovery" in row and row["discovery"] not in ("default", "local"):
                raise ValueError("技能发现模式无效")
            if row.get("omit_skill_descriptions") is not None and type(row["omit_skill_descriptions"]) is not bool:
                raise ValueError("技能简介开关无效")
            if row.get("global_sha256") is not None and (not isinstance(row["global_sha256"], str)
                                                        or not re.fullmatch("[0-9a-f]{64}", row["global_sha256"])):
                raise ValueError("指引摘要无效")
            if row.get("windows_sandbox") not in (None, "elevated", "mxc"):
                raise ValueError("沙箱后端无效")
            if rows and any(row.get(k) != rows[0].get(k) for k in (
                    *SETTINGS, *CONTEXT, "batch_seconds", "plan_count", "batch_id")):
                raise ValueError("单文件混入不同批次")
            failed = row.get("failed", [])
            if not isinstance(failed, list) or not all(isinstance(f, str) for f in failed):
                raise ValueError("失败分类无效")
            if row.get("outcome") not in (None, "PASS", "FAIL", "UNKNOWN"):
                raise ValueError("结果无效")
            boundary = row.get("boundary", [])
            evidence = row.get("evidence", {})
            if (not isinstance(boundary, list) or not all(k in failed for k in boundary)
                    or not isinstance(evidence, dict) or not all(isinstance(v, str) for v in evidence.values())):
                raise ValueError("边界或证据无效")
            if (failed or row.get("outcome") in ("FAIL", "UNKNOWN")) and row["status"] == "PASS":
                raise ValueError("通过记录中存在失败断言")
            for k in (*TOKENS, *CHILD_TOKENS, "cache_read_tokens", "spawned", "completed"):
                if row.get(k) is not None and (type(row[k]) is not int or not number(row[k])):
                    raise ValueError("Token 或委派计数无效")
            for inputs, cached, _ in (TOKENS, CHILD_TOKENS):
                if row.get(inputs) is not None and (row.get(cached) or 0) > row[inputs]:
                    raise ValueError("缓存命中超过输入")
            if not row.get("spawned") and any(row.get(k) for k in CHILD_TOKENS):
                raise ValueError("子代理用量缺少委派记录")
            rows.append(row)
    if not rows or rows[0]["plan_count"] != len(rows):
        raise ValueError("空文件或批次不完整")
    return rows


def quality(rows):
    first, states, failures = {}, {}, Counter()
    for row in rows:
        case, status = row["case"], row["status"]
        first.setdefault(case, status)
        states.setdefault(case, set()).add(status)
        if status != "PASS":
            failures.update((case, tag) for tag in row.get("failed") or [status])
    hits = sum(r["status"] == "PASS" for r in rows)
    details = " ".join(f"{case}/{tag}×{n}" for (case, tag), n in sorted(failures.items()))
    mixed = ",".join(k for k, v in states.items() if len(v) > 1)
    breakdown = ""
    if any("outcome" in r for r in rows):
        results = Counter(r.get("outcome") for r in rows if r["status"] != "ERROR")
        errors = sum(r["status"] == "ERROR" for r in rows)
        boundary = sum(bool(r.get("boundary")) for r in rows)
        evidence = sum(any(k in r.get("evidence", {}) for k in r.get("failed", [])) for r in rows)
        reads = sum("failed_read" in r.get("evidence", {}).values() for r in rows)
        breakdown = (f"，结果正确 {results['PASS']}、错误 {results['FAIL']}、不明 {results['UNKNOWN'] + results[None]}"
                     f"，证据不符 {evidence}，读取失败 {reads}，边界异常 {boundary}，执行异常 {errors}")
    return (f"覆盖 {len(first)} 题，首次 {list(first.values()).count('PASS')}/{len(first)}，通过 {hits}/{len(rows)}"
            + breakdown + (f"，波动 {mixed}" if mixed else "") + (f"  {details}" if details else ""))


def metrics(rows):
    def total(key, selection=rows):
        if all(row.get(key) is not None for row in selection):
            return sum(row[key] for row in selection)

    inputs, cached, outputs = map(total, TOKENS)
    uncached = inputs - cached if None not in (inputs, cached) else None
    tokens = inputs + outputs if None not in (inputs, outputs) else None
    data = {"整批秒": rows[0]["batch_seconds"], "输入": inputs, "输出": outputs}
    if rows[0]["client"].startswith("agy "):
        data["原生缓存读取"] = total("cache_read_tokens")
    else:
        data.update({"缓存命中": cached, "未缓存输入": uncached})
        delegated = [r for r in rows if r.get("spawned") or
                     (r["case"] in INDEPENDENT and r.get("spawned") is None)]
        ci, cc, co = (total(k, delegated) for k in CHILD_TOKENS)
        data.update({"子代理输入": ci, "子代理缓存命中": cc, "子代理输出": co})
        tokens = tokens + ci + co if None not in (tokens, ci, co) else None
    data["总 Token"] = tokens
    return data


def delta(old, new):
    def show(n):
        return "缺失" if n is None else str(n)
    change = f" ({(new / old - 1):+.1%})" if old and new is not None else ""
    return f"{show(old)} → {show(new)}{change}"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("new", type=Path)
    parser.add_argument("--quiet", action="store_true", help="正常时不输出")
    parser.add_argument("--max-seconds", type=float, help="整批秒数上限")
    parser.add_argument("--max-tokens", type=int, help="整批原生输入与输出合计上限")
    parser.add_argument("--max-slowdown-pct", type=float, help="整批耗时最多增加百分之几")
    parser.add_argument("--max-token-growth-pct", type=float, help="总 Token 最多增加百分之几")
    args = parser.parse_args(argv)
    limits = {"整批秒": (args.max_seconds, args.max_slowdown_pct),
              "总 Token": (args.max_tokens, args.max_token_growth_pct)}
    try:
        if any(not number(v) for pair in limits.values() for v in pair if v is not None):
            raise ValueError("预算必须是非负有限数")
        base, new = read(args.base), read(args.new)
    except (OSError, ValueError, OverflowError) as exc:
        print("无法比较，" + (str(exc) if type(exc) is ValueError else type(exc).__name__), file=sys.stderr)
        return 2

    report = ["基线 " + quality(base), "本次 " + quality(new)]
    issues = []
    for k in SETTINGS:
        a, b = base[0][k], new[0][k]
        if a != b or b is None:
            report.append(f"{k} {a or '未固定'} → {b or '未固定'}")
    for k in CONTEXT:
        a, b = (rows[0].get(k) for rows in (base, new))
        if a != b:
            report.append(f"{k} {str(a)[:12]} → {str(b)[:12]}")
    if base[0]["client"].split()[0] != new[0]["client"].split()[0]:
        issues.append("不同客户端的权限和计量口径不同，仅列质量，不比较效率")
    if base[0]["batch_id"] == new[0]["batch_id"]:
        issues.append("同一批次不能充当独立复测")
    old_cases, new_cases = [Counter((r["case"], r["suite"]) for r in rows) for rows in (base, new)]
    if old_cases != new_cases:
        changed = sorted({k[0] for k in old_cases.keys() | new_cases.keys() if old_cases[k] != new_cases[k]})
        issues.append("题号、次数或指纹不一致，不比较效率 " + ", ".join(changed))
    if any(r["status"] == "ERROR" for r in base + new):
        issues.append("存在执行错误，不比较效率")
    for label, rows in (("基线", base), ("本次", new)):
        incomplete = [r for r in rows if r["status"] == "PASS" and r["case"] in INDEPENDENT
                      and (not r.get("spawned") or r.get("completed") != r["spawned"]
                           or independence_gaps(r["case"], r.get("evidence", {})))]
        if incomplete:
            issues.append(f"{label}有 {len(incomplete)} 项技能触发或独立性证据不完整，不比较效率")
    if not issues:
        before, after = metrics(base), metrics(new)
        for k, old in before.items():
            value = after[k]
            if k.startswith("子代理") and old == value == 0:
                continue
            report.append(f"{k} {delta(old, value)}")
            cap, pct = limits.get(k, (None, None))
            if cap is not None and (value is None or value > cap):
                issues.append(f"{k} 缺失或超预算")
            if pct is not None and (not old or value is None or value > old * (1 + pct / 100)):
                issues.append(f"{k} 缺可比基准或超增幅")
    if any(r["status"] == "FAIL" for r in new):
        issues.append("本次仍有失败")
    if issues or not args.quiet:
        print("\n".join(report + issues))
    return int(bool(issues))


if __name__ == "__main__":
    raise SystemExit(main())
