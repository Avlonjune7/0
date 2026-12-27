"""Own the active task and enforce the verdict at each delivery boundary."""
import hashlib
import json
import re
import secrets

from . import discovery, evaluation, snapshot


def handoff_key(task, state, paths):
    """Bind path ownership to one session and exact snapshot, never transfer PASS."""
    if paths and "automatic" in task and not task["readonly"] and not task["no_commit"]:
        return hashlib.sha256(json.dumps([task["session"], state, paths], sort_keys=True).encode()).hexdigest()


def pending_changes(task):
    before, tested = task["before"], task["tested"]
    # An unscoped, unstaged edit could also have come from another program.
    candidates = tested["dirty"] if task["write_scope"] else tested["staged"]
    old = snapshot.preexisting(before, task.get("continued", ()))
    return sorted(set(candidates) - old - set(tested["excluded"])
                  - (set(tested["staged"]) & set(tested["unstaged"])))


def invalidate(task):
    evidence = evaluation.reusable(task)
    task["result"] = "PENDING"
    for field in ("review", "fail", "runs", "after", "tested", "packages", "notices", "receipt", "reuse"):
        task.pop(field, None)
    if evidence:
        task["reuse"] = evidence


def start(root, policy, task, skills, session, readonly, persist, *, staged=False, scope=None, no_commit=False,
          review_scope=None):
    if session and task.get("session") and task["session"] != session:
        raise ValueError("工作树已有另一会话的门禁任务，请先核对归属")
    current = set(task.get("skills", []))
    readonly = readonly or task.get("readonly", False) or bool(skills & {"0-learn", "0-review"})
    previous = task.get("write_scope", [])
    try:
        scope = snapshot.normalize_scope(scope or [])
        if previous and scope and previous != scope:
            raise ValueError("已锁定写入范围，无法替换")
        if review_scope:
            review_scope = snapshot.normalize_scope(review_scope)
        target = "staged" if staged else review_scope
        if target and "0-review" not in current | skills:
            raise ValueError("只有独立评审可指定评审范围")
        if target and task.get("review_target") != target and (
                "scope" in task or task.get("reviewers") or task.get("result") == "PASS"):
            raise ValueError("已锁定独评范围或已收到回报，不能更改范围")
    except ValueError:
        if task:
            invalidate(task)
            task.pop("reuse", None)
            task["registered"] = False
            persist(task)
        raise
    no_commit = no_commit or task.get("no_commit", False)
    new_owner = session and not task.get("session")
    task["session"] = session or task.get("session", "")
    if (task.get("registered") and not skills - current and readonly == task["readonly"]
            and no_commit == task.get("no_commit") and (not scope or scope == previous)
            and (not target or target == task.get("review_target"))):
        if new_owner:
            persist(task)
        return False

    task.setdefault("nonce", secrets.token_hex(16))
    # Persist the stronger requirements before doing any fallible scan.
    invalidate(task)
    evidence = task.pop("reuse", None)
    task.update(write_scope=scope or previous, no_commit=no_commit,
                skills=sorted(current | skills), readonly=readonly, registered=False,
                result="FAIL", fail=["登记未完成，核对现场后重新登记"])
    persist(task)
    fresh = "before" not in task
    if fresh:
        before = snapshot.capture(root)
        if "automatic" in task:
            if readonly:
                policy.update(verify=None, benchmark=None, browser=None, archives=[], expect=[], forbid=[])
            else:
                policy.update(discovery.infer(root, evaluation.tracked(before)))
        task.update(before=before, rules=evaluation.fingerprint(policy), reviewers={})
    if target:
        files = evaluation.review_files(task)
        if staged:
            selected = files.intersection(task["before"]["staged"])
        else:
            selected = set()
            for path in review_scope:
                matches = {name for name in files if name == path or name.startswith(path + "/")}
                if not matches:
                    raise ValueError(f"评审路径未匹配可核对的文件 {path}")
                selected.update(matches)
        task.update(scope=sorted(selected), review_target=target)
    task.update(evaluation.initial(root, task, fresh=fresh))
    invalidate(task)
    if evidence:
        task["reuse"] = evidence
    task["registered"] = True
    persist(task)
    return True


def add_commands(task, policy, commands):
    if not commands:
        return
    if "automatic" not in task or task["rules"] != evaluation.fingerprint(policy):
        raise ValueError("不能改写项目策略或沿用旧版裁判")
    for name, argv in commands.items():
        if policy.get(name) and policy[name] != argv:
            raise ValueError(f"不能替换已锁定的 {name} 命令")
    if any(not policy.get(key) for key in commands):
        policy.update(commands)
        task["rules"] = evaluation.fingerprint(policy)
        invalidate(task)


def reviewed(task, agent, message):
    # Retain only references to real files. Never persist the conversation.
    text = message.replace("\\", "/")
    task["reviewers"][agent] = [
        name for name in (task["scope"] if "scope" in task else evaluation.review_files(task))
        if name in text and re.search(r"(?<![\w./-])" + re.escape(name) + r"(?![\w./-])", text, re.ASCII)
    ]
    invalidate(task)


def guard(root, policy, task, *, commit=False):
    if not task.get("registered") or task.get("result") != "PASS":
        raise ValueError(f"门禁 {task.get('result', '未启动')}，运行 judge.py status 核对缺口")
    if (task["rules"] != evaluation.fingerprint(policy)
            or (task["packages"] and task["packages"] != evaluation.artifacts(root, policy))):
        raise ValueError("验收后裁判、策略或交付物已变化")
    if task.get("fail") or task.get("review"):
        raise ValueError("仍有未处理的裁判结果")
    evaluation.verify_runs(policy, task)
    current = snapshot.capture(root)
    tested = task["tested"]
    before, continued = task["before"], task.get("continued", ())
    keep = snapshot.preserved(before, continued)
    if errors := snapshot.scope_errors(before, tested, task["write_scope"], continued):
        raise ValueError("，".join(errors))
    if commit or current["head"] != tested["head"]:
        if task["readonly"]:
            raise ValueError("只读任务禁止提交")
        if task["no_commit"]:
            raise ValueError("本次任务禁止提交")
        if errors := snapshot.commit_errors(before, tested, continued, isolate=True):
            raise ValueError("，".join(errors))
    if current != tested and (commit or task["readonly"] or not snapshot.is_committed(root, tested, current, keep)):
        raise ValueError("现场与已验版本不一致，禁止沿用旧结果")
    if commit:
        snapshot.check_commit_index(root, tested, keep)
    return current
