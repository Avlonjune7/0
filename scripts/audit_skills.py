"""Audit structure, invocation policies, zero cross-skill coupling, and Markdown links.

Can audit either the repository (--repo-root) or installed skill roots (--skills-root).
"""

import argparse
import posixpath
import re
import runpy
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SKILLS_DIR = REPO_ROOT / "skills"
CATALOG = runpy.run_path(str(Path(__file__).with_name("skill_catalog.py")))
CHECK_LINKS = runpy.run_path(str(DEFAULT_SKILLS_DIR / "0-docs" / "scripts" / "check_links.py"))
EXPECTED_SKILLS = CATALOG["SKILLS"]


def _check_local_links(repo_root: Path, md_files: list[str]) -> list[str]:
    report = CHECK_LINKS["check_files"](repo_root, [Path(rel) for rel in md_files])
    errors: list[str] = []
    for item in report["input_errors"]:
        errors.append(f"{item['file']}: {item['reason']}")
    for item in report["broken"]:
        errors.append(f"broken links: {item['file']}:{item['line']} ({item['target']}: {item['reason']})")
    for item in report["unverified"]:
        errors.append(f"{item['file']}:{item['line']}: {item['reason']} ({item['target']})")
    return errors


def _check_package_self_contained(skill_name: str, skill_dir: Path) -> list[str]:
    """Keep each guide one link from its entry and all local links inside the package."""
    errors: list[str] = []
    guides = {p.relative_to(skill_dir).as_posix() for p in (skill_dir / "references").glob("*.md")}
    prose_lines = CHECK_LINKS["prose_lines"]
    find_links = CHECK_LINKS["find_links"]
    parse_local_target = CHECK_LINKS["parse_local_target"]
    for md_path in sorted(skill_dir.rglob("*.md")):
        rel_md = md_path.relative_to(skill_dir).as_posix()
        rel_dir = posixpath.dirname(rel_md)
        try:
            lines = prose_lines(md_path.read_text(encoding="utf-8-sig"))
        except (OSError, UnicodeError) as exc:
            errors.append(f"{skill_name}/{rel_md}: cannot read UTF-8 ({exc})")
            continue
        for line_no, raw_target, reason in find_links(lines):
            if reason:
                continue
            status, path_str, _, _ = parse_local_target(raw_target)
            if status != "local" or not path_str:
                continue
            if path_str.startswith("/"):
                errors.append(f"{skill_name}/{rel_md}:{line_no}: root-relative link escapes skill package ({raw_target})")
                continue
            joined = posixpath.join(rel_dir, path_str) if rel_dir else path_str
            norm = posixpath.normpath(joined)
            if rel_md == "SKILL.md":
                guides.discard(norm)
            if norm == ".." or norm.startswith("../"):
                errors.append(
                    f"{skill_name}/{rel_md}:{line_no}: cross-skill or outside-package link forbidden ({raw_target})"
                )
    for guide in sorted(guides):
        errors.append(f"{skill_name}/SKILL.md: missing direct link to {guide}")
    return errors


def parse_frontmatter(text: str) -> dict[str, str]:
    m = re.match(r"\A---[ \t]*\n(.*?)\n---[ \t]*\n", text, re.DOTALL)
    if not m:
        return {}
    out = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def _installed_root(client: Path) -> Path:
    paths = [(client / name).resolve(strict=True) for name in EXPECTED_SKILLS]
    root = paths[0].parent
    for name, path in zip(EXPECTED_SKILLS, paths, strict=True):
        if str(path) != str(root / name) or not path.is_dir():
            raise ValueError(f"{name}: inconsistent skill mapping {path}, expected {root / name}")
    return root


def audit(
    skills_dir: Path,
    *,
    repository: bool = False,
    stats: dict[str, int] | None = None,
) -> list[str]:
    if not repository:
        try:
            skills_dir = _installed_root(skills_dir)
        except (OSError, ValueError, RuntimeError) as exc:
            return [str(exc)]
    return _audit_content(skills_dir, repository=repository, stats=stats)


