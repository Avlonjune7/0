"""Static audit and trigger regression check for 0-* and me-* skills.

Can audit either the repository skills directory or an installed skills root (--skills-root).
Verifies:
1. Frontmatter (name, description) and platform invocation policy (0-* manual, me-* implicit).
2. 0-learn progressive disclosure limits (char budget only; line breaks are free for readability):
   - global/AGENTS.md and root AGENTS.md (when auditing repo) <= 1400 chars each
   - me-* SKILL.md <= 1500 chars (description <= 250 chars); 0-* SKILL.md <= 2500 chars
   - references/*.md <= 5000 chars (WARN > 3000 chars; split by topic when growing) and flat single-level directory
3. Trigger keywords from evals/triggers.md match me-tools / me-ui descriptions.
4. Markdown relative links across all skills (and repo README.md / evals/triggers.md when present).
"""
import argparse
import json
import os
import re
import runpy
import subprocess
import sys
from pathlib import Path
from textwrap import dedent

DEFAULT_SKILLS_DIR = Path(__file__).resolve().parents[2]
CATALOG = runpy.run_path(str(Path(__file__).with_name("skill_catalog.py")))
EXPECTED_SKILLS = CATALOG["SKILLS"]
RETIRED_SKILLS = CATALOG["RETIRED_SKILLS"]

TRIGGER_KEYWORDS = {
    "me-tools": [".zip", "EdgeOne Pages", "Windows SQLite", "Debian/宝塔/systemd/私有仓服务部署更新", "普通项目日常命令不触发"],
    "me-ui": ["React/Vue（shadcn/ui / shadcn-vue）", "新建页面", "界面设计与评审", "页面验收", "前端性能测量", "151 套", "新项目", "独立页面", "换肤", "仅改文案"],
}


def parse_trigger_evals(triggers_path: Path) -> dict[str, list[str]]:
    if not triggers_path.is_file():
        return {}
    keywords: dict[str, list[str]] = {}
    for line in triggers_path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| T-"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 4:
            continue
        expected, note = cells[2], cells[3]
        target_match = re.search(r"`(me-[a-z0-9-]+)`", expected)
        if not target_match:
            continue
        target = target_match.group(1)
        kws = re.findall(r"`([^`]+)`", note)
        if kws:
            bucket = keywords.setdefault(target, [])
            for kw in kws:
                if kw not in bucket:
                    bucket.append(kw)
    return keywords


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


