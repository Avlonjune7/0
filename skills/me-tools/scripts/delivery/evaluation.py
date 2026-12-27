"""Collect objective evidence and decide FAIL / REVIEW / PASS for the current snapshot."""
from hashlib import file_digest, sha256
from pathlib import Path
import json
import re
import subprocess
import time

from . import checks, discovery, optimize, snapshot


def fingerprint(policy):
    here = Path(__file__).resolve().parent
    paths = [here.parent / "judge.py", *sorted(here.glob("*.py")), checks.RULE,
             checks.SKILLS / "me-docs/scripts/check_links.py"]
    digest = sha256(json.dumps(policy, sort_keys=True).encode())
    for path in paths:
        digest.update(sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def tracked(state):
    return {name: digest for name, digest in state["files"].items() if name not in state["untracked"]}


def initial(root, task, *, fresh):
    """Defer document scanning until a skill needs it. Never backdate changed documents."""
    skills = set(task["skills"])
    metrics = "0-optimize" in skills and not task.get("full_scan")
    before = task["before"]
    files = list(before["files"])
    evidence = {}
    if fresh and not task["readonly"]:
        evidence["options"] = checks.cli_options(root, files, digests=before["files"])
    if not metrics and ("me-docs" not in skills or "metrics" in task):
        return evidence
    state = before if fresh else snapshot.capture(root)
    if state != before:
        if metrics or task["readonly"]:
            raise ValueError("加入优化时已偏离基线，无法补造优化前数据")
        changes = snapshot.changed(before["files"], state["files"])
        if any(optimize.is_document(Path(name)) for name in changes):
            return {}  # Late documentation registration requires review.
    evidence.update(metrics=optimize.scan(root, files, docs_only=not metrics, strict=metrics and not task["readonly"]),
                    full_scan=metrics)
    if "options" not in task and "options" not in evidence:
        evidence["options"] = checks.cli_options(root, files)
    if snapshot.capture(root) != state:
        raise ValueError("建立基线时现场改变")
    return evidence


def review_files(task):
    before = task["before"]
    # Include deleted paths and both sides of renames, never private inputs.
    return (set(tracked(before)) | set(before["dirty"])) - set(before["excluded"])


def review_evidence(task):
    files = set(task["scope"]) if "scope" in task else review_files(task)
    refs = files.intersection(path for paths in task["reviewers"].values() for path in paths)
    return files, refs


def review_gaps(task):
    def groups(files):
        return {name.partition("/")[0] if "/" in name else "." for name in files}

    files, refs = review_evidence(task)
    if not files:
        return ["指定范围没有可独评的已跟踪文件，请核对暂存区和排除项"]
    if task.get("review_unavailable"):
        return [task["review_unavailable"]]
    if not refs:
        return ["缺少独立 reviewer 回传的仓库路径"]
    missing = files - refs if "scope" in task else groups(files) - groups(refs)
    return [f"独评回报缺少该范围的文件依据 {name}" for name in sorted(missing)]


def run(root, argv):
    begin = time.perf_counter()
    executable = discovery.resolve_tool(root, argv[0]) if argv[0] in discovery.TOOLS else argv[0]
    code = subprocess.run([executable, *argv[1:]], cwd=root, stdin=subprocess.DEVNULL).returncode
    return {"argv": argv, "exit": code, "seconds": round(time.perf_counter() - begin, 4)}


def needs_baseline(policy, task):
    return ("0-optimize" in task["skills"] and not task["readonly"]
            and bool(policy.get("benchmark")) and "benchmark" not in task)


def baseline(root, policy, task):
    if not needs_baseline(policy, task):
        raise ValueError("无需基准或已锁定优化前基准")
    if task["rules"] != fingerprint(policy):
        raise ValueError("裁判或策略版本已变化")
    if task["before"] != snapshot.capture(root):
        raise ValueError("工作树已变化，不能重建基准")
    result = run(root, policy["benchmark"])
    if result["exit"] or task["before"] != snapshot.capture(root):
        raise ValueError("基准失败或改变了现场")
    task["benchmark"] = result


def pending(task, tested, reviews):
    # Bind file-specific exceptions to their inputs. Global findings need the full snapshot.
    result = {}
    snapshot_id = None
    for message in reviews:
        paths = getattr(message, "paths", ())
        if not paths and snapshot_id is None:
            snapshot_id = sha256(json.dumps(tested, sort_keys=True).encode()).hexdigest()
        evidence = {p: tested["files"].get(p) for p in paths} if paths else snapshot_id
        payload = json.dumps([task["nonce"], message, evidence], sort_keys=True).encode()
        result[sha256(payload).hexdigest()[:16]] = str(message)
    accepted = task.get("accepted", {})
    task["accepted"] = {
        key: record for key, record in accepted.items()
        if key in result and record.get("finding") == result[key] and record.get("reason", "").strip()
    }
    return {key: msg for key, msg in result.items() if key not in task["accepted"]}


def decisions(lines):
    """Parse explicit findings only. Never infer a blanket decision from a prompt."""
    reasons = {}
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        parts = line.split(maxsplit=1)
        if len(parts) != 2 or not parts[1].strip():
            raise ValueError(f"第 {number} 行需要编号和保留依据")
        for key in parts[0].split(","):
            if not re.fullmatch("[a-f0-9]{16}", key) or key in reasons:
                raise ValueError(f"第 {number} 行编号无效或重复")
            reasons[key] = parts[1].strip()
    if not reasons:
        raise ValueError("没有提供保留决定")
    return reasons


def keep(root, policy, task, reasons, *, source):
    """Accept a complete batch atomically, without granting delivery."""
    if not task.get("registered") or task.get("result") != "REVIEW" or task.get("fail") != []:
        raise ValueError("只能处理已登记任务的 REVIEW，不能豁免 FAIL")
    if not reasons or not reasons.keys() <= task["review"].keys():
        raise ValueError("有未知、已处理或过期编号，整批未记录")
    if task["rules"] != fingerprint(policy) or task["tested"] != snapshot.capture(root):
        raise ValueError("裁判、策略或现场已变化，请重新检查")
    for key, reason in reasons.items():
        task["accepted"][key] = {"reason": reason, "finding": task["review"].pop(key), "source": source}
    if not task["review"]:
        task["result"] = "PENDING"


def design_only(before, tested):
    return ("DESIGN.md" in tested["files"] and
            snapshot.changed(before["files"], tested["files"]) == {"DESIGN.md"} and
            snapshot.changed(before["modes"], tested["modes"]) <= {"DESIGN.md"})


def plan(policy, task, tested):
    if task["readonly"]:
        return {}
    commands = {}
    if "0-optimize" in task["skills"] and policy.get("benchmark"):
        commands["benchmark"] = policy["benchmark"]
    if "me-ui" in task["skills"] and not design_only(task["before"], tested):
        if not policy.get("browser"):
            raise ValueError("缺少 browser 验收入口")
        commands["browser"] = policy["browser"]
    if not policy.get("verify"):
        raise ValueError("未识别项目必验，核对项目指引后用 begin --verify 指定真实命令（JSON 参数数组）")
    commands["verify"] = policy["verify"]
    for i, argv in enumerate(policy.get("extra", []), 2):
        commands[f"verify:{i}"] = argv
    return commands


def receipt(task, tested, packages, runs):
    # Only command evidence is reusable. Each skill set gets a fresh static verdict.
    data = [task["nonce"], task["rules"], task.get("benchmark"), task.get("accepted"),
            task.get("continued"), tested, packages, runs]
    return sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def reusable(task):
    if task.get("result") in {"READY", "PENDING"}:
        return task.get("reuse")
    if (task.get("result") == "PASS" and task.get("registered") and task.get("runs")
            and task.get("fail") == [] and task.get("review") == {}
            and {"tested", "packages", "receipt"} <= task.keys()
            and task["receipt"] == receipt(task, task["tested"], task["packages"], task["runs"])):
        return {"runs": task["runs"], "receipt": task["receipt"]}


def reuse_commands(root, policy, task, tested, evidence):
    if not evidence:
        return {}, None
    try:
        packages = artifacts(root, policy)
    except (ValueError, OSError):
        return {}, None  # A project command may rebuild a missing archive.
    runs = evidence["runs"]
    if evidence["receipt"] != receipt(task, tested, packages, runs):
        return {}, None
    return {tuple(log["argv"]): log for log in runs.values()}, packages


def verify_runs(policy, task):
    commands = plan(policy, task, task["tested"])
    runs = task.get("runs", {})
    if not isinstance(runs, dict) or "runs" not in task or set(commands) != set(runs):
        raise ValueError("验收执行清单与必验计划不一致")
    if "benchmark" in commands:
        commands["baseline"] = commands["benchmark"]
        runs = {**runs, "baseline": task.get("benchmark", {})}
    for name, expected in commands.items():
        log = runs[name]
        if (not isinstance(log, dict) or log.get("argv") != expected
                or type(log.get("exit")) is not int or log["exit"] != 0):
            raise ValueError(f"{name} 验收命令或退出码不符合计划")
    if task.get("receipt") != receipt(task, task["tested"], task["packages"], task["runs"]):
        raise ValueError("验收记录与已验版本不一致")


def artifacts(root, policy):
    result = {}
    for name in policy["archives"]:
        path = root / name
        if path.suffix.casefold() != ".zip" or path.resolve() != path.absolute() or not path.is_file():
            raise ValueError(f"ZIP 不存在或路径不安全 {name}")
        with path.open("rb") as f:
            result[name] = file_digest(f, "sha256").hexdigest()
    return result


def check(root, policy, task, *, scan_only=False, at_registration=False):
    evidence = reusable(task)
    task.pop("reuse", None)
    task.pop("receipt", None)
    task["result"] = "PENDING"
    if "before" not in task:
        raise ValueError("未建立基线，请先核对登记失败的原因")
    before = task["before"]
    skills = set(task["skills"])
    if at_registration and (not task["readonly"] or "me-ui" in skills or "0-review" in skills):
        raise ValueError("登记时只允许无外部工具的只读检查")
    tested = before if at_registration else snapshot.capture(root)
    if any(before[k] != tested[k] for k in ("branch", "head")):
        raise ValueError("分支或 HEAD 已变化")
    if task["readonly"] and before != tested:
        raise ValueError("只读任务现场已变化")
    if task["rules"] != fingerprint(policy):
        raise ValueError("裁判或策略版本已变化")
    files = list(tested["files"])
    fail, review = checks.check(root, files, skills - {"me-ui"} if design_only(before, tested) else skills, [])
    fail.extend(snapshot.scope_errors(before, tested, task["write_scope"], task.get("continued", ())))
    if not task["readonly"]:
        fail.extend(checks.facts(root, tracked(tested), policy))
        if tested["untracked"] != before["untracked"]:
            fail.append("未跟踪文件有变化，新增交付文件需纳入索引")
        if tested["index"] != before["index"]:
            fail.extend(snapshot.commit_errors(before, tested, task.get("continued", ()), isolate=True))
        protected = dict(policy.get("protected", {}))
        for argv in (policy["verify"], *policy.get("extra", []), policy.get("benchmark"), policy.get("browser")):
            for arg in argv or ():
                name = Path(arg).as_posix()
                if name in before["files"]:
                    protected[name] = before["files"][name]
        for name, digest in protected.items():
            if digest != tested["files"].get(name):
                review.append(f"验收入口有变化 {name}")
    notices = []
    if skills & {"me-docs", "0-optimize"}:
        docs_only = "0-optimize" not in skills
        strict = not docs_only and not task["readonly"]
        after = task.get("metrics") if at_registration else None
        if not after:
            after = task["after"] = optimize.scan(root, files, docs_only=docs_only, strict=strict)
        if "options" not in task:
            review.append("缺少原参数基线")
        elif not at_registration:
            review.extend(checks.stale_options(root, files, task["options"]))
        original = task.get("metrics")
        if not original:
            if not docs_only:
                fail.append("缺少优化基线")
            else:
                changed = snapshot.changed(before["files"], tested["files"])
                docs = sorted(name for name in changed if optimize.is_document(Path(name)))
                review.append("文档登记晚于改动，需核对原文与独有信息去向 " + "、".join(docs))
            original = optimize.scan(root, [], docs_only=True)
        errors, concerns = optimize.compare(original, after, docs_only=docs_only, strict=strict, notices=notices)
        fail.extend(errors)
        review.extend(concerns)
    if "0-review" in skills:
        fail.extend(review_gaps(task))
        files, refs = review_evidence(task)
        if refs != files:
            notices.append(f"独评仅回传 {len(refs)}/{len(files)} 个文件路径，须按模块核对实查依据和缺口")
    if "0-optimize" in skills and not task["readonly"]:
        if needs_baseline(policy, task):
            fail.append("缺少优化前的实跑基准")
        elif not policy.get("benchmark"):
            review.append("缺少可比性能基准")
    if "me-ui" in skills and "DESIGN.md" in files:
        checks.design(root, fail, review)
    try:
        commands = plan(policy, task, tested)
    except ValueError as error:
        fail.append(str(error))
        commands = {}
    if tested != snapshot.capture(root) or task["rules"] != fingerprint(policy):
        fail.append("扫描期间版本或裁判发生变化")
    findings = pending(task, tested, review)
    task.update(tested=tested, runs={}, notices=notices, fail=fail, review=findings,
                result="FAIL" if fail else "REVIEW" if findings else "READY")
    if task["result"] != "READY":
        return
    done, previous = reuse_commands(root, policy, task, tested, evidence if commands else None)
    if scan_only:
        if done:
            task["reuse"] = evidence
        return
    reused = any(tuple(argv) in done for argv in commands.values())
    runs = {}
    for name, argv in commands.items():
        key = tuple(argv)
        if key in done:
            runs[name] = {**done[key], "reused": True}
        else:
            runs[name] = done[key] = run(root, argv)
    packages = artifacts(root, policy) if not task["readonly"] else {}
    if reused and packages != previous:
        fail.append("执行新增命令期间交付物发生变化，需重新验收")
    if packages:
        errors, concerns = checks.check(root, [], set(), list(map(Path, packages)))
        fail.extend(errors)
        fail.extend(concerns)
    fail.extend(f"{name} 退出码 {log['exit']}" for name, log in runs.items() if log["exit"])
    if (tested != snapshot.capture(root) or (packages and packages != artifacts(root, policy))
            or task["rules"] != fingerprint(policy)):
        fail.append("检查期间版本、产物或裁判发生变化")
    task.update(packages=packages, runs=runs, result="FAIL" if fail else "PASS")
    if not fail:
        task["receipt"] = receipt(task, tested, packages, runs)
