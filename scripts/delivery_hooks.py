"""Manage Git commit safety. Retire only exact copies of our former client handlers."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

PREFIX = "hook.delivery-judge."
EVENT = "prepare-commit-msg"
JUDGE = ".agents/skills/me-tools/scripts/judge.py"


def command(judge, action):
    python = Path(sys.executable).as_posix()
    path = judge.as_posix()
    if any(c in python + path for c in '"$`%\r\n'):
        raise ValueError("无法安全引用解释器或脚本路径")
    if re.search(r"[^A-Za-z0-9:/_.-]", python):
        python = f'"{python}"'
    return f'{python} -I -B "{path}" {action}'


def legacy_config(command: str, client: str) -> dict:
    handler = {"type": "command", "command": command, "timeout": 60}
    group = {"hooks": [handler]}
    if client == "codex":
        return {"hooks": {
            "UserPromptSubmit": [group],
            "PreToolUse": [{"matcher": "^(Bash|exec_command|read_file|apply_patch)$", **group}],
            "SubagentStop": [{"matcher": "^reviewer$", **group}],
            "Stop": [group],
        }}
    if client == "agy":
        return {"delivery": {
            "PreInvocation": [handler],
            "PreToolUse": [{"matcher": "run_command|read_file|write_file|edit_file", **group}],
            "Stop": [handler],
        }}
    raise ValueError(f"unknown hook client: {client}")


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("hooks.json 有重复键")
    return result


def judge_commands(data):
    if isinstance(data, dict):
        for key, value in data.items():
            if key == "command" and isinstance(value, str):
                if "me-tools/scripts/judge.py" in value.lower().replace("\\", "/"):
                    yield value
            else:
                yield from judge_commands(value)
    elif isinstance(data, list):
        for item in data:
            yield from judge_commands(item)


def client_plan(root, client):
    judge = root / "skills/me-tools/scripts/judge.py"
    expected = legacy_config(command(judge, "hook"), client)
    path = root / "hooks.json"
    if path.is_symlink():
        raise ValueError(f"拒绝替换链接 {path}")
    original = path.read_bytes() if path.exists() else None
    data = json.loads(original, object_pairs_hook=unique) if original is not None else {}
    section, groups = next(iter(expected.items()))
    if not isinstance(data, dict) or not isinstance(data.get(section, {}), dict):
        raise ValueError(f"配置结构冲突 {path}")
    hooks = data.setdefault(section, {})
    found = set()
    for event, (group,) in groups.items():
        entries = hooks.get(event, [])
        if not isinstance(entries, list):
            raise ValueError(f"事件结构冲突 {path} {event}")
        if group in entries:
            found.add(event)
            entries.remove(group)
            if not entries:
                del hooks[event]
    if found and not hooks:
        del data[section]
    # Refuse drift and duplicates, including a second registration under a different group.
    if any(judge_commands(data)):
        raise ValueError(f"存在非预期或重复的交付钩子 {path}")
    updated = (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode() if data else None
    if found:
        print(f"将移除 {path} 中 {len(found)} 项旧流程钩子")
    return path, original, updated if found else original


def git(*args, optional=False):
    result = subprocess.run(["git", *args], capture_output=True, encoding="utf-8")
    if result.returncode and not (optional and result.returncode == 1 and not result.stderr):
        raise ValueError(result.stderr or f"git {args[0]} failed")
    return result.stdout


def git_plan(home):
    version = re.search(r"(\d+)\.(\d+)", git("--version"))
    if not version or tuple(map(int, version.groups())) < (2, 56):
        raise ValueError("需要 Git 2.56+")
    cmd = command(home / JUDGE, "auto-commit")
    previous = command(home / ".codex/skills/me-tools/scripts/judge.py", "auto-commit")
    expected = {PREFIX + "command": cmd, PREFIX + "event": EVENT}
    args = ["config", "get", "--global", "--null", "--all", "--show-names", "--regexp"]
    rows = git(*args, "--includes", r"^hook\.", optional=True).split("\0")
    own = []
    for row in rows:
        key, _, value = row.partition("\n")
        if key.startswith(PREFIX):
            own.append((key, value))
        elif key.endswith(".command") and "me-tools/scripts/judge.py" in value.lower().replace("\\", "/"):
            raise ValueError(f"重复 Git 钩子 {key}")
    installed = None
    if own:
        direct = git(*args, "--no-includes", r"^hook\.", optional=True).split("\0")
        installed = dict(own).get(PREFIX + "command")
        valid = {**expected, PREFIX + "command": installed}
        if (installed not in (cmd, previous) or sorted(own) != sorted(valid.items())
                or any(k + "\n" + v not in direct for k, v in own)):
            raise ValueError(f"Git 配置冲突 {PREFIX}")
    status = "OK" if installed == cmd else "migration needed" if installed else "missing"
    print(f"{PREFIX}event={EVENT} {status}  {cmd}")
    return expected, installed


def write(path, old, new):
    if path.is_symlink() or (path.read_bytes() if path.exists() else None) != old:
        raise ValueError(f"配置已变化 {path}")
    if new is None:
        path.unlink()
        return
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        tmp = Path(stream.name)
        stream.write(new)
    try:
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def change(key, value, remove):
    if remove:
        git("config", "unset", "--global", "--fixed-value", "--value", value, key)
    else:
        git("config", "set", "--global", "--append", key, value)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group()
    for action in ("install", "check", "remove"):
        actions.add_argument("--" + action, action="store_true")
    args = parser.parse_args()
    home = Path.home()
    plans = [client_plan(home / ".codex", "codex"),
             client_plan(home / ".gemini/config", "agy")]
    expected, installed = git_plan(home)
    key = PREFIX + "command"
    if args.check or args.install:
        judge = home / JUDGE
        if not judge.is_file() or b"check_private_index" not in judge.read_bytes():
            raise ValueError("请先分发含 Git 提交保护的 me-tools")
    if args.check:
        return int(installed != expected[key] or any(old != new for _, old, new in plans))
    if not (args.install or args.remove):
        print("仅预览。--install 保留 Git 保护，移除旧流程钩子。")
        return 0
    undo = []
    try:
        for path, old, new in plans:
            if old != new:
                write(path, old, new)
                undo.append((write, (path, new, old)))
        if args.install and installed and installed != expected[key]:
            # Switch a known registration in place, without a gap in commit protection.
            git("config", "set", "--global", "--fixed-value", "--value", installed, key, expected[key])
        elif bool(installed) == args.remove:
            if installed:
                expected[key] = installed
            pairs = list(expected.items())
            for key, value in reversed(pairs) if args.remove else pairs:
                change(key, value, args.remove)
                undo.append((change, (key, value, not args.remove)))
    except Exception:
        for fn, params in reversed(undo):
            fn(*params)
        raise
    print("已撤销" if args.remove else "Git 提交保护已启用，客户端流程钩子已移除。")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