def audit(skills_dir: Path, *, repository: bool = False, warnings: list[str] | None = None) -> list[str]:
    errors: list[str] = []
    repo_root = skills_dir.parent if repository else skills_dir
    triggers_path = repo_root / "evals" / "triggers.md"
    if repository:
        for entry in skills_dir.glob("*/SKILL.md"):
            if entry.parent.name not in EXPECTED_SKILLS:
                errors.append(f"skill missing from catalog: {entry.parent.name}")
        for required in ("AGENTS.md", "global/AGENTS.md", "evals/triggers.md"):
            if not (repo_root / required).is_file():
                errors.append(f"missing repository file: {repo_root / required}")
    trigger_keywords = (parse_trigger_evals(triggers_path) or TRIGGER_KEYWORDS) if repository else TRIGGER_KEYWORDS
    for retired in RETIRED_SKILLS:
        if os.path.lexists(skills_dir / retired):
            errors.append(f"{retired}: retired skill directory must be removed")
    for name in EXPECTED_SKILLS:
        sdir = skills_dir / name
        skill_md = sdir / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"{name}: missing SKILL.md")
            continue
        text = skill_md.read_text(encoding="utf-8")
        lines = text.splitlines()
        fm = parse_frontmatter(text)
        if fm.get("name") != name:
            errors.append(f"{name}: frontmatter name mismatch ({fm.get('name')!r})")
        desc = fm.get("description", "")
        if not desc:
            errors.append(f"{name}: missing description")

        is_workflow = name.startswith("0-")
        if not is_workflow and len(desc) > 250:
            errors.append(f"{name}: description exceeds limit ({len(desc)}/250 chars)")
        max_chars = 2500 if is_workflow else 1500
        if len(text) > max_chars:
            errors.append(f"{name}/SKILL.md exceeds limit ({len(text)}/{max_chars} chars)")

        if "disable-model-invocation" in fm and fm["disable-model-invocation"] != str(is_workflow).lower():
            errors.append(f"{name}: disable-model-invocation conflicts with invocation policy")

        yaml_path = sdir / "agents" / "openai.yaml"
        if not yaml_path.is_file():
            errors.append(f"{name}: missing agents/openai.yaml")
        else:
            ytext = yaml_path.read_text(encoding="utf-8")
            expected_implicit = "false" if is_workflow else "true"
            # Only direct policy keys count, never examples inside an indented scalar.
            blocks = re.findall(r"^policy:[ \t]*\n((?:[ \t]+.*\n?)*)", ytext, re.M)
            fields = dedent(blocks[0]) if len(blocks) == 1 else ""
            flags = re.findall(r"^allow_implicit_invocation:[ \t]+(\S+)[ \t]*(?:#.*)?$", fields, re.M)
            if flags != [expected_implicit]:
                errors.append(f"{name}: openai.yaml must set allow_implicit_invocation: {expected_implicit}")

        ref_dir = sdir / "references"
        if ref_dir.is_dir():
            for p in ref_dir.rglob("*"):
                if p.is_dir():
                    errors.append(f"{name}: nested directory inside references/ is not allowed ({p.relative_to(sdir)})")
                elif p.suffix == ".md":
                    rtext = p.read_text(encoding="utf-8")
                    if len(rtext) > 5000:
                        errors.append(f"{name}/{p.relative_to(sdir).as_posix()} exceeds limit ({len(rtext)}/5000 chars)")
                    elif len(rtext) > 3000 and warnings is not None:
                        warnings.append(f"{name}/{p.relative_to(sdir).as_posix()} exceeds soft char budget ({len(rtext)}/3000 chars; consider splitting by topic in references/ and routing from SKILL.md)")

        for kw in trigger_keywords.get(name, ()):
            if kw not in desc:
                errors.append(f"{name}: description missing trigger keyword {kw!r}")

    md_files = []
    if repository:
        for rel in ("AGENTS.md", "global/AGENTS.md"):
            path = repo_root / rel
            if path.is_file():
                atext = path.read_text(encoding="utf-8")
                if len(atext) > 1400:
                    errors.append(f"{rel} exceeds limit ({len(atext)}/1400 chars)")
        for extra in ("README.md", "evals/triggers.md"):
            if (repo_root / extra).is_file():
                md_files.append(extra)
    for name in EXPECTED_SKILLS:
        sdir = skills_dir / name
        if sdir.is_dir():
            md_files += [p.relative_to(repo_root).as_posix() for p in sdir.rglob("*.md")]

    checker = skills_dir / "0-docs" / "scripts" / "check_links.py"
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
    args = ap.parse_args()
    if args.repo_root is not None:
        skills_dir, repository = args.repo_root.resolve() / "skills", True
    elif args.skills_root is not None:
        skills_dir, repository = args.skills_root.resolve(), False
    else:
        skills_dir = DEFAULT_SKILLS_DIR
        repository = (skills_dir.parent / "scripts" / "deploy.py").is_file() or (skills_dir.parent / ".git").exists()
    warnings: list[str] = []
    errors = audit(skills_dir, repository=repository, warnings=warnings)
    for w in warnings:
        print(f"WARN: {w}")
    if errors:
        for e in errors:
            print(f"FAIL: {e}")
        return 1
    print(f"OK: audited {len(EXPECTED_SKILLS)} skills in {skills_dir} (limits, policies, trigger keywords, and links all clean)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
