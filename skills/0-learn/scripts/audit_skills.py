"""Audit structure, policies, and links for 0-* and me-* skills.

Can audit either the repository skills directory or an installed skills root (--skills-root).
"""
import argparse
import json
import re
import runpy
import subprocess
import sys
from pathlib import Path

DEFAULT_SKILLS_DIR = Path(__file__).resolve().parents[2]
CATALOG = runpy.run_path(str(Path(__file__).with_name("skill_catalog.py")))
EXPECTED_SKILLS = CATALOG["SKILLS"]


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


def audit(
    skills_dir: Path,
    *,
    repository: bool = False,
    stats: dict[str, int] | None = None,
) -> list[str]:
    errors: list[str] = []
    if not repository:
        # Check a fully shared installation against its single physical root.
        shared = (skills_dir / EXPECTED_SKILLS[0]).resolve().parent
        if shared != skills_dir and all(
            (skills_dir / name).resolve() == shared / name for name in EXPECTED_SKILLS
        ):
            skills_dir = shared
    repo_root = skills_dir.parent if repository else skills_dir
    if repository:
        for entry in skills_dir.glob("*/SKILL.md"):
            if entry.parent.name not in EXPECTED_SKILLS:
                errors.append(f"skill missing from catalog: {entry.parent.name}")
        for required in ("AGENTS.md", "global/AGENTS.md", "evals/triggers.md"):
            if not (repo_root / required).is_file():
                errors.append(f"missing repository file: {repo_root / required}")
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
        if fm.get("disable-model-invocation", "false") != str(is_workflow).lower():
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
                elif stats is not None and p.suffix == ".md":
                    stats[f"{name}/{p.relative_to(sdir).as_posix()}"] = len(p.read_text(encoding="utf-8"))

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
                md_files.append(rel)
                if stats is not None:
                    stats[rel] = len(path.read_text(encoding="utf-8"))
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
                details = {key: data[key] for key in ("broken", "unverified", "input_errors") if data.get(key)}
                errors.append(f"broken links or incomplete checks: {details or res.stderr.strip() or res.stdout.strip()}")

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
    stats = {} if args.stats else None
    errors = audit(skills_dir, repository=repository, stats=stats)
    if stats is not None:
        for label, count in sorted(stats.items()):
            print(f"STAT: {label}: {count} chars")
        print(f"STAT: total: {len(stats)} files, {sum(stats.values())} chars")
    if errors:
        for e in errors:
            print(f"FAIL: {e}")
        return 1
    print(f"OK: audited {len(EXPECTED_SKILLS)} skills in {skills_dir} (policies, structure, and links all clean)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
