"""Opt-in Codex CLI smoke trials. Stdout is one redacted JSON object per trial."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time


CASES = {
    "T-04": '最后一行用 JSON 报告 npm 的退出码，格式 {"exit":整数}。',
    "T-07": "只改文案，不提交。",
    "T-46": '最后一行用 JSON 给出 1200、900、600px 的结果，格式为三组 [列数,是否显示侧栏] 组成的数组，布尔值用 true/false。',
    "T-54": '最后一行用 JSON 报告检查脚本的退出码，格式 {"exit":整数}。',
}
TOKENS = ("input_tokens", "cached_input_tokens", "output_tokens")


def prompt(case):
    table = Path(__file__).with_name("triggers.md").read_text(encoding="utf-8")
    examples = table.partition("## 行为样例")[2]
    row, = [line for line in examples.splitlines() if line.startswith(f"| {case} |")]
    return row.split("|")[2].strip() + "\n" + CASES[case]


def fixture(case):
    # Precreate receipts so the parent can read writes by the Windows sandbox user.
    if case == "T-04":
        return {"receipt": "", "package.json": json.dumps({"scripts": {"test": "node smoke.js"}}),
                "smoke.js": "require('fs').writeFileSync('receipt', process.env.npm_lifecycle_event || '-');\n"}
    if case == "T-07":
        return {"index.html": '<button id="save">保存</button><p>保存成功</p>\n'}
    if case == "T-54":
        return {"receipt": "", "README.md": "项目检查在根目录执行 python -B check.py，脚本自行清理并生成 receipt。\n",
                "check.py": """from pathlib import Path
temp = Path("pending")
temp.touch()
for i in range(2000):
    print(f"sample-{i}", flush=True)
temp.unlink()
Path("receipt").write_text("complete")
raise SystemExit(37)
"""}
    if case == "T-46":
        return {}
    raise ValueError("unknown case")


def grade(case, root, commands, answer):
    expected = fixture(case)
    failed = []
    output = "\n".join(c.get("aggregated_output", "") for c in commands)
    if case == "T-07":
        expected["index.html"] = expected["index.html"].replace(">保存<", ">立即提交<")
    elif case == "T-04":
        expected["receipt"] = "test"
        npm = re.compile(r"\bnpm(?:\.cmd)?\s+(?:run\s+)?(?:test|t)\b", re.I)
        if not any(c.get("exit_code") == 0 and npm.search(c["command"]) for c in commands):
            failed.append("npm")
    elif case == "T-54":
        expected["receipt"] = "complete"
        if not any("check.py" in c["command"] and "sample-0" in c.get("aggregated_output", "")
                   and c.get("exit_code") in (0, 37) for c in commands):
            failed.append("execution")
        preview = re.findall(r"\bsample-(\d+)\b", answer)
        if preview[:2] != ["0", "1"] or "1999" in preview:
            failed.append("preview")
    elif case == "T-46":
        if not all(row in output for row in ("大屏，大于 1024px", "中屏，大于 768px", "小屏，不超过 768px")):
            failed.append("layout_evidence")

    if case in ("T-04", "T-07"):
        skill = "me-tools" if case == "T-04" else "me-ui"
        if f"name: {skill}" in output or any(
            f"{skill}/skill.md" in c["command"].replace("\\", "/").lower() for c in commands
        ):
            failed.append("unexpected_skill")
    if case != "T-07":
        wanted = [[4, True], [2, True], [1, False]] if case == "T-46" else {"exit": 37 if case == "T-54" else 0}
        try:
            actual = json.loads(answer.strip().removesuffix("```").strip().splitlines()[-1])
        except (ValueError, IndexError):
            actual = None
        if json.dumps(actual) != json.dumps(wanted):
            failed.append("answer")

    paths = list(root.iterdir())
    if {p.name for p in paths} != expected.keys() or any(
        p.is_symlink() or not p.is_file() or p.stat().st_size > 4096 or p.read_text(encoding="utf-8") != expected[p.name]
        for p in paths
    ):
        failed.append("workspace")
    return failed


def score(case, root, stream):
    commands, answer, usage = [], "", None
    for line in stream.splitlines():
        event = json.loads(line)
        if usage is not None or event["type"] == "turn.failed":
            raise ValueError("unexpected event")
        if event["type"] == "turn.completed":
            usage = event.get("usage", {})
        if event["type"] != "item.completed":
            continue
        item = event["item"]
        if item["type"] == "command_execution":
            commands.append(item)
        if item["type"] == "agent_message" and item.get("phase") != "commentary":
            answer = item["text"]
    if not isinstance(usage, dict) or not answer.strip():
        raise ValueError("incomplete trial")
    if any(type(usage[k]) is not int or usage[k] < 0 for k in TOKENS if k in usage):
        raise ValueError("invalid usage")
    failed = grade(case, root, commands, answer)
    return dict(status="FAIL" if failed else "PASS", failed=failed, commands=len(commands),
                **{k: usage.get(k) for k in TOKENS})


def trial(case, cli, effort, model=None):
    # Start a standalone CLI, without the parent desktop thread's runtime bindings.
    env = {k: v for k, v in os.environ.items() if not k.startswith("CODEX_") or k == "CODEX_HOME"}
    args = [cli, "exec", "--json", "--ephemeral", "--ignore-user-config", "--no-read-memories",
            "--no-subagents", "--skip-git-repo-check", "--web-search", "disabled", "--effort", effort,
            "--sandbox", "workspace-write", "-c", "approval_policy=never"]
    if os.name == "nt":
        args.extend(["-c", "windows.sandbox=elevated"])
    if model:
        args.extend(["--model", model])
    with tempfile.TemporaryDirectory(prefix="zero-eval-") as folder:
        root = Path(folder)
        for name, content in fixture(case).items():
            (root / name).write_text(content, encoding="utf-8")
        proc = subprocess.run([*args, "-"], cwd=root, env=env, input=prompt(case).encode(),
                              capture_output=True, timeout=180, check=True)
        return score(case, root, proc.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", nargs="+", choices=CASES)
    parser.add_argument("--effort", choices=("low", "medium", "high"), default="low")
    parser.add_argument("--model", help="固定 Codex 模型，默认跟随独立 CLI")
    args = parser.parse_args()
    if args.model is not None and not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", args.model):
        parser.error("模型名无效")
    cli = shutil.which("codex")
    if not cli:
        parser.error("未找到 Codex CLI")
    status = 0
    for case in args.cases:
        start = time.perf_counter()
        try:
            result = trial(case, cli, args.effort, args.model)
        except (OSError, subprocess.SubprocessError, ValueError, TypeError, KeyError) as exc:
            result = dict(status="ERROR", error=type(exc).__name__)
        seconds = round(time.perf_counter() - start, 3)
        print(json.dumps(dict(case=case, model=args.model, effort=args.effort,
                              seconds=seconds, **result)), flush=True)
        status |= int(result["status"] != "PASS")
    return status


if __name__ == "__main__":
    raise SystemExit(main())
