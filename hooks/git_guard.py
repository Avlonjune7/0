"""Global command & Git guard hook for Codex and Antigravity.

Reads the PreToolUse payload on stdin and denies whole-repo staging, force pushes,
hard resets, and destructive disk/system commands.
Codex: no output means allow. Antigravity (--agy): prints a deny decision only when blocking.
"""
import json
import re
import shlex
import sys
from collections.abc import Iterator

GIT_GLOBAL_WITH_ARG = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path"}
WHOLE_REPO_PATHS = {".", ":/", ":", "*", "./", ".\\", ":/*"}
WHOLE_REPO_GLOBS = {"*", "**", "**/*"}
GIT_PATH_OPTIONS_WITH_ARG = {
    "checkout": {"-b", "-B", "--orphan", "--conflict"},
    "restore": {"-s", "--source", "--conflict"},
}
PATHSPEC_MAGIC = re.compile(r"^:\(([^)]*)\)(.*)$")
DYNAMIC_PATH = re.compile(r"\$(?:\w|\{|\(|[?$^])")
POWERSHELL_ESCAPE = re.compile(r"`(.)")
SHELL_LITERALS = r"""'[^']*(?:''[^']*)*'|"(?:[^"`\\]|`.|\\.)*"|`."""
COMMAND_PARTS = re.compile(rf"{SHELL_LITERALS}|(?P<separator>[;\n|&]+)")
LITERAL_PARTS = re.compile(SHELL_LITERALS)

CMD_PREFIX = r"^\s*(?:(?:sudo|cmd(?:\.exe)?\s+/c)\s+)?"
DESTRUCTIVE_PATTERNS = [
    (re.compile(rf"{CMD_PREFIX}(?:format(?:\.com)?\s+[a-z]:|diskpart\b|cipher\s+/w)", re.I), "磁盘格式化或擦除命令"),
    (re.compile(rf"{CMD_PREFIX}reg(?:\.exe)?\s+delete\s+hk(?:lm|cu|cr)\b", re.I), "高危注册表删除命令"),
    (re.compile(rf"""{CMD_PREFIX}(?:rm|del|erase|rmdir|rd)\b[^\n;]*\s["']?(?:/|[a-z]:\\?|\$home\b|~|\$env:userprofile\b|\.\.)(?:["']?(?:\s|$|/\*|\*))""", re.I), "针对根目录、盘符或用户主目录的删除命令"),
    (re.compile(rf"""{CMD_PREFIX}remove-item\b(?=[^\n;]*-recurse)(?=[^\n;]*(?:\s["']?(?:/|[a-z]:\\?(?:["']?(?:\s|$))|\$home\b|~|\$env:userprofile\b)))""", re.I), "Remove-Item -Recurse 针对盘符或用户主目录"),
]
INNER_KEYWORDS = ("git", "rm", "remove-item", "format", "diskpart", "cipher", "reg", "del", "erase", "rmdir", "rd")
SHELL_RUNNERS = {"cmd", "powershell", "pwsh", "bash", "sh", "zsh", "wsl"}


def extract_command(payload: dict) -> str:
    call = payload.get("toolCall")
    args = call.get("args") if isinstance(call, dict) else None
    args = args or payload.get("tool_input")
    if isinstance(args, str):
        return args
    if not isinstance(args, dict):
        return ""
    cmd = args.get("CommandLine") or args.get("command") or args.get("cmd") or args.get("input") or args.get("code") or ""
    if isinstance(cmd, list) and cmd and all(isinstance(arg, str) for arg in cmd) and cmd[0].strip():
        return shlex.join(cmd)
    return cmd if isinstance(cmd, str) else ""


def tokens(segment: str) -> list[str]:
    try:
        return shlex.split(segment, posix=True)
    except ValueError:
        return segment.split()


def git_args(tok: list[str]) -> list[str] | None:
    for i, t in enumerate(tok):
        if re.fullmatch(r"(?:.*[\\/])?git(?:\.exe)?", t, re.I):
            rest, j = tok[i + 1:], 0
            while j < len(rest) and rest[j].startswith("-"):
                j += 2 if rest[j] in GIT_GLOBAL_WITH_ARG else 1
            return rest[j:]
    return None


def short_flags(args: list[str]) -> str:
    return "".join(a[1:] for a in args if re.fullmatch(r"-[A-Za-z]+", a))


