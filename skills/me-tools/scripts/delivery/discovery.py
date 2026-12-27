"""Infer fixed argv from tracked baseline files without executing project code."""
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sys


LOCKS = {"pnpm-lock.yaml": "pnpm", "yarn.lock": "yarn", "package-lock.json": "npm",
         "npm-shrinkwrap.json": "npm", "bun.lock": "bun", "bun.lockb": "bun"}
TOOLS = {"cargo", "go", "make", *LOCKS.values()}


def resolve_tool(root: Path, name: str) -> str:
    """Skip implicit current-directory lookup and repository-local shims."""
    if name not in TOOLS:
        raise ValueError(f"未知工具：{name}")
    suffixes = (".exe", ".cmd", ".bat") if os.name == "nt" else ("",)
    for item in os.get_exec_path():
        directory = Path(item.strip('"'))
        if not directory.is_absolute():
            continue
        for suffix in suffixes:
            path = directory / (name + suffix)
            if (path.is_file() and os.access(path, os.X_OK)
                    and not path.is_relative_to(root) and not path.resolve().is_relative_to(root)):
                return str(path)
    raise ValueError(f"项目外的 PATH 中找不到验收工具：{name}")


def _usable(command):
    command = command.strip().rstrip(";").strip()
    return command not in {"", "true", "exit 0", ":"} and not re.fullmatch(
        r"""echo\s+["']?Error: no test specified["']?\s*&&\s*exit 1""", command, re.I)


def infer(root: Path, hashes: dict) -> dict:
    protected = {}

    def protect(*names):
        protected.update((name, hashes[name]) for name in names if name in hashes)

    def read(name):
        path = root / name
        if path.resolve() != path:
            raise ValueError(f"入口不能为链接：{name}")
        data = path.read_bytes()
        if sha256(data).hexdigest() != hashes[name]:
            raise ValueError(f"识别验收命令期间入口变化：{name}")
        return data.decode("utf-8-sig")

    package = json.loads(read("package.json")) if "package.json" in hashes else {}
    scripts = package.get("scripts", {}) if isinstance(package, dict) else None
    if not isinstance(scripts, dict) or not all(isinstance(value, str) for value in scripts.values()):
        raise ValueError("package.json 的 scripts 不是有效命令表")
    makefile = read("Makefile") if "Makefile" in hashes else ""

    def python(*names):
        for name in names:
            if name in hashes:
                protect(name)
                return [sys.executable, "-B", name]

    selected_scripts = []

    def make(target):
        if ":" in target:
            return None
        rule = re.search(rf"^{re.escape(target)}[ \t]*:(?![=:])([^\n]*(?:\n\t[^\n]*)*)", makefile, re.M)
        if rule and any(_usable(line.partition("#")[0].strip().lstrip(";@- "))
                        for line in rule[1].splitlines()):
            protect("Makefile")
            header, _, recipe = rule[1].partition("\n")
            selected_scripts.extend((header.partition(";")[2], recipe))
            # An untracked GNUmakefile otherwise takes precedence over the selected input.
            return ["make", "-f", "Makefile", target]

    def node(target):
        if _usable(scripts.get(target, "")):
            locks = hashes.keys() & LOCKS.keys()
            managers = {LOCKS[name] for name in locks}
            declared = str(package.get("packageManager", "")).partition("@")[0]
            if declared in LOCKS.values():
                manager = declared
            elif len(managers) > 1:
                raise ValueError("多个包管理器锁文件，无法确定 package.json 的验收工具")
            else:
                manager = next(iter(managers), "npm")
            protect("package.json", *locks)
            selected_scripts.append(scripts[target])
            return [manager, "run", target]

    def optional(names, targets):
        if argv := python(*names):
            return argv
        for target in targets:
            if argv := node(target) or make(target):
                return argv

    commands = []
    if primary := python("scripts/verify.py", "verify.py") or make("verify"):
        commands.append(primary)
    else:
        if "Cargo.toml" in hashes:
            protect("Cargo.toml", "Cargo.lock")
            locked = ["--locked"] if "Cargo.lock" in hashes else []
            commands.append(["cargo", "test", *locked, "--workspace"])
        if "go.mod" in hashes:
            protect("go.mod", "go.sum")
            commands.append(["go", "test", "-count=1", "./..."])
        if verify := node("verify"):
            commands.append(verify)
        else:
            commands.extend(argv for target in ("check", "test") if (argv := node(target)))
        if not commands and (fallback := make("check") or make("test")):
            commands.append(fallback)
        python_tests = any(re.search(r"(?:^|/)(?:test_[^/]+|[^/]+_test)\.py$", name) for name in hashes)
        if python_tests and not any(map(_runs_pytest, selected_scripts)):
            protect("pytest.ini", "pyproject.toml", "tox.ini", "setup.cfg")
            commands.append([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider"])

    benchmark = optional(("scripts/benchmark.py", "benchmark.py"), ("benchmark", "bench"))
    browser = optional(("scripts/verify_browser.py", "verify_browser.py", "scripts/test_browser.py",
                        "scripts/e2e.py"), ("test:e2e", "test:browser", "e2e", "verify-browser"))
    return dict(verify=commands[0] if commands else None, extra=commands[1:], benchmark=benchmark,
                browser=browser, archives=[], expect=[], forbid=[], protected=protected)


def _runs_pytest(script):
    # Only suppress discovery for direct suite runs, not mentions or targeted tests.
    return any(re.fullmatch(r"(?:python3?(?: -B)? -m )?pytest(?:\s+-(?:q+|v+))*", part.strip().lstrip("@"))
               for part in re.split(r"&&|[;\n]", script))
