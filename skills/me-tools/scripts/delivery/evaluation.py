"""Collect objective evidence and decide FAIL / REVIEW / PASS for the current snapshot."""
from hashlib import file_digest, sha256
from pathlib import Path
import json
import subprocess
import time

from . import checks, optimize, snapshot


def fingerprint(policy):
    here = Path(__file__).resolve().parent
    paths = [here.parent / "judge.py", *sorted(here.glob("*.py")), checks.RULE,
             checks.SKILLS / "me-docs/scripts/check_links.py"]
    digest = sha256(json.dumps(policy, sort_keys=True).encode())
    for path in paths:
        digest.update(sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def initial(root, task, *, fresh):
    """Collect both scans inside one stable baseline, including late registrations."""
    skills = set(task["skills"])
    metrics = "0-optimize" in skills and "metrics" not in task
    options = bool(skills & {"me-docs", "0-optimize"}) and "options" not in task
    if not (metrics or options):
        return {}
    before = task["before"]
    if not fresh and snapshot.capture(root) != before:
        if metrics:
            raise ValueError("加入优化时已偏离基线，无法补造优化前数据")
        return {}  # Late documentation registration requires review.
    files = list(before["files"])
    evidence = {}
    if metrics:
        evidence["metrics"] = optimize.scan(root, files)
    if options:
        evidence["options"] = checks.cli_options(root, files)
    if snapshot.capture(root) != before:
        raise ValueError("建立基线时现场改变")
    return evidence


def review_gaps(task):
    def groups(files):
        return {name.partition("/")[0] if "/" in name else "." for name in files}

    refs = {path for paths in task["reviewers"].values() for path in paths}
    if not refs:
        return ["缺少独立 reviewer 回传的仓库路径"]
    return [f"独评回报缺少该范围的文件依据 {name}"
            for name in sorted(groups(task.get("scope", task["before"]["files"])) - groups(refs))]


def run(root, argv):
    begin = time.perf_counter()
    code = subprocess.run(argv, cwd=root, stdin=subprocess.DEVNULL).returncode
    return {"exit": code, "seconds": round(time.perf_counter() - begin, 4)}


def needs_baseline(policy, task):
    return ("0-optimize" in task["skills"] and not task["readonly"]
            and bool(policy.get("benchmark")) and "benchmark" not in task)


def baseline(root, policy, task):
    if not needs_baseline(policy, task):
        raise ValueError("无需基准或已锁定优化前基准")
    if task["before"] != snapshot.capture(root):
        raise ValueError("工作树已变化，不能重建基准")
    result = run(root, policy["benchmark"])
    if result["exit"] or task["before"] != snapshot.capture(root):
        raise ValueError("基准失败或改变了现场")
    task["benchmark"] = result


def decision(task):
    if task.get("result") == "REVIEW":
        payload = json.dumps(task, ensure_ascii=False, sort_keys=True).encode()
        return "确认保留 " + sha256(payload).hexdigest()[:16]


def confirm(task, prompt):
    if prompt and prompt == decision(task):
        task.update(approved=prompt, result="PASS")
        return True
    return False


def artifacts(root, policy):
    result = {}
    for name in policy["archives"]:
        path = root / name
        if path.suffix.casefold() != ".zip" or path.resolve() != path.absolute() or not path.is_file():
            raise ValueError(f"ZIP 不存在或路径不安全 {name}")
        with path.open("rb") as f:
            result[name] = file_digest(f, "sha256").hexdigest()
    return result


def check(root, policy, task):
    if "before" not in task:
        raise ValueError("未建立基线，请先核对登记失败的原因")
    before = task["before"]
    skills = set(task["skills"])
    tested = snapshot.capture(root)
    if any(before[k] != tested[k] for k in ("branch", "head")):
        raise ValueError("分支或 HEAD 已变化")
    if task["readonly"] and before != tested:
        raise ValueError("只读任务现场已变化")
    if task["rules"] != fingerprint(policy):
        raise ValueError("裁判或策略版本已变化")
    files = list(tested["files"])
    changed = {name for name in before["files"].keys() | tested["files"].keys()
               if before["files"].get(name) != tested["files"].get(name)}
    design_only = changed == {"DESIGN.md"} and "DESIGN.md" in files
    fail, review = checks.check(root, files, skills - {"me-ui"} if design_only else skills, [])
    if not task["readonly"]:
        fail.extend(checks.facts(root, tested["files"], policy))
        if tested["untracked"] != before["untracked"]:
            fail.append("未跟踪文件有变化，新增交付文件需纳入索引")
        if tested["index"] != before["index"]:
            fail.extend(snapshot.commit_errors(before, tested))
        for argv in (policy["verify"], policy.get("benchmark"), policy.get("browser")):
            for arg in argv or ():
                name = Path(arg).as_posix()
                if name in before["files"] and before["files"][name] != tested["files"].get(name):
                    review.append(f"验收入口有变化 {name}")
    if skills & {"me-docs", "0-optimize"}:
        if "options" not in task:
            review.append("文档检查登记晚于现场变化，无法比对原参数")
        else:
            review.extend(checks.stale_options(root, files, task["options"]))
    runs = {}
    if "0-review" in skills:
        fail.extend(review_gaps(task))
    if "0-optimize" in skills:
        after = optimize.scan(root, files)
        task["after"] = after
        errors, concerns = optimize.compare(task["metrics"], after)
        fail.extend(errors)
        review.extend(concerns)
        if policy.get("benchmark") and not task["readonly"]:
            if needs_baseline(policy, task):
                fail.append("缺少优化前的实跑基准")
            else:
                runs["benchmark"] = run(root, policy["benchmark"])
        elif not task["readonly"]:
            review.append("缺少可比性能基准")
    if "me-ui" in skills and "DESIGN.md" in files:
        checks.design(root, fail, review)
    if not task["readonly"]:
        if "me-ui" in skills and not design_only:
            if not policy.get("browser"):
                fail.append("缺少 browser 验收入口")
            else:
                runs["browser"] = run(root, policy["browser"])
        runs["verify"] = run(root, policy["verify"])
    packages = artifacts(root, policy) if not task["readonly"] else {}
    if packages:
        errors, concerns = checks.check(root, [], set(), list(map(Path, packages)))
        fail.extend(errors)
        review.extend(concerns)
    fail.extend(f"{name} 退出码 {log['exit']}" for name, log in runs.items() if log["exit"])
    if (tested != snapshot.capture(root) or (packages and packages != artifacts(root, policy))
            or task["rules"] != fingerprint(policy)):
        fail.append("检查期间版本、产物或裁判发生变化")
    task.update(tested=tested, packages=packages, runs=runs, fail=fail, review=review,
                result="FAIL" if fail else "REVIEW" if review else "PASS")
