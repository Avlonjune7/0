"""离线比较行为评测批次。条件未固定或不一致时只列质量，不判效率预算通过。"""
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


SETTINGS = ("client", "model", "effort", "jobs", "discovery", "omit_skill_descriptions")
STAGES = {"delivery", "question", "plain", "workbench"}


def number(value):
    return type(value) in (float, int) and math.isfinite(value) and value >= 0


def unique(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("记录含重复字段")
    return data


def total(key, rows):
    if all(row.get(key) is not None for row in rows):
        return sum(row[key] for row in rows)


def validate_counts(row):
    for k in (*TOKENS, *CHILD_TOKENS, "cache_read_tokens", "spawned", "completed"):
        if row.get(k) is not None and (type(row[k]) is not int or not number(row[k])):
            raise ValueError("Token 或委派计数无效")
    for inputs, cached, _ in (TOKENS, CHILD_TOKENS):
        if row.get(inputs) is not None and (row.get(cached) or 0) > row[inputs]:
            raise ValueError("缓存命中超过输入")


def validate_stages(row):
    stages = row["stages"]
    if row["case"] != "T-40" or not isinstance(stages, dict) or not stages.keys() <= STAGES:
        raise ValueError("交接阶段无效")
    for stage in stages.values():
        if (not isinstance(stage, dict) or not set(TOKENS) <= stage.keys()
                or not number(stage.get("seconds")) or stage["seconds"] > row["seconds"]
                or type(stage.get("commands")) is not int or stage["commands"] < 0):
            raise ValueError("交接阶段计量无效")
        validate_counts(stage)
    if sum(s["seconds"] for s in stages.values()) > row["seconds"] + 0.003:  # millisecond rounding
        raise ValueError("交接阶段总耗时超过整题")
    if stages.keys() == STAGES and any(total(k, stages.values()) != row.get(k) for k in (*TOKENS, "commands")):
        raise ValueError("交接阶段与整题计数不符")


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
            if "recorded_at" in row and (type(row["recorded_at"]) is not int or row["recorded_at"] <= 0):
                raise ValueError("批次时间无效")
            for key in ("global_sha256", "profile_sha256"):
                if row.get(key) is not None and (not isinstance(row[key], str)
                                                 or not re.fullmatch("[0-9a-f]{64}", row[key])):
                    raise ValueError("指引摘要无效")
            if rows and any(row.get(k, ...) != rows[0].get(k, ...) for k in (
                    *SETTINGS, "global_sha256", "profile_sha256", "recorded_at", "batch_seconds", "plan_count", "batch_id")):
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
            validate_counts(row)
            if "stages" in row:
                validate_stages(row)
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
    inputs, cached, outputs = (total(k, rows) for k in TOKENS)
    uncached = inputs - cached if None not in (inputs, cached) else None
    tokens = inputs + outputs if None not in (inputs, outputs) else None
    data = {"整批秒": rows[0]["batch_seconds"], "输入": inputs, "输出": outputs}
    if rows[0]["client"].startswith("agy "):
        data["原生缓存读取"] = total("cache_read_tokens", rows)
    else:
        data.update({"缓存命中": cached, "未缓存输入": uncached})
        delegated = [r for r in rows if r.get("spawned") or
                     (r["case"] in INDEPENDENT and r.get("spawned") is None)]
        ci, cc, co = (total(k, delegated) for k in CHILD_TOKENS)
        data.update({"子代理输入": ci, "子代理缓存命中": cc, "子代理输出": co})
        tokens = tokens + ci + co if None not in (tokens, ci, co) else None
    data["总 Token"] = tokens
    handoffs = [r["stages"] for r in rows if "stages" in r]
    if handoffs:
        for name, label in (("plain", "仅项目接手"), ("workbench", "工作台接手")):
            part = [stages[name] for stages in handoffs]
            inputs, cached, outputs = (total(k, part) for k in TOKENS)
            data[label + "秒"] = round(total("seconds", part), 3)
            data[label + "未缓存输入"] = inputs - cached if None not in (inputs, cached) else None
            data[label + "输出"] = outputs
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
    # Explicit null for omit_skill_descriptions uses the pinned client's default.
    for k in SETTINGS:
        a, b = (rows[0].get(k, "未记录") for rows in (base, new))
        if (a != b or k not in base[0] or k not in new[0]
                or (k == "model" and not (a or "").strip())
                or (k == "client" and len(a.split()) < 2)):
            issues.append(f"{k} {a} → {b} 未固定或不一致，仅列质量，不比较效率")
    # Global instructions are an intended experimental variable.
    a, b = (rows[0].get("global_sha256") for rows in (base, new))
    if a != b:
        report.append(f"global_sha256 {str(a)[:12]} → {str(b)[:12]}")
    if base[0]["batch_id"] == new[0]["batch_id"]:
        issues.append("同一批次不能充当独立复测")
    old_cases, new_cases = [Counter((r["case"], r["suite"]) for r in rows) for rows in (base, new)]
    if old_cases != new_cases:
        changed = sorted({k[0] for k in old_cases.keys() | new_cases.keys() if old_cases[k] != new_cases[k]})
        issues.append("题号、次数或指纹不一致，不比较效率 " + ", ".join(changed))
    if any(r["status"] == "ERROR" for r in base + new):
        issues.append("存在执行错误，不比较效率")
    handoffs = [r for r in base + new if r["case"] == "T-40"]
    if any(r["status"] != "PASS" or r.get("stages", {}).keys() != STAGES for r in handoffs):
        issues.append("交接未通过或阶段不完整，不比较效率")
    for label, rows in (("基线", base), ("本次", new)):
        incomplete = [r for r in rows if r["status"] == "PASS" and r["case"] in INDEPENDENT
                      and (not r.get("spawned") or r.get("completed") != r["spawned"]
                           or independence_gaps(r["case"], r.get("evidence", {})))]
        if incomplete:
            issues.append(f"{label}有 {len(incomplete)} 项技能触发或独立性证据不完整，不比较效率")
    if any(r["status"] == "FAIL" for r in new):
        issues.append("本次仍有失败")
    if not issues and any(r["status"] == "FAIL" for r in base):
        report.append("基线含失败，仅列质量，不比较效率")
        if any(v is not None for pair in limits.values() for v in pair):
            issues.append("缺少有效的效率基线")
    elif not issues:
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
    if issues or not args.quiet:
        print("\n".join(report + issues))
    return int(bool(issues))


if __name__ == "__main__":
    raise SystemExit(main())
