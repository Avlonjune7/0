"""Preview or explicitly manage local delivery hooks, separately from skill deployment."""
import argparse
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tempfile

PREFIX = "hook.delivery-judge."
EVENT = "prepare-commit-msg"


EVENTS = runpy.run_path(str(Path(__file__).resolve().parents[1] / "skills/me-tools/scripts/delivery/events.py"))
command = EVENTS["command"]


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


def client_plan(root, client, remove):
    judge = root / "skills/me-tools/scripts/judge.py"
    if not remove and (not judge.is_file() or b"auto-commit" not in judge.read_bytes()):
        raise ValueError(f"请先分发支持自动任务的版本 {judge}")
    expected = EVENTS["config"](command(judge, "hook"), client)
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
            if remove:
                entries.remove(group)
                if not entries:
                    del hooks[event]
    if remove and found and not hooks:
        del data[section]
    # Refuse drift and duplicates, including a second registration under a different group.
    if len(list(judge_commands(data))) != (0 if remove else len(found)):
        raise ValueError(f"存在非预期或重复的交付钩子 {path}")
    present = len(found) == len(groups)
    if not remove:
        for event, entries in groups.items():
            if event not in found:
                hooks.setdefault(event, []).extend(entries)
    updated = (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode() if data else None
    if remove and not found:
        updated = original
    print(f"{path} {'OK' if present else 'missing'}  {command(judge, 'hook')}")
    return path, original, updated, present


def git(*args, optional=False):
    result = subprocess.run(["git", *args], capture_output=True, encoding="utf-8")
    if result.returncode and not (optional and result.returncode == 1 and not result.stderr):
        raise ValueError(result.stderr or f"git {args[0]} failed")
    return result.stdout


def git_plan(home):
    version = re.search(r"(\d+)\.(\d+)", git("--version"))
    if not version or tuple(map(int, version.groups())) < (2, 56):
        raise ValueError("需要 Git 2.56+")
    cmd = command(home / ".codex/skills/me-tools/scripts/judge.py", "auto-commit")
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
    if own:
        direct = git(*args, "--no-includes", r"^hook\.", optional=True).split("\0")
        if sorted(own) != sorted(expected.items()) or any(k + "\n" + v not in direct for k, v in own):
            raise ValueError(f"Git 配置冲突 {PREFIX}")
    print(f"{PREFIX}event={EVENT} {'OK' if own else 'missing'}  {cmd}")
    return expected, bool(own)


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
    plans = [client_plan(home / ".codex", "codex", args.remove),
             client_plan(home / ".gemini/config", "agy", args.remove)]
    expected, registered = git_plan(home)
    if args.check:
        return int(not registered or not all(plan[3] for plan in plans))
    if not (args.install or args.remove):
        print("仅预览。安装后请在客户端检查信任并开启新会话。")
        return 0
    undo = []
    try:
        for path, old, new, present in plans:
            if (args.remove and old != new) or (args.install and not present):
                write(path, old, new)
                undo.append((write, (path, new, old)))
        if registered == args.remove:
            pairs = list(expected.items())
            for key, value in reversed(pairs) if args.remove else pairs:
                change(key, value, args.remove)
                undo.append((change, (key, value, not args.remove)))
    except Exception:
        for fn, params in reversed(undo):
            fn(*params)
        raise
    print("已撤销" if args.remove else "已安装。请在客户端检查信任并开启新会话。")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
