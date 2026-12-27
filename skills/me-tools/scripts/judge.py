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

if sys.flags.isolated:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from delivery import evaluation, events, gate, snapshot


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


REVIEW_HINT = ("逐项核实，能修就修。由 AI 自主决定工程保留项，用 keep 从标准输入记录，"
               "每行「编号[,编号] 具体依据」。仅重大取舍或缺授权才问用户。处理后重跑 check。")


def summary(task, policy):
    result = {k: task[k] for k in ("skills", "readonly", "no_commit", "write_scope", "result",
                                   "runs", "fail", "review", "benchmark") if k in task}
    if task.get("continued"):
        result["continued"] = task["continued"]
    if "0-review" in task["skills"] and "before" in task:
        files, refs = evaluation.review_evidence(task)
        result["review_evidence"] = dict(target=task.get("review_target", "tracked"),
                                         files=len(files), referenced=len(refs))
    for key in ("metrics", "after"):
        if key in task:
            result[key] = task[key]["counts"]
    if task.get("notices"):
        result["notices"] = task["notices"]
    if "automatic" in task:
        result["task_id"] = task["nonce"][:12]
        result["commands"] = {k: policy.get(k) for k in ("verify", "benchmark", "browser")}
        if policy.get("extra"):
            result["commands"]["extra"] = policy["extra"]
    if task.get("accepted"):
        result["accepted"] = sorted(task["accepted"])
    if task.get("result") == "REVIEW":
        result.update(next="keep", instruction=REVIEW_HINT)
    if task.get("registered") and task["result"] in {"PENDING", "READY"}:
        result["next"] = "baseline" if evaluation.needs_baseline(policy, task) else "check"
    return result


def guidance(task, policy):
    if "0-review" in task["skills"]:
        if task.get("review_unavailable"):
            return f"只读。{task['review_unavailable']}，请报告独评缺口，不能签发 PASS。"
        if task.get("scope") == []:
            return "只读。指定范围没有可独评的文件，请报告空范围，不能签发 PASS。"
    flags = "只读。" if task["readonly"] else "禁止提交。" if task["no_commit"] else ""
    entry = f'python -B "{HERE}"'
    if task["readonly"] and task["result"] == "PASS":
        return (f"门禁已登记 {task['skills']}。只读静态检查 PASS，收尾自动复查，无需重跑。"
                f"仍需核对实际内容。{' '.join(task.get('notices', []))}")
    # Some client shells do not export a conversation ID. Only the owning hook
    # receives this task-specific suffix, never the public status/task ID.
    if task.get("session"):
        flags += f"复核保留项用 keep --context {task['nonce'][12:]} 记录。"
    if task["result"] == "REVIEW":
        return f"门禁 REVIEW，运行 {entry} status 查看待处理项。{flags}{REVIEW_HINT}"
    if not task["readonly"]:
        if evaluation.needs_baseline(policy, task):
            flags += "改动前先运行 baseline。"
        if "automatic" in task:
            required = [policy.get("verify"), *policy.get("extra", [])]
            flags += (f"必验 {dump(required)}。" if policy.get("verify") else
                      "用 begin --verify 补必验命令（JSON 参数数组）。")
    return f"门禁 {', '.join(task['skills'])}。{flags}交付前运行 {entry} check。"


