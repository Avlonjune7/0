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
from delivery import catalog, evaluation, gate, snapshot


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
    for key in ("metrics", "after"):
        if key in task:
            result[key] = task[key]["counts"]
    if task.get("notices"):
        result["notices"] = task["notices"]
    if "inferred" in task:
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


def main():
    # Already-running clients may still send events after their hooks are removed.
    if sys.argv[1:] == ["hook"]:
        print("{}")
        return 0

    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    enable = sub.add_parser("enable", help="在当前仓库安装提交门禁，按 JSON 参数数组固定验收命令")
    enable.add_argument("--verify", required=True, type=command)
    enable.add_argument("--benchmark", type=command)
    enable.add_argument("--browser", type=command)
    enable.add_argument("--archive", action="append", default=[])
    for flag in ("--expect", "--forbid"):
        enable.add_argument(flag, action="append", nargs=2, metavar=("FILE", "TEXT"), default=[])
    begin = sub.add_parser("begin", help="启动或补充同一工作树的任务")
    begin.add_argument("skills", nargs="*", help="按任务叠加 " + " ".join(sorted(catalog.SKILLS)))
    begin.add_argument("--readonly", action="store_true")
    begin.add_argument("--scope", action="append", metavar="PATH", help="锁定写入范围，可重复指定仓库相对路径")
    begin.add_argument("--no-commit", action="store_true", help="允许验收和收尾，禁止提交")
    for name in ("verify", "browser", "benchmark"):
        begin.add_argument("--" + name, type=command, help="补充缺少的验收命令")
    sub.add_parser("auto-commit", help="Git 提交保护").add_argument("git_args", nargs=argparse.REMAINDER)
    inspect = sub.add_parser("scan", help="指定技能或 ZIP 时独立静态检查，无参数时预检显式任务")
    inspect.add_argument("skills", nargs="*")
    inspect.add_argument("--archive", action="append", default=[])
    sub.add_parser("keep", help="从标准输入逐行记录 REVIEW 保留项，每行：编号[,编号] 具体依据")
    check = sub.add_parser("check", help="核对现场并执行必验")
    check.add_argument("--fresh", action="store_true", help="忽略上次的命令记录，重新执行本次必验")
    for name in ("disable", "commit", "baseline", "status", "finish", "cancel"):
        sub.add_parser(name)
    args = parser.parse_args()
    action = args.action
    root = snapshot.root(Path.cwd())
    directory = folder(root)
    path = directory / "task.json"
    if action == "scan" and (args.skills or args.archive):
        skills = set(args.skills)
        if skills - {"me-docs", "me-ui", "0-optimize"}:
            raise ValueError("独立扫描支持 me-docs、me-ui、0-optimize 或 --archive")
        report = evaluation.inspect(root, skills, args.archive)
        print(dump(report))
        return {"READY": 0, "REVIEW": 2, "FAIL": 1}[report["result"]]
    if action == "auto-commit":
        snapshot.check_private_index(root)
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
        owner = os.getenv("CODEX_THREAD_ID") or os.getenv("AGY_CONVERSATION_ID")
        if task.get("owner") and task["owner"] != owner and action not in {"status", "commit"}:
            raise ValueError("已有另一会话的显式任务，请在原会话处理")
        if action == "cancel" and task:
            path.unlink()
            return 0
        if not policy and task:
            policy = task["inferred"]
        if action == "begin":
            if set(args.skills) - catalog.SKILLS:
                raise ValueError("未知技能")
            if not task:
                if not policy:
                    task["inferred"] = policy
                if owner:
                    task["owner"] = owner
            gate.start(root, policy, task, set(args.skills), args.readonly, lambda state: save(path, state),
                       scope=args.scope, no_commit=args.no_commit)
            commands = {name: value for name in ("verify", "browser", "benchmark") if (value := getattr(args, name))}
            if commands:
                gate.add_commands(task, policy, commands)
                save(path, task)
        elif not task:
            raise ValueError("没有显式验收任务")
        elif action == "keep":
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
        elif action in {"commit", "finish"}:
            gate.guard(root, policy, task, commit=action == "commit")
            if action == "finish":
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
