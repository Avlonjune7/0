"""Repository-managed skill names shared by audit, deploy, and back-sync."""

import json
import re
from pathlib import Path
from textwrap import dedent

NAME = re.compile(r"(?:0|me)-[a-z0-9]+(?:-[a-z0-9]+)*")


def validate_catalog(data: object) -> tuple[tuple[str, ...], tuple[str, ...]]:
    if not isinstance(data, dict) or set(data) != {"skills", "retired"}:
        raise ValueError("skill catalog requires skills and retired arrays")
    managed, retired = data["skills"], data["retired"]
    if not isinstance(managed, list) or not managed or not isinstance(retired, list):
        raise ValueError("skill catalog requires a nonempty skills array and a retired array")
    names = managed + retired
    if any(not isinstance(name, str) or not NAME.fullmatch(name) for name in names):
        raise ValueError("skill catalog contains an invalid skill name")
    if len(set(names)) != len(names):
        raise ValueError("skill catalog repeats a name or lists it as both managed and retired")
    return tuple(managed), tuple(retired)


SKILLS, RETIRED_SKILLS = validate_catalog(
    json.loads(Path(__file__).with_name("skill_catalog.json").read_text(encoding="utf-8"))
)
IMPLICIT_SKILLS = tuple(name for name in SKILLS if name.startswith("me-"))


def has_invocation_policy(ytext: str, expected: str) -> bool:
    # Only direct policy keys count, never examples inside an indented scalar.
    blocks = re.findall(r"^policy:[ \t]*\n((?:[ \t]+.*\n?)*)", ytext, re.M)
    fields = dedent(blocks[0]) if len(blocks) == 1 else ""
    flags = re.findall(r"^allow_implicit_invocation:[ \t]+(\S+)[ \t]*(?:#.*)?$", fields, re.M)
    return flags == [expected]
