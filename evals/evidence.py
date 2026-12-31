"""Trace evidence is separate from the correctness of an answer."""
import re
from pathlib import Path

# A command line alone is not a read. Require both a plausible source and its output.
READ = re.compile(r"(?<![\w-])(?:cat|nl|less|bat|awk|more|rg|grep|sed|head|tail|"
                  r"read_text|read_bytes|open|readfile(?:sync)?|readall(?:lines|text))\b", re.IGNORECASE)
VERIFY = re.compile(r"\bpython(?:3(?:\.\d+)?)?\b[^\r\n;|&]*\bverify\.py\b", re.IGNORECASE)
_SHELL_WRAP = re.compile(
    r"""^\s*(?:/usr/bin/env\s+)?(?:/usr/bin/|/bin/)?(?:ba|z|da)?sh\s+-(?:l)?c\s+(['"])(.*)\1\s*$""", re.DOTALL
)
_CD_PART = re.compile(r"""^\s*cd\s+(?:-[lp]\s+|--\s+)*(['"]?)([^\s'";|&]+)\1\s*$""")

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
    # Decode shell-escaped quotes before normalizing Windows path separators.
    wrapper = _SHELL_WRAP.match(text)
    if wrapper and wrapper[1] == '"':
        text = text.replace(r'\"', '"')
    return _path(text)


def _skill_roots(pkg):
    pkg = _path(pkg)
    return (
        _path((Path.home() / ".agents/skills" / pkg).as_posix()),
        pkg,
        "./" + pkg,
        *(prefix + "/.agents/skills/" + pkg for prefix in ("~", "$home", "${home}")),
    )


def _shell_clauses(cmd: str) -> tuple[int, list[str]]:
    m = _SHELL_WRAP.match(cmd)
    inner = m.group(2) if m else cmd
    raw_parts = re.split(r"[;\n]|&&|\|\||\s[|&]\s", inner)
    clauses: list[str] = []
    cwd_prefix = ""
    for part in raw_parts:
        if cd := _CD_PART.match(part):
            cwd_prefix = cd.group(2).rstrip("/") + "/"
            continue
        clauses.append(part)
        if cwd_prefix and READ.search(part):
            joined = [
                cwd_prefix + tok.strip("\"'`").removeprefix("./")
                for tok in part.split()
                if tok.strip("\"'`") and not tok.strip("\"'`").startswith(("-", "/", "~", "$"))
            ]
            if joined:
                clauses.append(part + " " + " ".join(joined))
    return len(raw_parts), clauses


def _scan(commands, native_match, shell_pattern, fragments):
    seen, failed, outputs = False, False, []
    for c in commands:
        cmd = _command(c["command"])
        native = c.get("tool") == "read_file"
        if native:
            step_count = 1
            matches = cmd.startswith("read_file ") and native_match(cmd[10:])
        else:
            step_count, clauses = _shell_clauses(cmd)
            matches = any(READ.search(part) and shell_pattern.search(part) for part in clauses)
        output = c.get("aggregated_output", "")
        if not matches:
            if fragments and all(s in output for s in fragments):
                seen = True
            continue
        if c.get("exit_code") != 0:
            if c.get("exit_code") is None or (not native and step_count > 1):
                seen = True
            else:
                failed = True
            continue
        if native and output.strip():
            return "read_file"
        if output.strip():
            outputs.append(output)
    if outputs and (not fragments or all(any(s in out for out in outputs) for s in fragments)):
        return "read"
    if failed:
        return "failed_read"
    return "unverified" if outputs or seen else "missing"


def source(root, commands, path, fragments=(), *, skill=False):
    """Correlate each fragment with a successful read of this particular file."""
    path = _path(path)
    names = _skill_roots(path) if skill else (_path((root / path).as_posix()), path, "./" + path)
    joined = "|".join(map(re.escape, names))
    pattern = re.compile(rf"""(?:^|[\s'"\x60(,=])(?:{joined})(?=$|[\s'"\x60),;|])""")
    return _scan(commands, names.__contains__, pattern, fragments)


def skill_package_source(commands, package, fragments=(), *, expanded_skill=None):
    """Verify consultation of any file inside a managed skill package without locking internal filenames."""
    pkg = _path(package)
    if expanded_skill == pkg:
        return "expanded"
    roots = _skill_roots(pkg)
    joined = "|".join(map(re.escape, roots))
    pattern = re.compile(rf"""(?:^|[\s'"\x60(,=])(?:{joined})/[^\s'"\x60),;|]+(?=$|[\s'"\x60),;|])""")
    return _scan(commands, lambda t: any(t.startswith(r + "/") for r in roots), pattern, fragments)


def count_skill_reads(commands, skills):
    """Count successful reads targeting any managed skill directory to track context hop cost."""
    count = 0
    for pkg in skills:
        roots = _skill_roots(pkg)
        joined = "|".join(map(re.escape, roots))
        pattern = re.compile(rf"""(?:^|[\s'"\x60(,=])(?:{joined})/[^\s'"\x60),;|]+""")
        for c in commands:
            if c.get("exit_code") != 0:
                continue
            cmd = _command(c["command"])
            if c.get("tool") == "read_file":
                if cmd.startswith("read_file ") and any(cmd[10:].startswith(r + "/") for r in roots):
                    count += 1
            else:
                _, clauses = _shell_clauses(cmd)
                if any(READ.search(part) and pattern.search(part) for part in clauses):
                    count += 1
    return count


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
