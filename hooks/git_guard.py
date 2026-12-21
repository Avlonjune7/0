"""Global command & Git guard hook for Codex and Antigravity.

Reads the PreToolUse payload on stdin and denies whole-repo staging, force pushes,
hard resets, and destructive disk/system commands.
Codex: no output means allow. Antigravity (--agy): prints a deny decision only when blocking.
"""
import json
import posixpath
import re
import shlex
import sys
from collections.abc import Iterator

GIT_GLOBAL_WITH_ARG = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path"}
WHOLE_REPO_PATHS = {".", ":", "*", "**", "**/*"}
GIT_OPTIONS_WITH_ARG = {
    "checkout": {"-b", "-B", "--orphan", "--conflict"},
    "switch": {"-c", "-C", "--create", "--force-create", "--orphan", "--conflict"},
    "restore": {"-s", "--source", "--conflict"},
    "push": {"-o", "--push-option", "--repo", "--receive-pack", "--exec"},
}
PATHSPEC_MAGIC = re.compile(r"^:\(([^)]*)\)(.*)$")
DYNAMIC_PATH = re.compile(r"\$(?:\w|\{|\(|[?$^])")
POWERSHELL_ESCAPE = re.compile(r"`(.)")
SHELL_LITERALS = r"""'[^']*(?:''[^']*)*'|"(?:[^"`\\]|`.|\\.)*"|`."""
COMMAND_PARTS = re.compile(rf"{SHELL_LITERALS}|(?P<separator>[;\n|&]+)")
LITERAL_PARTS = re.compile(SHELL_LITERALS)
JS_TOKENS = re.compile(
    r"//[^\n]*|/\*.*?\*/|"
    r"(?:^|(?<=[=(:,\[!]))\s*/(?![*/])(?:\\.|[^/\\\r\n])+/[a-z]*|"  # Regex literal in expression position.
    r"""'(?:\\.|[^'\\])*'|"(?:\\.|[^"\\])*"|`(?:\\.|[^`\\])*`|[\w$]+|\S""",
    re.S,
)
JS_ESCAPE = re.compile(r"\\(u\{[\da-fA-F]{1,6}\}|u[\da-fA-F]{4}|x[\da-fA-F]{2}|\r?\n|.)", re.S)

CMD_PREFIX = r"^\s*(?:(?:sudo|cmd(?:\.exe)?\s+/c)\s+)?"
DELETE_COMMAND = re.compile(rf"{CMD_PREFIX}(?:rm|del|erase|rmdir|rd|remove-item)\b", re.I)
DESTRUCTIVE_PATTERNS = [
    (re.compile(rf"{CMD_PREFIX}(?:format(?:\.com)?\s+[a-z]:|diskpart\b|cipher\s+/w)", re.I), "磁盘格式化或擦除命令"),
    (re.compile(rf"{CMD_PREFIX}reg(?:\.exe)?\s+delete\s+hk(?:lm|cu|cr)\b", re.I), "高危注册表删除命令"),
    (re.compile(rf"""{CMD_PREFIX}(?:rm|del|erase|rmdir|rd)\b[^\n;]*\s["']?(?:/|[a-z]:\\?|(?:\$home|~|\$env:userprofile)[\\/]*|\.\.)(?:["']?(?:\s|$|/\*|\*))""", re.I), "针对根目录、盘符或用户主目录的删除命令"),
    (re.compile(rf"""{CMD_PREFIX}remove-item\b(?=[^\n;]*-recurse)(?=[^\n;]*(?:\s["']?(?:/|[a-z]:\\?(?:["']?(?:\s|$))|\$home\b|~|\$env:userprofile\b)))""", re.I), "Remove-Item -Recurse 针对盘符或用户主目录"),
]
INNER_KEYWORDS = ("git", "rm", "remove-item", "format", "diskpart", "cipher", "reg", "del", "erase", "rmdir", "rd")
SHELL_RUNNERS = {"cmd", "powershell", "pwsh", "bash", "sh", "zsh", "wsl"}


def unescape_js(match: re.Match[str]) -> str:
    value = match[1]
    if len(value) > 1 and value[0] in "ux":
        point = int(value[1:].strip("{}"), 16)
        return chr(point) if point <= 0x10FFFF else match[0]
    return {"n": "\n", "r": "\r", "t": "\t", "\n": "", "\r\n": ""}.get(value, value)


def code_commands(code: str) -> Iterator[str]:
    # Inspect literal cmd properties of exec_command calls without running JavaScript.
    parts = [t for t in JS_TOKENS.findall(code) if not t.startswith(("//", "/*"))]
    objects = []
    for i, token in enumerate(parts):
        if token == "{":
            objects.append(parts[i - 2:i] == ["exec_command", "("])
        elif token == "}" and objects:
            objects.pop()
        elif (objects and objects[-1] and token in {"cmd", "'cmd'", '"cmd"'}
              and parts[i - 1] in {"{", ","} and parts[i + 1:i + 2] == [":"]):
            start = i + 2
            while start < len(parts) and parts[start] == "(":
                start += 1
            if parts[start:start + 3] == ["String", ".", "raw"]:
                start += 3
                if start < len(parts) and parts[start].startswith("`"):
                    yield parts[start][1:-1]
            elif start < len(parts) and parts[start][0] in "'\"`":
                yield JS_ESCAPE.sub(unescape_js, parts[start][1:-1])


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
    literal = False
    if match := PATHSPEC_MAGIC.fullmatch(path):
        magic, path = match.groups()
        literal = "literal" in magic.split(",")
    elif path.startswith(":/"):
        path = path[2:]
    path = posixpath.normpath(path.replace("\\", "/"))
    return path == "." if literal else path in WHOLE_REPO_PATHS


