"""On-demand LLM routing regression runner for me-* skills using evals/triggers.md."""
import argparse
import json
import os
import re
import runpy
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRIGGERS_MD = ROOT / "evals" / "triggers.md"
ROUTED_SKILLS = runpy.run_path(str(ROOT / "skills/0-learn/scripts/skill_catalog.py"))["IMPLICIT_SKILLS"]


def load_skill_descriptions(skills_dir: Path) -> dict[str, str]:
    descs: dict[str, str] = {}
    for name in ROUTED_SKILLS:
        text = (skills_dir / name / "SKILL.md").read_text(encoding="utf-8")
        m = re.match(r"\A---[ \t]*\n(.*?)\n---[ \t]*\n", text, re.S)
        if not m:
            raise ValueError(f"{name}/SKILL.md missing frontmatter")
        for line in m.group(1).splitlines():
            if line.startswith("description:"):
                descs[name] = line.split(":", 1)[1].strip()
                break
    return descs


def load_cases(triggers_path: Path) -> list[dict]:
    cases: list[dict] = []
    for line in triggers_path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| T-"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 4:
            continue
        case_id, prompt, expected_raw = cells[0], cells[1], cells[2]
        m = re.search(r"`(me-[a-z0-9-]+)`", expected_raw)
        if not m:
            continue
        target = m.group(1)
        expected = "none" if expected_raw.startswith("不触发") else target
        cases.append({"id": case_id, "prompt": prompt, "expected": expected})
    return cases


def build_router_prompt(descs: dict[str, str], user_input: str) -> str:
    options = "\n".join(f"- {k}: {v}" for k, v in descs.items())
    return (
        "You are a skill router. Choose the single best skill for the user request, or 'none' if none should trigger.\n"
        f"Available skills:\n{options}\n\n"
        f"User request: {user_input}\n"
        f"Reply with ONLY one label: {', '.join(descs)}, or none."
    )


def call_llm(prompt: str, api_key: str, base_url: str, model: str) -> str:
    url = base_url.rstrip("/") + "/chat/completions"
    body = json.dumps({
        "model": model,
        "temperature": 0,
        "max_tokens": 16,
        "messages": [{"role": "user", "content": prompt}],
    }).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    raw = data["choices"][0]["message"]["content"]
    return raw.strip().lower() if isinstance(raw, str) else ""


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dry-run", action="store_true", help="parse cases and print prompts without calling an LLM")
    ap.add_argument("--triggers", type=Path, default=TRIGGERS_MD, help="path to triggers.md")
    ap.add_argument("--skills-dir", type=Path, default=ROOT / "skills", help="path to skills directory")
    args = ap.parse_args(argv)

    descs = load_skill_descriptions(args.skills_dir)
    cases = load_cases(args.triggers)
    if not cases:
        print("No me-* trigger cases found.", file=sys.stderr)
        return 1

    if args.dry_run:
        print(f"[dry-run] loaded {len(cases)} me-* cases from {args.triggers.name}")
        for c in cases:
            print(f"- {c['id']} -> expect={c['expected']} | {c['prompt']}")
        return 0

    api_key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not api_key:
        print("Missing OPENAI_API_KEY. Set OPENAI_API_KEY (and optional OPENAI_BASE_URL / EVAL_MODEL) or use --dry-run.", file=sys.stderr)
        return 2

    base_url = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
    model = os.environ.get("EVAL_MODEL", "gpt-4o-mini")
    passed = 0
    for c in cases:
        prompt = build_router_prompt(descs, c["prompt"])
        try:
            got = call_llm(prompt, api_key, base_url, model)
        except (urllib.error.URLError, KeyError, ValueError) as err:
            print(f"FAIL {c['id']}: request error: {err}", file=sys.stderr)
            return 1
        ok = got == c["expected"]
        passed += int(ok)
        status = "PASS" if ok else "FAIL"
        print(f"{status} {c['id']}: expected={c['expected']} got={got}")

    print(f"Summary: {passed}/{len(cases)} passed ({model})")
    return 0 if passed == len(cases) else 1


if __name__ == "__main__":
    sys.exit(main())
