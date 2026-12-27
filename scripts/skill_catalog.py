"""Repository-managed skill names shared by audit and deploy."""

import re
import runpy
from pathlib import Path
from textwrap import dedent

NAME = re.compile(r"(?:0|me)-[a-z0-9]+(?:-[a-z0-9]+)*")

_catalog = runpy.run_path(str(Path(__file__).resolve().parents[1] / "skills/me-tools/scripts/delivery/catalog.py"))
SKILLS = _catalog["MANAGED"]
if not SKILLS or len(set(SKILLS)) != len(SKILLS) or not all(NAME.fullmatch(name) for name in SKILLS):
    raise ValueError("invalid skill catalog")
IMPLICIT_SKILLS = _catalog["IMPLICIT"]


def has_invocation_policy(ytext: str, expected: str) -> bool:
    # Only direct policy keys count, never examples inside an indented scalar.
    blocks = re.findall(r"^policy:[ \t]*\n((?:[ \t]+.*\n?)*)", ytext, re.M)
    fields = dedent(blocks[0]) if len(blocks) == 1 else ""
    flags = re.findall(r"^allow_implicit_invocation:[ \t]+(\S+)[ \t]*(?:#.*)?$", fields, re.M)
    return flags == [expected]
