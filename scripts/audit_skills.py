"""Static audit and trigger regression check for 0-* and me-* skills.

Verifies:
1. Frontmatter (name, description) and platform invocation policy (0-* manual, me-* implicit).
2. 0-learn progressive disclosure limits:
   - me-* SKILL.md <= 30 lines / 800 chars; 0-* SKILL.md <= 80 lines / 2500 chars
   - references/*.md <= 60 lines / 2000 chars and flat single-level directory
3. Trigger keywords from evals/triggers.md match me-tools / me-ui descriptions.
4. Markdown relative links across README.md, evals/triggers.md and all skills.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SKILLS_DIR = REPO / "skills"
EXPECTED_SKILLS = ("0-setup", "0-plan", "0-build", "0-review", "0-optimize", "0-handoff", "0-learn", "me-ui", "me-tools")

TRIGGER_KEYWORDS = {
    "me-tools": [".zip", "EdgeOne Pages", "Windows SQLite", "Debian/宝塔/systemd/私有仓服务部署更新", "普通项目日常命令不触发"],
    "me-ui": ["React/Vue（Astryx / shadcn-vue）", "新建页面", "页面验收", "前端性能测量", "仅改文案"],
}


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


def audit() -> list[str]:
    errors: list[str] = []
    for name in EXPECTED_SKILLS:
        sdir = SKILLS_DIR / name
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
        max_lines, max_chars = (80, 2500) if is_workflow else (30, 800)
        if len(lines) > max_lines or len(text) > max_chars:
            errors.append(f"{name}/SKILL.md exceeds limit ({len(lines)}/{max_lines} lines, {len(text)}/{max_chars} chars)")

        if is_workflow and fm.get("disable-model-invocation") != "true":
            errors.append(f"{name}: workflow skill must set disable-model-invocation: true")
        if not is_workflow and fm.get("disable-model-invocation") == "true":
            errors.append(f"{name}: preference skill must not set disable-model-invocation: true")

        yaml_path = sdir / "agents" / "openai.yaml"
        if not yaml_path.is_file():
            errors.append(f"{name}: missing agents/openai.yaml")
        else:
            ytext = yaml_path.read_text(encoding="utf-8")
            expected_implicit = "false" if is_workflow else "true"
            if f"allow_implicit_invocation: {expected_implicit}" not in ytext:
                errors.append(f"{name}: openai.yaml must set allow_implicit_invocation: {expected_implicit}")

        ref_dir = sdir / "references"
        if ref_dir.is_dir():
            for p in ref_dir.rglob("*"):
                if p.is_dir():
                    errors.append(f"{name}: nested directory inside references/ is not allowed ({p.relative_to(sdir)})")
                elif p.suffix == ".md":
                    rtext = p.read_text(encoding="utf-8")
                    rlines = rtext.splitlines()
                    if len(rlines) > 60 or len(rtext) > 2000:
                        errors.append(f"{name}/{p.relative_to(sdir).as_posix()} exceeds limit ({len(rlines)}/60 lines, {len(rtext)}/2000 chars)")

        for kw in TRIGGER_KEYWORDS.get(name, ()):
            if kw not in desc:
                errors.append(f"{name}: description missing trigger keyword {kw!r}")

    md_files = ["README.md", "evals/triggers.md"] + [p.relative_to(REPO).as_posix() for p in SKILLS_DIR.rglob("*.md")]
    checker = SKILLS_DIR / "0-setup" / "scripts" / "check_links.py"
    res = subprocess.run([sys.executable, "-B", str(checker), "--root", str(REPO), *md_files], capture_output=True, text=True, encoding="utf-8")
    if res.returncode != 0:
        data = json.loads(res.stdout or "{}")
        errors.append(f"broken links: {data.get('broken', res.stdout)}")

    return errors


def main() -> int:
    errors = audit()
    if errors:
        for e in errors:
            print(f"FAIL: {e}")
        return 1
    print(f"OK: audited {len(EXPECTED_SKILLS)} skills (limits, policies, trigger keywords, and markdown links all clean)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
