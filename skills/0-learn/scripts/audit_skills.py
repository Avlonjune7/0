"""Static structure, policy, link, and character-count audit for 0-* and me-* skills.

Can audit either the repository skills directory or an installed skills root (--skills-root).
Verifies:
1. Frontmatter (name, description) and platform invocation policy (0-* manual, me-* implicit).
2. Flat single-level references/ directories and required me-docs root README template.
3. Retired skill directory cleanup (only Python bytecode caches may remain).
4. Markdown relative links across all skills (and repo README.md / evals/triggers.md when present).
5. Reports character counts for AGENTS.md, SKILL.md, and references/*.md without enforcing artificial caps.
"""
import argparse
import json
import os
import re
import runpy
import stat
import subprocess
import sys
from pathlib import Path

DEFAULT_SKILLS_DIR = Path(__file__).resolve().parents[2]
CATALOG = runpy.run_path(str(Path(__file__).with_name("skill_catalog.py")))
EXPECTED_SKILLS = CATALOG["SKILLS"]
RETIRED_SKILLS = CATALOG["RETIRED_SKILLS"]


def parse_frontmatter(text: str) -> dict[str, str]:
    m = re.match(r"\A---[ \t]*\n(.*?)\n---[ \t]*\n", text, re.S)
    if not m:
        return {}
    out = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def bytecode_only(root: Path) -> bool:
    """Git can leave ignored Python caches after removing a skill. Never follow links."""
    pending = [root]
    found_cache = False
    try:
        while pending:
            path = pending.pop()
            info = path.lstat()
            if getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                return False
            if stat.S_ISDIR(info.st_mode):
                found_cache |= path.name == "__pycache__"
                pending.extend(path.iterdir())
            elif path != root and stat.S_ISREG(info.st_mode) and path.suffix == ".pyc":
                found_cache = True
            else:
                return False
    except OSError:
        return False
    return found_cache


def audit(
    skills_dir: Path,
    *,
    repository: bool = False,
    warnings: list[str] | None = None,
    stats: dict[str, int] | None = None,
) -> list[str]:
    del warnings  # Retained for caller compatibility; char counts are reported via stats.
    errors: list[str] = []
    repo_root = skills_dir.parent if repository else skills_dir
    if repository:
        for entry in skills_dir.glob("*/SKILL.md"):
            if entry.parent.name not in EXPECTED_SKILLS:
                errors.append(f"skill missing from catalog: {entry.parent.name}")
        for required in ("AGENTS.md", "global/AGENTS.md", "evals/triggers.md"):
            if not (repo_root / required).is_file():
                errors.append(f"missing repository file: {repo_root / required}")
    for retired in RETIRED_SKILLS:
        if os.path.lexists(skills_dir / retired) and not bytecode_only(skills_dir / retired):
            errors.append(f"{retired}: retired skill directory must be removed")
    for name in EXPECTED_SKILLS:
        sdir = skills_dir / name
        skill_md = sdir / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"{name}: missing SKILL.md")
            continue
        text = skill_md.read_text(encoding="utf-8")
        if stats is not None:
            stats[f"{name}/SKILL.md"] = len(text)
        fm = parse_frontmatter(text)
        if fm.get("name") != name:
            errors.append(f"{name}: frontmatter name mismatch ({fm.get('name')!r})")
        desc = fm.get("description", "")
        if not desc:
            errors.append(f"{name}: missing description")

        is_workflow = name not in CATALOG["IMPLICIT_SKILLS"]
        if "disable-model-invocation" in fm and fm["disable-model-invocation"] != str(is_workflow).lower():
            errors.append(f"{name}: disable-model-invocation conflicts with invocation policy")

        yaml_path = sdir / "agents" / "openai.yaml"
        if not yaml_path.is_file():
            errors.append(f"{name}: missing agents/openai.yaml")
        else:
            ytext = yaml_path.read_text(encoding="utf-8")
            expected_implicit = "false" if is_workflow else "true"
            if not CATALOG["has_invocation_policy"](ytext, expected_implicit):
                errors.append(f"{name}: openai.yaml must set allow_implicit_invocation: {expected_implicit}")

        ref_dir = sdir / "references"
        if ref_dir.is_dir():
            for p in sorted(ref_dir.rglob("*")):
                if p.is_dir():
                    errors.append(f"{name}: nested directory inside references/ is not allowed ({p.relative_to(sdir)})")
                elif p.suffix == ".md":
                    rtext = p.read_text(encoding="utf-8")
                    if stats is not None:
                        stats[f"{name}/{p.relative_to(sdir).as_posix()}"] = len(rtext)

        if name == "me-docs":
            template = sdir / "assets/root-readme.md"
            if not template.is_file() or not template.read_text(encoding="utf-8").strip():
                errors.append(f"missing or empty template: {template}")
            if "](assets/root-readme.md)" not in text:
                errors.append("me-docs: SKILL.md must link to assets/root-readme.md")

    md_files = []
    if repository:
        for rel in ("AGENTS.md", "global/AGENTS.md"):
            path = repo_root / rel
            if path.is_file():
                atext = path.read_text(encoding="utf-8")
                if stats is not None:
                    stats[rel] = len(atext)
        for extra in ("README.md", "evals/triggers.md"):
            if (repo_root / extra).is_file():
                md_files.append(extra)
    for name in EXPECTED_SKILLS:
        sdir = skills_dir / name
        if sdir.is_dir():
            md_files += [p.relative_to(repo_root).as_posix() for p in sdir.rglob("*.md")]

    checker = skills_dir / "me-docs" / "scripts" / "check_links.py"
    if md_files:
        if not checker.is_file():
            errors.append(f"missing link checker: {checker}")
        else:
            res = subprocess.run([sys.executable, "-B", str(checker), "--root", str(repo_root), *md_files], capture_output=True, text=True, encoding="utf-8")
            if res.returncode != 0:
                try:
                    data = json.loads(res.stdout or "{}")
                except ValueError:
                    data = {}
                detail = data.get("broken") or data.get("input_errors") or res.stderr.strip() or res.stdout.strip()
                errors.append(f"broken links: {detail}")

    return errors


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    roots = ap.add_mutually_exclusive_group()
    roots.add_argument("--skills-root", type=Path, help="audit installed skills only")
    roots.add_argument("--repo-root", type=Path, help="audit a repository and its required entry files")
    ap.add_argument("--stats", action="store_true", help="print character count for each audited markdown file")
    args = ap.parse_args()
    if args.repo_root is not None:
        skills_dir, repository = args.repo_root.resolve() / "skills", True
    elif args.skills_root is not None:
        skills_dir, repository = args.skills_root.resolve(), False
    else:
        skills_dir = DEFAULT_SKILLS_DIR
        repository = (skills_dir.parent / "scripts" / "deploy.py").is_file() or (skills_dir.parent / ".git").exists()
    stats: dict[str, int] = {}
    errors = audit(skills_dir, repository=repository, stats=stats)
    if args.stats:
        for label, count in sorted(stats.items()):
            print(f"STAT: {label}: {count} chars")
    if errors:
        for e in errors:
            print(f"FAIL: {e}")
        return 1
    total_chars = sum(stats.values())
    print(f"OK: audited {len(EXPECTED_SKILLS)} skills in {skills_dir} ({len(stats)} files, {total_chars} chars; policies, structure, and links all clean)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