def whole_repo_path(path: str) -> bool:
    if match := PATHSPEC_MAGIC.fullmatch(path):
        magic, path = match.groups()
        if "literal" in magic.split(","):
            return path in {"", ".", "./", ".\\"}
        if not path:
            return True
    return path in WHOLE_REPO_PATHS or path.removeprefix("./") in WHOLE_REPO_GLOBS


def path_operands(sub: str, args: list[str]) -> list[str]:
    before = args
    after = []
    if "--" in args:
        boundary = args.index("--")
        before = args[:boundary]
        after = args[boundary + 1:]
        if sub == "checkout":
            return after

    paths = []
    operands = iter(before)
    for arg in operands:
        if arg in GIT_PATH_OPTIONS_WITH_ARG.get(sub, ()):
            next(operands, None)
        elif not arg.startswith("-"):
            paths.append(arg)
    return paths + after


def mask_literal_dollars(match: re.Match[str]) -> str:
    literal = match.group()
    if literal.startswith("'"):
        return literal.replace("$", "\x00")
    return POWERSHELL_ESCAPE.sub(lambda escape: "\x00" if escape[1] == "$" else escape[0], literal)


def violation(args: list[str], segment: str) -> str | None:
    if not args:
        return None
    sub, rest = args[0], args[1:]
    opts = [a for a in rest if a.startswith("-")]
    paths = path_operands(sub, rest) if sub in {"add", "checkout", "restore"} else [a for a in rest if not a.startswith("-")]
    modifies_paths = sub == "add" or sub in {"checkout", "restore"} and "--staged" not in opts
    if modifies_paths and any(DYNAMIC_PATH.search(p) for p in paths):
        # shlex removes quotes, so check again with literal dollars masked.
        masked_args = git_args(tokens(LITERAL_PARTS.sub(mask_literal_dollars, segment))) or []
        if any(DYNAMIC_PATH.search(p) for p in path_operands(sub, masked_args[1:])):
            return f"git {sub} 含动态路径，无法确认操作范围"
    if sub == "add":
        if any(whole_repo_path(p) for p in paths):
            return "git add 整库路径（. / :/ / *）"
        if not paths and ({"--all", "--update"} & set(opts) or set("Au") & set(short_flags(opts))):
            return "git add -A/-u 未限定路径"
    if sub == "commit" and ("--all" in opts or "a" in short_flags(opts)):
        return "git commit -a（会暂存全部已跟踪改动）"
    if sub == "push" and (any(o == "--force" or o.startswith("--force-with-lease") for o in opts) or "f" in short_flags(opts) or any(p.startswith("+") for p in paths)):
        return "git push 强推（含 --force / --force-with-lease；强推须由用户亲自执行）"
    if sub == "reset" and "--hard" in opts:
        return "git reset --hard"
    if sub == "clean" and ("--force" in opts or "f" in short_flags(opts)):
        return "git clean -f"
    if sub in {"checkout", "restore"} and modifies_paths and any(whole_repo_path(p) for p in paths):
        return f"git {sub} 整库丢弃工作区改动"
    return None


def command_segments(command: str) -> Iterator[str]:
    start = 0
    for part in COMMAND_PARTS.finditer(command):
        if part.lastgroup == "separator":
            yield command[start:part.start()]
            start = part.end()
    yield command[start:]


def check(command: str) -> str | None:
    for segment in command_segments(command):
        for rx, label in DESTRUCTIVE_PATTERNS:
            if rx.search(segment):
                return label
        tok = tokens(segment)
        args = git_args(tok)
        if args is not None and (reason := violation(args, segment)):
            return reason
        if tok and re.sub(r"^(?:.*[\\/])?([^\\/]+?)(?:\.exe)?$", r"\1", tok[0].lower()) in SHELL_RUNNERS:
            for inner in (t for t in tok[1:] if " " in t and any(kw in t.lower() for kw in INNER_KEYWORDS)):
                if reason := check(inner):
                    return reason
    return None


def main() -> int:
    agy = "--agy" in sys.argv
    try:
        payload = json.loads(sys.stdin.buffer.read())
    except ValueError:
        payload = None
    command = extract_command(payload) if isinstance(payload, dict) else ""
    reason = check(command) if command.strip() else "无法读取钩子载荷中的待执行命令"
    if not reason:
        return 0
    msg = f"全局安全护栏已拦截：{reason}。请按明确路径操作，或请用户亲自执行。"
    if agy:
        out = {"decision": "deny", "reason": msg}
    else:
        out = {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": msg}}
    sys.stdout.write(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
