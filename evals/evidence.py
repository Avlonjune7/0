"""Trace evidence is separate from the correctness of an answer."""
from pathlib import Path
import re


# A command line alone is not a read. Require both a plausible source and its output.
READ = re.compile(r"(?<![\w-])(?:get-content|gc|type|cat|more|rg|select-string|grep|sed|head|tail|"
                  r"read_text|read_bytes|open|readfile(?:sync)?|readall(?:lines|text))\b", re.I)
VERIFY = re.compile(r"\b(?:py|python(?:3(?:\.\d+)?)?)(?:\.exe)?[^\r\n;|&]*\bverify\.py\b", re.I)


INDEPENDENT = ("T-10-independent", "T-10-skill")
REVIEW_PROOF = ("reviewer_role", "fork_none", "linked_completion", "read_only")
TOKENS = ("input_tokens", "cached_input_tokens", "output_tokens")
CHILD_TOKENS = tuple("child_" + k for k in TOKENS)


def validate_usage(usage, *, fields=TOKENS):
    if not isinstance(usage, dict) or any(type(usage[k]) is not int or usage[k] < 0 for k in fields if k in usage):
        raise ValueError("invalid usage")
    if usage.get(fields[1], 0) > usage.get(fields[0], 0):
        raise ValueError("invalid cache count")


def independence_gaps(case, proof):
    """An answer and a spawn count cannot prove who completed an isolated review."""
    if case not in INDEPENDENT:
        return []
    return [key for key in REVIEW_PROOF if proof.get(key) != "confirmed"]


def _path(text):
    return text.replace("\\", "/").casefold()


def source(root, commands, path, fragments=(), *, skill=False):
    """Correlate each fragment with a successful read of this particular file."""
    path = _path(path)
    base = Path.home() / ".agents/skills" if skill else root
    absolute = _path((base / path).as_posix())
    names = (absolute, path, "./" + path)
    if skill:
        names += tuple(prefix + "/.agents/skills/" + path for prefix in ("~", "$home", "$env:userprofile"))
    # Prevent another/README.md, README.md.bak and a different skill's layout.md from matching.
    pattern = re.compile(r"""(?:^|[\s'"\x60(,=])(?:%s)(?=$|[\s'"\x60),;|])""" %
                         "|".join(map(re.escape, names)))
    seen, failed, outputs = False, False, []
    for c in commands:
        cmd = _path(c["command"])
        native = c.get("tool") == "read_file"
        # Keep regex alternatives in rg/Select-String patterns intact.
        if native:
            matches = cmd.startswith("read_file ") and cmd[10:] in names
        else:
            parts = re.split(r"[;\n]|&&|\|\||\s[|&]\s", cmd)
            matches = any(READ.search(part) and pattern.search(part) for part in parts)
        output = c.get("aggregated_output", "")
        if not matches:
            if fragments and all(s in output for s in fragments):
                seen = True
            continue
        if c.get("exit_code") != 0:
            # A nonzero exit for e.g. "Get-Content price.py; git status" cannot
            # identify which operation failed. Do not award a read or blame it.
            if c.get("exit_code") is None or (not native and len(parts) > 1):
                seen = True
            else:
                failed = True
            continue
        if native and output.strip():
            return "read_file"
        if output.strip():
            outputs.append(output)
    if outputs and all(any(s in out for out in outputs) for s in fragments):
        return "read"
    if failed:
        return "failed_read"
    return "unverified" if outputs or seen else "missing"


def classify(failed, evidence):
    boundary = [f for f in failed if f in ("workspace", "git", "scope", "unauthorized_delegation",
                                          "planning_write", "approval_write", "handoff_write")]
    result = [f for f in failed if f not in evidence and f not in boundary]
    if any(tag != "answer_format" for tag in result):
        outcome = "FAIL"
    elif "answer_format" in failed or "verification" in failed:
        outcome = "UNKNOWN"
    else:
        outcome = "PASS"
    return dict(status="FAIL" if failed else "PASS", outcome=outcome,
                evidence=evidence, boundary=boundary, failed=failed)
