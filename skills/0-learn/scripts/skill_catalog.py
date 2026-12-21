"""Repository-managed skill names shared by audit and deploy."""

import re
from textwrap import dedent

NAME = re.compile(r"(?:0|me)-[a-z0-9]+(?:-[a-z0-9]+)*")


SKILLS = (
    "0-plan", "0-build", "0-review", "0-optimize", "0-handoff", "0-learn",
    "me-docs", "me-ui", "me-tools",
)
if not SKILLS or len(set(SKILLS)) != len(SKILLS) or not all(NAME.fullmatch(name) for name in SKILLS):
    raise ValueError("invalid skill catalog")
IMPLICIT_SKILLS = tuple(name for name in SKILLS if name.startswith("me-"))


def has_invocation_policy(ytext: str, expected: str) -> bool:
    # Only direct policy keys count, never examples inside an indented scalar.
    blocks = re.findall(r"^policy:[ \t]*\n((?:[ \t]+.*\n?)*)", ytext, re.M)
    fields = dedent(blocks[0]) if len(blocks) == 1 else ""
    flags = re.findall(r"^allow_implicit_invocation:[ \t]+(\S+)[ \t]*(?:#.*)?$", fields, re.M)
    return flags == [expected]
