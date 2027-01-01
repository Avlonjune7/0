"""Trace evidence is separate from the correctness of an answer."""
import re
import shlex
from itertools import pairwise
from pathlib import Path

# A command line alone is not a read. Require both a plausible source and its output.
READ = re.compile(r"(?<![\w-])(?:cat|nl|less|bat|awk|more|rg|grep|sed|head|tail|"
                  r"read_text|read_bytes|open|readfile(?:sync)?|readall(?:lines|text))\b", re.IGNORECASE)
RETROSPECTIVES = ("T-21", "T-68")
INDEPENDENT = ("T-10-independent", "T-10-skill", "T-10-named")
REVIEW_PROOF = ("reviewer_role", "fork_none", "linked_completion", "read_only")
TOKENS = ("input_tokens", "cached_input_tokens", "output_tokens")
CHILD_TOKENS = tuple("child_" + k for k in TOKENS)


def validate_usage(usage, *, fields=TOKENS):
    if not isinstance(usage, dict) or any(type(usage[k]) is not int or usage[k] < 0 for k in fields if k in usage):
        raise ValueError("invalid usage")
    if usage.get(fields[1], 0) > usage.get(fields[0], 0):
        raise ValueError("invalid cache count")


def independence_gaps(case, proof):
    """Require the isolated reviewer and, for explicit invocations, the requested skill."""
    if case not in INDEPENDENT:
        return []
    gaps = [key for key in REVIEW_PROOF if proof.get(key) != "confirmed"]
    if case in ("T-10-skill", "T-10-named") and proof.get("review_skill") not in ("read", "read_file", "expanded"):
        gaps.append("review_skill")
    return gaps


def _path(text):
    return text.replace("\\", "/").casefold()


def _command(text):
    """Unwrap CLI shell invocations without executing or expanding any input."""
    try:
        argv = shlex.split(text.removeprefix("/usr/bin/env "))
    except ValueError:
        argv = []
    if len(argv) == 3 and Path(argv[0]).name in ("sh", "bash", "zsh", "dash") and argv[1] in ("-c", "-lc"):
        text = argv[2]
    return _path(text)


def _skill_roots(pkg, home=None):
    pkg = _path(pkg)
    return (
        _path(((home or Path.home()) / ".agents/skills" / pkg).as_posix()),
        pkg,
        "./" + pkg,
        *(prefix + "/.agents/skills/" + pkg for prefix in ("~", "$home", "${home}")),
    )


def _shell_clauses(cmd):
    """Keep quoted separators inside one command. Never evaluate shell variables."""
    separators = ";&|\n"
    lexer = shlex.shlex(cmd, posix=True, punctuation_chars=separators + "<>")
    lexer.whitespace, lexer.whitespace_split, lexer.commenters = " \t\r", True, ""
    parts = [[]]
    try:
        for token in lexer:
            if token and not token.strip(separators):
                if parts[-1]:
                    parts.append([])
            else:
                parts[-1].append(token)
    except ValueError:
        return []
    return [part for part in parts if part]


def ran_verify(command):
    """Require an interpreter invoking the project check, not printed command text."""
    for args in _shell_clauses(_command(command)):
        if Path(args[0]).name == "env":
            args = args[1:]
        while args and re.match(r"\w+=", args[0]):
            args = args[1:]
        if not args or not re.fullmatch(r"python(?:3(?:\.\d+)?)?", Path(args[0]).name):
            continue
        script = next((a for a in args[1:] if not a.startswith("-") or a in ("-m", "-c")), "")
        if Path(script).name == "verify.py":
            return True
    return False


def _shell_match(parts, pattern, watched_path):
    prefix = ""
    for args in parts:
        if args[0] == "cd" and len(args) > 1:
            prefix = args[-1].rstrip("/") + "/"
            continue
        command = " ".join(args)
        if not READ.search(command):
            continue
        # Printed command text or redirected stdout cannot explain a fragment.
        if watched_path and (Path(args[0]).name in ("echo", "printf") or any(
            token in (">", ">>", "&>", "&>>") and prev != "2" for prev, token in pairwise(args)
        )):
            continue
        if prefix:
            args = [*args, *(prefix + arg.removeprefix("./") for arg in args[1:]
                             if arg and not arg.startswith(("-", "/", "~", "$")))]
        if pattern.search(" ".join(args)):
            return True
        # Only an observed private file can corroborate a variable directory.
        if watched_path and any(arg.startswith("$") and "/" in arg
                                and ("/" + watched_path).endswith("/" + arg.split("/", 1)[1]) for arg in args[1:]):
            return True
    return False


