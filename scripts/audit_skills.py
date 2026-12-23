"""Audit structure, policies, and links for managed 0-* and me-* skills.

Can audit either the repository (--repo-root) or an installed skills root (--skills-root).
"""
import argparse
import re
import runpy
import sys
from pathlib import Path
from urllib.parse import unquote

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SKILLS_DIR = REPO_ROOT / "skills"
CATALOG = runpy.run_path(str(Path(__file__).with_name("skill_catalog.py")))
EXPECTED_SKILLS = CATALOG["SKILLS"]
_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
_INLINE_CODE = re.compile(r"(`+)[^`]*?\1")
_MD_LINK = re.compile(r"(?<!\\)!?\[[^\]]*\]\(\s*<?([^>\s)]+)>?(?:\s+[^)]*)?\)")
_SKIP_TARGETS = {"PRIVATE.md", "ssh.md"}


def _check_local_links(repo_root: Path, md_files: list[str]) -> list[str]:
    root = repo_root.resolve()
    errors: list[str] = []
    for rel in md_files:
        src = (root / rel).resolve()
        if not src.is_file():
            continue
        fence = None
        for lineno, line in enumerate(src.read_text(encoding="utf-8").splitlines(), 1):
            m = _FENCE.match(line)
            if m:
                fence = None if fence and line.lstrip().startswith(fence[0] * len(fence)) else (fence or m.group(1))
                continue
            if fence:
                continue
            cleaned = _INLINE_CODE.sub("", line)
            for match in _MD_LINK.finditer(cleaned):
                raw = match.group(1)
                if raw.startswith(("#", "http://", "https://", "mailto:", "file://")):
                    continue
                target_str = unquote(raw.split("#", 1)[0].split("?", 1)[0])
                if not target_str or Path(target_str).name in _SKIP_TARGETS:
                    continue
                target = (src.parent / target_str).resolve()
                try:
                    target.relative_to(root)
                except ValueError:
                    errors.append(f"{rel}:{lineno}: link points outside the project root ({raw})")
                    continue
                if not target.exists():
                    errors.append(f"broken links: {rel}:{lineno} ({raw})")
    return errors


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

    if md_files:
        errors.extend(_check_local_links(repo_root, md_files))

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