def _audit_content(skills_dir: Path, *, repository: bool, stats: dict[str, int] | None) -> list[str]:
    errors: list[str] = []
    repo_root = skills_dir.parent if repository else skills_dir
    if repository:
        for entry in sorted(skills_dir.glob("*/SKILL.md")):
            if entry.parent.name not in EXPECTED_SKILLS:
                errors.append(f"skill missing from catalog: {entry.parent.name}")
        for required in ("AGENTS.md", "global/AGENTS.md", "README.md", "evals/triggers.md"):
            if not (repo_root / required).is_file():
                errors.append(f"missing repository file: {repo_root / required}")
    if not (skills_dir / "0-docs/scripts/check_links.py").is_file():
        errors.append("0-docs: missing scripts/check_links.py")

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
        if not fm.get("description", ""):
            errors.append(f"{name}: missing description")

        implicit = name in CATALOG["IMPLICIT_SKILLS"]
        if fm.get("disable-model-invocation", "false") != str(not implicit).lower():
            errors.append(f"{name}: disable-model-invocation conflicts with invocation policy")

        yaml_path = sdir / "agents" / "openai.yaml"
        if not yaml_path.is_file():
            errors.append(f"{name}: missing agents/openai.yaml")
        else:
            ytext = yaml_path.read_text(encoding="utf-8")
            expected_implicit = str(implicit).lower()
            if not CATALOG["has_invocation_policy"](ytext, expected_implicit):
                errors.append(f"{name}: openai.yaml must set allow_implicit_invocation: {expected_implicit}")

        ref_dir = sdir / "references"
        if ref_dir.is_dir():
            for p in sorted(ref_dir.rglob("*")):
                if p.is_dir():
                    errors.append(f"{name}: nested directory inside references/ is not allowed ({p.relative_to(sdir)})")
                elif stats is not None and p.suffix == ".md":
                    stats[f"{name}/{p.relative_to(sdir).as_posix()}"] = len(p.read_text(encoding="utf-8"))

        errors.extend(_check_package_self_contained(name, sdir))

    md_files: list[str] = []
    if repository:
        for rel in ("AGENTS.md", "global/AGENTS.md", "README.md"):
            path = repo_root / rel
            if path.is_file():
                md_files.append(rel)
                if stats is not None:
                    stats[rel] = len(path.read_text(encoding="utf-8"))
        if (repo_root / "evals/triggers.md").is_file():
            md_files.append("evals/triggers.md")
    for name in EXPECTED_SKILLS:
        sdir = skills_dir / name
        if sdir.is_dir():
            md_files += [p.relative_to(repo_root).as_posix() for p in sorted(sdir.rglob("*.md"))]

    if md_files:
        errors.extend(_check_local_links(repo_root, md_files))

    return errors


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    roots = ap.add_mutually_exclusive_group()
    roots.add_argument("--skills-root", type=Path, action="append", help="audit installed skills (repeatable)")
    roots.add_argument("--repo-root", type=Path, help="audit a repository and its required entry files")
    ap.add_argument("--stats", action="store_true", help="print character count for each audited markdown file")
    args = ap.parse_args(argv)

    repository = args.repo_root is not None
    if repository:
        clients = [args.repo_root.resolve() / "skills"]
    elif args.skills_root:
        clients = args.skills_root
    else:
        clients = [DEFAULT_SKILLS_DIR]
        repository = (REPO_ROOT / "scripts" / "sync.py").is_file() or (REPO_ROOT / ".git").exists()

    results = {}
    failed = False
    for client in clients:
        try:
            root = client if repository else _installed_root(client)
            key = str(root)
            if key not in results:
                stats = {} if args.stats else None
                results[key] = _audit_content(root, repository=repository, stats=stats)
                if stats is not None:
                    for label, count in sorted(stats.items()):
                        print(f"STAT: {label}: {count} chars")
                    print(f"STAT: total: {len(stats)} files, {sum(stats.values())} chars")
            errors = results[key]
        except (OSError, ValueError, RuntimeError) as exc:
            errors = [str(exc)]
        if errors:
            failed = True
            for error in errors:
                print(f"FAIL: {client}: {error}")
        else:
            print(f"OK: audited {len(EXPECTED_SKILLS)} skills in {client} (self-contained, policies, and links clean)")
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
