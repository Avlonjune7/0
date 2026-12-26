"""Local delivery gate for a trusted Git worktree. Invoke with python -B."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile

from delivery import events, gate, snapshot


HERE = Path(__file__).resolve()
HOME = Path.home() / ".local/state/0-delivery"


def dump(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def load(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def save(path, value):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        temp.write(dump(value).encode())
    os.replace(temp.name, path)


def folder(root):
    return HOME / hashlib.sha256(os.fsencode(os.path.normcase(root))).hexdigest()


@contextmanager
def exclusive(directory):
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    lock = directory / "busy"
    try:
        lock.mkdir()
    except FileExistsError:
        raise ValueError(f"门禁忙，请稍后重试。进程异常退出时先确认锁的归属 {lock}") from None
    try:
        yield
    finally:
        lock.rmdir()


def command(value):
    argv = json.loads(value)
    if not isinstance(argv, list) or not argv or not all(isinstance(x, str) and x for x in argv):
        raise ValueError("命令需为非空字符串数组")
    return argv


def install(root, directory, args):
    git = ["git", "-C", str(root)]
    result = subprocess.run([*git, "config", "--get", "core.hooksPath"], capture_output=True)
    if result.returncode != 1:
        raise ValueError("已有 core.hooksPath 或无法确认 Git 配置，不接管")
    paths = [Path(subprocess.check_output([*git, "rev-parse", "--path-format=absolute", name],
                                          text=True, encoding="utf-8").strip())
             for name in ("--git-dir", "--git-common-dir")]
    if paths[0] != paths[1] or paths[0].resolve() != root / ".git":
        raise ValueError("只支持普通仓库，不改共享 hooks")
    if subprocess.check_output([*git, "worktree", "list", "--porcelain", "-z"]).count(b"\0\0") != 1:
        raise ValueError("存在共享工作树，不接管共用 hooks")
    hooks = paths[0] / "hooks"
    hooks.mkdir(exist_ok=True)
    if hooks.resolve() != hooks:
        raise ValueError("hooks 目录不能是链接")
    hook = hooks / "prepare-commit-msg"
    script = "#!/bin/sh\nexec " + shlex.join([Path(sys.executable).as_posix(), "-B", HERE.as_posix(), "commit"]) + "\n"
    if args.action == "disable":
        if hook.is_symlink() or hook.read_bytes() != script.encode():
            raise ValueError("现有 hook 与本工具不符，保留原样")
        hook.unlink()
        (directory / "policy.json").unlink()
        return
    policy = {"verify": args.verify, "benchmark": args.benchmark, "browser": args.browser,
              "archives": args.archive, "expect": args.expect, "forbid": args.forbid}
    with hook.open("xb") as out:
        out.write(script.encode())
    try:
        hook.chmod(0o755)
        save(directory / "policy.json", policy)
    except Exception:
        hook.unlink()
        raise


def summary(task):
    result = {k: task[k] for k in ("skills", "readonly", "result", "runs", "fail", "review", "benchmark") if k in task}
    for key in ("metrics", "after"):
        if key in task:
            result[key] = task[key]["counts"]
    if task.get("result") == "REVIEW":
        result["decision"] = "确认保留 " + hashlib.sha256(dump(task).encode()).hexdigest()[:16]
    return result


def native(data):
    action, session, skills, message = events.decode(data)
    prompt = data.get("prompt") or data.get("lastUserInput") or ""
    approval = (data.get("hook_event_name") == "UserPromptSubmit" or (
        data.get("hookEventName") == "PreInvocation" and data.get("invocationNum") == 0
    )) and prompt.startswith("确认保留 ")
    if action == "ignore" and not approval:
        return ""
    try:
        root = snapshot.root(Path(data["cwd"]))
    except ValueError:
        return ""
    directory = folder(root)
    policy = load(directory / "policy.json")
    if not policy:
        return ""
    path = directory / "task.json"
    with exclusive(directory):
        task = load(path)
        if action == "start":
            readonly = any(word in prompt for word in ("只诊断", "只读", "只查", "不改文件", "只给建议"))
            if not task or not task["session"] or task["session"] == session:
                # Never leave an old PASS live if adding a skill or capturing the baseline fails.
                save(path, task | {"session": session, "skills": sorted(set(task.get("skills", [])) | skills),
                                   "readonly": task.get("readonly", True) or readonly or bool(skills & {"0-learn", "0-review"}),
                                   "result": "FAIL",
                                   "fail": ["技能登记失败，核对现场后重新登记"]})
            gate.start(root, policy, task, skills | set(task.get("skills", [])), session, readonly)
            if "0-review" in skills and ("只审已暂存" in prompt or "只审暂存" in prompt):
                task["scope"] = task["before"]["staged"]
            save(path, task)
            hint = "先跑 baseline。" if policy["benchmark"] and "0-optimize" in skills and not task["readonly"] else ""
            return f"门禁已登记 {task['skills']}。{hint}交付前运行 python -B \"{HERE}\" check。"
        if not task or (task["session"] and task["session"] != session):
            return ""
        if task["readonly"] and action == "edit":
            return "当前任务只读，禁止写入"
        if approval and prompt == summary(task).get("decision"):
            task["result"] = "PASS"
            gate.guard(root, policy, task)
            task["approved"] = prompt
            save(path, task)
        elif action == "reviewer" and "0-review" in task["skills"] and "before" in task:
            gate.reviewed(task, data["agent_id"], data["last_assistant_message"])
            save(path, task)
        elif action == "stop":
            try:
                gate.guard(root, policy, task)
            except ValueError as error:
                if message.startswith("【未交付】") or data.get("continuationActive"):
                    return ""
                return f"{error}。补验后再交付，确实受阻以【未交付】开头说明缺口。"
            if data.get("fullyIdle", True):
                path.unlink()
    return ""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    config = sub.add_parser("config", help="仅输出客户端 hook 配置")
    config.add_argument("client", choices=("codex", "agy"))
    enable = sub.add_parser("enable", help="在当前仓库安装提交门禁，按 JSON 参数数组固定验收命令")
    enable.add_argument("--verify", required=True, type=command)
    enable.add_argument("--benchmark", type=command)
    enable.add_argument("--browser", type=command)
    enable.add_argument("--archive", action="append", default=[])
    for flag in ("--expect", "--forbid"):
        enable.add_argument(flag, action="append", nargs=2, metavar=("FILE", "TEXT"), default=[])
    begin = sub.add_parser("begin", help="启动或补充同一工作树的任务")
    begin.add_argument("skills", nargs="*", help="按任务叠加 " + " ".join(sorted(events.SKILLS)))
    begin.add_argument("--readonly", action="store_true")
    for name in ("hook", "disable", "commit", "baseline", "check", "status", "finish", "cancel"):
        sub.add_parser(name)
    args = parser.parse_args()
    action = args.action
    if action == "config":
        command_line = f'python -B "{HERE.as_posix()}" hook'
        print(json.dumps(events.config(command_line, args.client), indent=2))
        return 0
    if action == "hook":
        data = json.load(sys.stdin.buffer)
        try:
            reason = native(data)
        except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
            reason = f"门禁异常 {error}"
        print(json.dumps(events.reply(data, reason)))
        return 0
    root = snapshot.root(Path.cwd())
    directory = folder(root)
    path = directory / "task.json"
    with exclusive(directory):
        policy = load(directory / "policy.json")
        task = load(path)
        if action in {"enable", "disable"}:
            if task:
                raise ValueError("已有进行中的任务")
            install(root, directory, args)
            return 0
        if not policy:
            raise ValueError("当前工作树未启用门禁")
        if action == "begin":
            if set(args.skills) - events.SKILLS:
                raise ValueError("未知技能")
            gate.start(root, policy, task, set(args.skills) | set(task.get("skills", [])), "", args.readonly)
            save(path, task)
        elif not task:
            raise ValueError("缺少任务基线")
        elif action in {"baseline", "check"}:
            task["result"] = "PENDING"
            for field in ("approved", "review", "fail", "runs", "after", "tested", "packages"):
                task.pop(field, None)
            if action == "baseline" and "benchmark" in task:
                raise ValueError("已锁定优化前基准，不能重复建立")
            save(path, task)
            if action == "baseline":
                gate.baseline(root, policy, task)
            else:
                gate.check(root, policy, task)
            save(path, task)
        elif action in {"commit", "finish", "cancel"}:
            if action != "cancel":
                gate.guard(root, policy, task, commit=action == "commit")
            if action != "commit":
                path.unlink()
            return 0
        elif action == "status":
            print(path)
            if task["result"] == "PASS":
                gate.guard(root, policy, task)
        print(dump(summary(task)))
        if action in {"check", "status"}:
            return {"PASS": 0, "REVIEW": 2}.get(task["result"], 1)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        sys.exit(f"FAIL {error}")
