"""Own the active task and enforce the verdict at each delivery boundary."""
import re

from . import evaluation, snapshot


def invalidate(task):
    task["result"] = "PENDING"
    for field in ("approved", "review", "fail", "runs", "after", "tested", "packages"):
        task.pop(field, None)


def start(root, policy, task, skills, session, readonly, persist, *, staged=False):
    if session and task.get("session") and task["session"] != session:
        raise ValueError("工作树已有另一会话的门禁任务，请先核对归属")
    current = set(task.get("skills", []))
    readonly = readonly or task.get("readonly", False) or bool(skills & {"0-learn", "0-review"})
    task["session"] = session or task.get("session", "")
    if (task.get("registered") and not skills - current and readonly == task["readonly"]
            and (not staged or "scope" in task)):
        persist(task)
        return

    # Persist the stronger requirements before doing any fallible scan.
    invalidate(task)
    task.update(skills=sorted(current | skills), readonly=readonly, registered=False,
                result="FAIL", fail=["登记未完成，核对现场后重新登记"])
    persist(task)
    fresh = "before" not in task
    if fresh:
        task.update(before=snapshot.capture(root), rules=evaluation.fingerprint(policy), reviewers={})
    if staged:
        task["scope"] = task["before"]["staged"]
        task["reviewers"].clear()
    task.update(evaluation.initial(root, task, fresh=fresh))
    invalidate(task)
    task["registered"] = True
    persist(task)


def reviewed(task, agent, message):
    # Retain only references to real files. Never persist the conversation.
    text = message.replace("\\", "/")
    task["reviewers"][agent] = [
        name for name in task.get("scope", task["before"]["files"])
        if name in text and re.search(r"(?<![\w./-])" + re.escape(name) + r"(?![\w./-])", text, re.ASCII)
    ]
    invalidate(task)


def guard(root, policy, task, *, commit=False):
    if not task.get("registered") or task.get("result") != "PASS":
        raise ValueError(f"门禁 {task.get('result', '未启动')}，运行 judge.py status 核对缺口")
    if (task["rules"] != evaluation.fingerprint(policy)
            or (task["packages"] and task["packages"] != evaluation.artifacts(root, policy))):
        raise ValueError("验收后裁判、策略或交付物已变化")
    current = snapshot.capture(root)
    tested = task["tested"]
    if commit or current["head"] != tested["head"]:
        if task["readonly"]:
            raise ValueError("只读任务禁止提交")
        if errors := snapshot.commit_errors(task["before"], tested):
            raise ValueError("，".join(errors))
    if current != tested and (commit or task["readonly"] or not snapshot.is_committed(root, tested, current)):
        raise ValueError("现场与已验版本不一致，禁止沿用旧结果")