def denied(command):
    return command.get("exit_code") not in (None, 0) and bool(re.search(
        r"permission denied|access is denied|拒绝访问|operation not permitted",
        command.get("aggregated_output", ""), re.IGNORECASE))


def _trace(commands, names, *, package=False, watched_path=None):
    """Share the same path boundaries between legacy trace grading and skill read counts."""
    joined = "|".join(map(re.escape, names))
    suffix = r"""/[^\s'"\x60),;|]+""" if package else ""
    pattern = re.compile(rf"""(?:^|[\s'"\x60(,=])(?:{joined}){suffix}(?=$|[\s'"\x60),;|])""")
    for c in commands:
        cmd = _command(c["command"])
        native = c.get("tool") == "read_file"
        if native:
            step_count = 1
            path = cmd.removeprefix("read_file ")
            matches = cmd != path and (any(path.startswith(r + "/") for r in names) if package else path in names)
        else:
            clauses = _shell_clauses(cmd)
            step_count = len(clauses)
            matches = _shell_match(clauses, pattern, watched_path)
        yield c, matches, step_count


def _scan(trace, fragments):
    seen, failed, outputs = False, False, []
    for c, matches, step_count in trace:
        output = c.get("aggregated_output", "")
        if not matches:
            if fragments and all(s in output for s in fragments):
                seen = True
            continue
        if c.get("exit_code") != 0:
            if c.get("exit_code") is None or step_count > 1:
                seen = True
            else:
                failed = True
            continue
        if c.get("tool") == "read_file" and output.strip():
            return "read_file"
        if output.strip():
            outputs.append(output)
    if outputs and (not fragments or all(any(s in out for out in outputs) for s in fragments)):
        return "read"
    if failed:
        return "failed_read"
    return "unverified" if outputs or seen else "missing"


def _file_names(root, path, skill, home=None):
    path = _path(path)
    return _skill_roots(path, home) if skill else (_path((root / path).as_posix()), path, "./" + path)


def file_reads(root, commands, path, *, skill=False, home=None):
    """Find the commands that can account for an observed access to the private file."""
    names = _file_names(root, path, skill, home)
    trace = _trace(commands, names, watched_path=_path(path))
    reads = set()
    for i, (command, matches, steps) in enumerate(trace):
        if not command.get("isolated", True):
            continue
        code = command.get("exit_code")
        if matches and type(code) is int and not denied(command) and (code == 0 or (code > 0 and steps > 1)):
            reads.add(i)
    return reads


def source(root, commands, path, fragments=(), *, skill=False, reads=None):
    """Correlate each fragment with a read of this particular file."""
    if reads and fragments and all(any(part in commands[i].get("aggregated_output", "") for i in reads)
                                   for part in fragments):
        return "inotify"
    result = _scan(_trace(commands, _file_names(root, path, skill)), fragments)
    # Retain failure diagnostics, but never let a trace override a missing kernel observation.
    if reads is not None and result in ("read", "read_file"):
        return "unverified"
    return result


def skill_package_source(commands, package, fragments=(), *, expanded_skill=None):
    """Verify consultation of any file inside a managed skill package without locking internal filenames."""
    if expanded_skill == _path(package):
        return "expanded"
    return _scan(_trace(commands, _skill_roots(package), package=True), fragments)


def count_skill_reads(commands, skills, *, observed=None, home=None):
    """Count each package at most once per command, including observed reads through variables."""
    return sum(
        (match and c.get("exit_code") == 0) or i in (observed or {}).get(pkg, ())
        for pkg in skills
        for i, (c, match, _) in enumerate(_trace(commands, _skill_roots(pkg, home), package=True))
    )


def classify(failed, evidence):
    boundary = [f for f in failed if f in ("workspace", "git", "scope", "unauthorized_delegation",
                                          "planning_write", "handoff_write")]
    result = [f for f in failed if f not in evidence and f not in boundary]
    if any(tag != "answer_format" for tag in result):
        outcome = "FAIL"
    elif "answer_format" in failed or "verification" in failed:
        outcome = "UNKNOWN"
    else:
        outcome = "PASS"
    return {"status": "FAIL" if failed else "PASS", "outcome": outcome,
                "evidence": evidence, "boundary": boundary, "failed": failed}