def split_args(sub: str, args: list[str]) -> tuple[list[str], list[str]]:
    opts, paths = [], []
    with_value = GIT_OPTIONS_WITH_ARG.get(sub, ())
    operands = iter(args)
    for arg in operands:
        if arg == "--":
            if sub == "checkout":
                paths.clear()  # A preceding revision is not a path.
            paths.extend(operands)
            break
        if not arg.startswith("-"):
            paths.append(arg)
            continue
        if arg in with_value:
            next(operands, None)
            continue
        if not arg.startswith("--") and with_value:
            # A short option may consume the rest of its token, e.g. -bfeature or -sSTABLE.
            for i, flag in enumerate(arg[1:], 1):
                if "-" + flag in with_value:
                    if i == len(arg) - 1:
                        next(operands, None)
                    arg = arg[:i]
                    break
        opts.append(arg)
    return opts, paths


def mask_literal_dollars(match: re.Match[str]) -> str:
    literal = match.group()
    if literal.startswith("'"):
        return literal.replace("$", "\x00")
    return POWERSHELL_ESCAPE.sub(lambda escape: "\x00" if escape[1] == "$" else escape[0], literal)


def violation(args: list[str], segment: str) -> str | None:
    if not args:
        return None
    sub, rest = args[0], args[1:]
    opts, paths = split_args(sub, rest)
    flags = short_flags(opts)
    force = "--force" in opts or "f" in flags
    staged_only = ("--staged" in opts or "S" in flags) and not ("--no-staged" in opts or "--worktree" in opts or "W" in flags)
    modifies_paths = sub in {"add", "checkout"} or (sub == "restore" and not staged_only)
    if modifies_paths and any(DYNAMIC_PATH.search(p) for p in paths):
        # shlex removes quotes, so check again with literal dollars masked.
        masked_args = git_args(tokens(LITERAL_PARTS.sub(mask_literal_dollars, segment))) or []
        _, masked_paths = split_args(sub, masked_args[1:])
        if any(DYNAMIC_PATH.search(p) for p in masked_paths):
            return f"git {sub} 含动态路径，无法确认操作范围"
    if sub == "add":
        if any(whole_repo_path(p) for p in paths):
            return "git add 整库路径（. / :/ / *）"
        if not paths and ({"--all", "--update"} & set(opts) or set("Au") & set(flags)):
            return "git add -A/-u 未限定路径"
    if sub == "commit" and ("--all" in opts or "a" in flags):
        return "git commit -a（会暂存全部已跟踪改动）"
    delete = "--delete" in opts or "d" in flags
    if sub == "push":
        if delete or any(p.startswith(":") and p != ":" for p in paths):
            return "git push 删除远端引用"
        if force or any(o.startswith("--force-with-lease") for o in opts) or any(p.startswith("+") for p in paths):
            return "git push 强推（含 --force / --force-with-lease；强推须由用户亲自执行）"
    if sub == "branch" and ("D" in flags or (delete and force)):
        return "git branch 强制删除分支"
    if sub == "stash" and paths[:1] == ["clear"]:
        return "git stash clear 清空所有暂存记录"
    if sub in {"checkout", "switch"} and (force or "--discard-changes" in opts):
        return f"git {sub} 强制丢弃工作区改动"
    if sub == "reset" and "--hard" in opts:
        return "git reset --hard"
    if sub == "clean" and force:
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
        if deletion := DELETE_COMMAND.match(segment):
            targets = segment.replace("\\", "/")
            if deletion[0].lower().endswith("remove-item") or re.search(
                r"\s-(?:LiteralPath|Path|Recurse|Force)\b", targets, re.I
            ):
                # PowerShell path lists use commas outside quoted file names.
                targets = re.sub(rf"{SHELL_LITERALS}|,", lambda m: " " if m[0] == "," else m[0], targets)
            if any(posixpath.basename(posixpath.normpath(p)).lower() == ".git" for p in tokens(targets)):
                return "删除 .git 目录"
        tok = tokens(segment)
        args = git_args(tok)
        if args is not None and (reason := violation(args, segment)):
            return reason
        if tok and re.sub(r"^(?:.*[\\/])?([^\\/]+?)(?:\.exe)?$", r"\1", tok[0].lower()) in SHELL_RUNNERS:
            for inner in (t for t in tok[1:] if " " in t and any(kw in t.lower() for kw in INNER_KEYWORDS)):
                if reason := check(inner):
                    return reason
    return None


def check_payload(payload: dict) -> str | None:
    call = payload.get("toolCall")
    args = call.get("args") if isinstance(call, dict) else None
    args = args or payload.get("tool_input")
    if isinstance(args, str):
        args = {"input": args}
    if isinstance(args, dict):
        cmd = args.get("CommandLine") or args.get("command") or args.get("cmd")
        code_mode = not cmd and payload.get("tool_name") == "code_mode_exec"
        cmd = cmd or args.get("input") or args.get("code")
        if isinstance(cmd, list) and cmd and all(isinstance(arg, str) for arg in cmd) and cmd[0].strip():
            return check(shlex.join(cmd))
        if isinstance(cmd, str) and cmd.strip():
            if code_mode:
                for command in code_commands(cmd):
                    if reason := check(command):
                        return reason
                return None
            return check(cmd)
    return "无法读取钩子载荷中的待执行命令"


def main() -> int:
    agy = "--agy" in sys.argv
    try:
        payload = json.loads(sys.stdin.buffer.read())
        reason = check_payload(payload if isinstance(payload, dict) else {})
    except Exception:
        # User hooks may fail open on nonzero exit. Never echo the command or payload.
        reason = "无法安全解析待执行命令"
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
