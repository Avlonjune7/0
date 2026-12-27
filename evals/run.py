"""Run only selected behavior samples. Emit one redacted JSON line per attempt."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
import uuid

if __package__:
    from . import agy, cases
else:
    import agy
    import cases

CASES, prompt, fixture = cases.CASES, cases.prompt, cases.fixture
TOKENS = ("input_tokens", "cached_input_tokens", "output_tokens")


def evaluate(case, root, commands, answer, usage, before=None):
    failed = cases.grade(case, root, commands, answer, before, usage.get("expanded_skill"))
    return dict(status="FAIL" if failed else "PASS", failed=failed, commands=len(commands), **usage)


def score(case, root, stream, before=None):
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
    if usage.get("cached_input_tokens", 0) > usage.get("input_tokens", 0):
        raise ValueError("invalid cache count")
    return evaluate(case, root, commands, answer, {k: usage.get(k) for k in TOKENS}, before)


def trial(case, cli, effort, model=None, client="codex"):
    with tempfile.TemporaryDirectory(prefix="zero-eval-") as folder:
        root = Path(folder)
        before = cases.prepare(case, root)
        if client == "agy":
            return evaluate(case, root, *agy.execute(root, cli, model, effort, prompt(case, client)))
        # A fresh CLI must not inherit the parent thread's runtime bindings or Git index.
        env = {k: v for k, v in os.environ.items() if not k.startswith(("CODEX_", "GIT_")) or k == "CODEX_HOME"}
        args = [cli, "exec", "--json", "--ephemeral", "--ignore-user-config", "--no-read-memories",
                "--no-subagents", "--skip-git-repo-check", "--web-search", "disabled", "--effort", effort,
                "--sandbox", "workspace-write", "-c", "approval_policy=never"]
        if os.name == "nt":
            args.extend(["-c", "windows.sandbox=elevated"])
        if model:
            args.extend(["--model", model])
        proc = subprocess.run([*args, "-"], cwd=root, env=env, input=prompt(case).encode(),
                              capture_output=True, timeout=180, check=True)
        return score(case, root, proc.stdout, before)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("cases", nargs="+", choices=CASES)
    parser.add_argument("--client", choices=("codex", "agy"), default="codex")
    parser.add_argument("--effort", choices=("low", "medium", "high"), default="low")
    parser.add_argument("--model", help="固定模型，Antigravity 必填")
    parser.add_argument("--jobs", type=int, default=1, help="同时运行的独立会话数，默认串行")
    args = parser.parse_args(argv)
    if args.jobs < 1:
        parser.error("并发数必须为正数")
    if args.model is not None and not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", args.model):
        parser.error("模型名无效")
    if args.client == "agy" and (not args.model or not all(CASES[k].readonly for k in args.cases)):
        parser.error("Antigravity 须指定模型，仅支持只读题")
    cli = shutil.which(args.client)
    if not cli:
        parser.error(f"未找到 {args.client}")
    try:
        version = subprocess.check_output([cli, "--version"], stderr=subprocess.PIPE, timeout=15).decode().strip()
    except (OSError, ValueError, subprocess.SubprocessError):
        parser.error("无法确认客户端版本")
    if not re.fullmatch(r"[\w .+-]{1,80}", version):
        parser.error("客户端版本格式异常")
    batch = dict(batch_id=uuid.uuid4().hex, plan_count=len(args.cases), client=f"{args.client} {version}",
                 jobs=args.jobs, model=args.model, effort=args.effort)
    # Compare the same fixtures, prompts and grading code, independent of the tested skill version.
    signature = hashlib.sha256()
    for src in (__file__, cases.__file__, agy.__file__):
        signature.update(Path(src).read_text(encoding="utf-8").encode())
    jobs = [(case, hashlib.sha256(signature.digest() + prompt(case, args.client).encode()).hexdigest())
            for case in args.cases]

    def attempt(job):
        case, suite = job
        start = time.perf_counter()
        try:
            result = trial(case, cli, args.effort, args.model, args.client)
        except (OSError, subprocess.SubprocessError, ValueError, TypeError, KeyError) as exc:
            result = dict(status="ERROR", error=type(exc).__name__)
        return dict(case=case, suite=suite, seconds=round(time.perf_counter() - start, 3), **result)

    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        rows = list(pool.map(attempt, jobs))
    batch["batch_seconds"] = round(time.perf_counter() - start, 3)
    for row in rows:
        print(json.dumps({**batch, **row}))
    return int(any(row["status"] != "PASS" for row in rows))


if __name__ == "__main__":
    raise SystemExit(main())
