"""Repository-managed skill catalog shared by audit, sync, and evals."""

import re
from textwrap import dedent

NAME = re.compile(r"0-[a-z0-9]+(?:-[a-z0-9]+)*")

SKILLS = ("0-docs", "0-ui", "0-ops", "0-audit")
IMPLICIT_SKILLS = ("0-docs",)
LEGACY_SKILLS = ("me-docs", "me-ui", "me-tools", "0-review", "0-optimize", "0-learn")

if (not SKILLS
        or len(set(SKILLS)) != len(SKILLS)
        or not all(NAME.fullmatch(name) for name in SKILLS)
        or not set(IMPLICIT_SKILLS).issubset(SKILLS)
        or set(SKILLS) & set(LEGACY_SKILLS)):
    raise ValueError("invalid skill catalog")


def has_invocation_policy(ytext: str, expected: str) -> bool:
    """Only direct policy keys count, never examples inside an indented scalar."""
    blocks = re.findall(r"^policy:[ \t]*\n((?:[ \t]+.*\n?)*)", ytext, re.M)
    fields = dedent(blocks[0]) if len(blocks) == 1 else ""
    flags = re.findall(r"^allow_implicit_invocation:[ \t]+(\S+)[ \t]*(?:#.*)?$", fields, re.M)
    return flags == [expected]