def native(data):
    action, session, skills, message = events.decode(data)
    if not session or not data.get("cwd") or data.get("rootConversationId") not in (None, "", session):
        return ""
    user_input = data.get("hook_event_name") == "UserPromptSubmit" or (
        data.get("hookEventName") == "PreInvocation" and data.get("invocationNum", 0) == 0)
    prompt = (data.get("prompt") or data.get("lastUserInput") or "").strip() if user_input else ""
    approval = prompt.startswith("确认保留 ")
    cancel = prompt == "取消门禁任务"
    if action == "ignore" and not user_input:
        return ""
    try:
        root = snapshot.root(Path(data["cwd"]))
    except ValueError:
        return ""
    directory = folder(root)
    path = directory / "task.json"
    pending = directory / "handoff.json"
    flag = directory / ("intent-" + hashlib.sha256(session.encode()).hexdigest())
    limits = events.restrictions(prompt)
    if action != "start" and not path.exists() and not flag.exists() and not any(limits.values()):
        return ""
    with exclusive(directory):
        task = load(path)
        policy = load(directory / "policy.json")
        if not policy and task:
            policy = task["automatic"]
        if user_input and not approval:
            flag.unlink(missing_ok=True)
            if not task and action != "start" and any(limits.values()):
                # Remember restrictions, never the prompt, until the first observed skill read.
                save(flag, limits)
        if action == "stop":
            flag.unlink(missing_ok=True)
        owner = task and task.get("session") == session
        if user_input and "automatic" in task and (cancel and owner or
                prompt == f"取消门禁任务 {task['nonce'][:12]}"):
            path.unlink()
            return "已取消本次门禁任务，没有签发 PASS，不提交。"
        if not approval and (action == "start" or (owner and any(limits.values()))):
            if task.get("session") and not owner:
                raise ValueError("工作树已有另一会话的任务，请先核对归属。")
            if not user_input:
                limits.update(load(flag))
            automatic = not task and not policy
            if automatic:
                task["automatic"] = policy
            if data.get("hookEventName"):
                task["review_unavailable"] = "当前 Antigravity 钩子没有独立 reviewer 回传事件"
            changed = gate.start(root, policy, task, skills, session, limits["readonly"], lambda state: save(path, state),
                                 staged=limits["staged"] and "0-review" in skills.union(task.get("skills", ())),
                                 no_commit=limits["no_commit"])
            flag.unlink(missing_ok=True)
            if not changed and not user_input:
                return ""
            if automatic and pending.exists():
                previous = load(pending)
                pending.unlink()
                if previous.get("key") and previous["key"] == gate.handoff_key(task, task["before"], previous["paths"]):
                    task["continued"] = previous["paths"]
                    save(path, task)
            if ("automatic" in task and task["readonly"] and task["result"] == "PENDING"
                    and not {"me-ui", "0-review"}.intersection(task["skills"])):
                evaluation.check(root, policy, task, at_registration=True)
                save(path, task)
            return guidance(task, policy)
        if not task or (task["session"] and not owner):
            return ""
        if task["readonly"] and action == "edit":
            return "当前任务只读，禁止写入"
        if approval:
            if not owner:
                return ""
            try:
                reasons = evaluation.decisions([prompt.removeprefix("确认保留 ")])
                evaluation.keep(root, policy, task, reasons, source="user")
            except ValueError as error:
                return f"确认未生效：{error}"
            save(path, task)
            return "已记录指定决定。自主处理剩余项后重新运行 check。"
        if action == "reviewer" and "0-review" in task["skills"] and "before" in task:
            gate.reviewed(task, data["agent_id"], data["last_assistant_message"])
            save(path, task)
        elif action == "stop":
            try:
                current = gate.guard(root, policy, task)
            except ValueError as error:
                if message.lstrip().startswith("【未交付】") or data.get("continuationActive"):
                    return ""
                return f"{error}。{guidance(task, policy)}确实受阻以【未交付】开头说明缺口。"
            if data.get("fullyIdle", True):
                # Record only verified changes still pending in this worktree.
                # A later task must match the exact session and snapshot and run its own checks.
                if current == task["tested"] and (changes := gate.pending_changes(task)):
                    if key := gate.handoff_key(task, current, changes):
                        save(pending, {"key": key, "paths": changes})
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
    begin.add_argument("--scope", action="append", metavar="PATH", help="锁定写入范围，可重复指定仓库相对路径")
    review = begin.add_mutually_exclusive_group()
    review.add_argument("--review-scope", action="append", metavar="PATH", help="锁定用户指定的独评路径，可重复")
    review.add_argument("--review-staged", action="store_true", help="仅独评暂存区")
    begin.add_argument("--no-commit", action="store_true", help="允许验收和收尾，禁止提交")
    for name in ("verify", "browser", "benchmark"):
        begin.add_argument("--" + name, type=command, help="自动任务补充缺少的验收命令")
    sub.add_parser("auto-commit", help="Git 全局钩子，仅复查活动任务").add_argument("git_args", nargs=argparse.REMAINDER)
    sub.add_parser("scan", help="只做预检，不执行项目必验、不放行")
    keep = sub.add_parser("keep", help="从标准输入逐行记录 REVIEW 保留项，每行：编号[,编号] 具体依据")
    keep.add_argument("--context", help="原会话登记提示中的任务标识，仅用于未提供会话环境变量的客户端")
    check = sub.add_parser("check", help="核对现场并执行必验")
    check.add_argument("--fresh", action="store_true", help="忽略上次的命令记录，重新执行本次必验")
    for name in ("hook", "disable", "commit", "baseline", "status", "finish", "cancel"):
        sub.add_parser(name)
    args = parser.parse_args()
    action = args.action
    if action == "config":
        command_line = events.command(Path(__file__).absolute(), "hook")
        print(json.dumps(events.config(command_line, args.client), indent=2))
        return 0
    if action == "hook":
        data = json.load(sys.stdin.buffer)
        try:
            reason = native(data)
        except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
            reason = f"门禁异常 {error}"
            if events.decode(data)[0] == "start":
                print(json.dumps(events.reject(data, reason)))
                return 0
        print(json.dumps(events.reply(data, reason)))
        return 0
    root = snapshot.root(Path.cwd())
    directory = folder(root)
    path = directory / "task.json"
    # A sandboxed reader can inspect an atomic result without creating a lock in the user's home.
    quick_read = action == "status" or (action == "check" and not args.fresh)
    if quick_read and path.is_file() and not (directory / "busy").exists():
        current = load(path)
        if "automatic" in current and current["readonly"] and current["result"] == "PASS":
            policy = current["automatic"]
            gate.guard(root, policy, current)
            if (directory / "busy").exists() or current != load(path):
                raise ValueError("检查期间任务发生变化")
            if action == "status":
                print(path)
            print(dump(summary(current, policy)))
            return 0
    if action == "auto-commit":
        if not path.exists() and not (directory / "busy").exists():
            return 0
        action = "commit"
    if action == "keep":
        if sys.stdin.isatty():
            raise ValueError("请通过标准输入提供保留项，每行：编号[,编号] 具体依据")
        reasons = evaluation.decisions(sys.stdin.buffer.read().decode("utf-8-sig").splitlines())
    with exclusive(directory):
        policy = load(directory / "policy.json")
        task = load(path)
        if action in {"enable", "disable"}:
            if task:
                raise ValueError("已有进行中的任务")
            install(root, directory, args)
            return 0
        if not policy and task:
            policy = task["automatic"]
        if not policy and "automatic" not in task:
            raise ValueError("当前工作树没有活动技能任务或固定门禁")
        if action == "begin":
            if set(args.skills) - events.SKILLS:
                raise ValueError("未知技能")
            gate.start(root, policy, task, set(args.skills), "", args.readonly, lambda state: save(path, state),
                       scope=args.scope, no_commit=args.no_commit, review_scope=args.review_scope,
                       staged=args.review_staged)
            commands = {name: value for name in ("verify", "browser", "benchmark") if (value := getattr(args, name))}
            if commands:
                gate.add_commands(task, policy, commands)
                save(path, task)
        elif not task:
            raise ValueError("缺少任务基线")
        elif action == "keep":
            if not task.get("skills"):
                raise ValueError("仅已登记的技能任务可自主复核")
            if task.get("session"):
                owner = os.getenv("CODEX_THREAD_ID") or os.getenv("AGY_CONVERSATION_ID")
                if ((owner and owner != task["session"]) or (not owner and not args.context)
                        or (args.context is not None and args.context != task["nonce"][12:])):
                    raise ValueError("请在原会话运行 keep，缺少会话标识时使用登记提示中的 --context")
            evaluation.keep(root, policy, task, reasons, source="agent")
            save(path, task)
            print(dump({"recorded": len(reasons), "remaining": len(task["review"]),
                        "result": task["result"], "next": "keep" if task["review"] else "check"}))
            return 2 if task["review"] else 0
        elif action in {"baseline", "check", "scan"}:
            if not task.get("registered"):
                raise ValueError("登记未完成，核对现场后重新登记")
            if action == "baseline":
                evaluation.baseline(root, policy, task)
                gate.invalidate(task)
            else:
                gate.invalidate(task)
                if action == "check" and args.fresh:
                    task.pop("reuse", None)
                # A failed or interrupted check must not leave reusable evidence on disk.
                save(path, {k: v for k, v in task.items() if k != "reuse"})
                evaluation.check(root, policy, task, scan_only=action == "scan")
            save(path, task)
        elif action in {"commit", "finish", "cancel"}:
            if action == "cancel" and "automatic" in task:
                raise ValueError("自动任务由用户在原会话发送「取消门禁任务」关闭")
            if action == "finish" and task["session"]:
                raise ValueError("客户端任务由 Stop 复查后关闭")
            if action != "cancel":
                gate.guard(root, policy, task, commit=action == "commit")
            if action != "commit":
                path.unlink()
            return 0
        elif action == "status":
            print(path)
            if task["result"] == "PASS":
                gate.guard(root, policy, task)
        print(dump(summary(task, policy)))
        if action == "scan" and task["result"] == "READY":
            return 0
        if action in {"scan", "check", "status"}:
            return {"PASS": 0, "REVIEW": 2}.get(task["result"], 1)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        sys.exit(f"FAIL {error}")
