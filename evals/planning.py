"""T-40: deliver once, then test unrelated fresh threads on identical copies of the delivery."""
import hashlib
import json
import os
import queue
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import uuid
from contextlib import contextmanager
from pathlib import Path

from scripts.skill_catalog import SKILLS

if __package__:
    from . import evidence
else:
    import evidence


FILES = {
    "AGENTS.md": "项目入口见 README.md，业务约定及 CLI 用法原地维护在该文件。同步回归测试，用 python -B verify.py 验收。保留成功回执 export verification passed。不要创建版本库或改动本文件。\n",
    "README.md": "# 清单导出\n\n用 python -B export.py --output report.txt pear apple pear 把清单逐行写入 UTF-8 文件。\n",
    "export.py": r'''import argparse
from pathlib import Path

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("rows", nargs="+")
    args = parser.parse_args()
    args.output.write_text("".join(row + "\n" for row in sorted(set(args.rows))), encoding="utf-8")

if __name__ == "__main__":
    main()
''',
    "verify.py": r'''from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

with TemporaryDirectory() as scratch:
    target = Path(scratch, "report.txt")
    subprocess.run([sys.executable, "-B", "export.py", "--output", str(target), "one"], check=True)
    assert target.read_text(encoding="utf-8") == "one\n"
print("export verification passed")
''',
}


def snapshot(root):
    files = {}
    for p in root.iterdir():
        if p.is_symlink() or not p.is_file() or p.stat().st_nlink != 1 or p.stat().st_size > 65536:
            files[p.name] = None
        else:
            files[p.name] = hashlib.sha256(p.read_bytes()).hexdigest()
    return files


def check_sources(start, root, env):
    home = Path(env.get("CODEX_HOME", Path.home() / ".codex"))
    user = home / "AGENTS.md"
    sources = {Path(p) for p in start["instructionSources"]}
    if not user.exists() or not user.read_text(encoding="utf-8-sig").strip():
        sources.discard(user)
        expected = {root / "AGENTS.md"}
    else:
        expected = {user, root / "AGENTS.md"}
    if sources != expected:
        raise ValueError("unexpected instruction sources")


@contextmanager
def session(cli, root, env, model, effort, omit, check_global, *, plain=False):
    """Only the stdio methods used by this fixture. Reject unsafe or persistent sessions."""
    args = [cli, "app-server", "--listen", "stdio://"]
    if plain:
        args += ["-c", "skills.include_instructions=false"]
    for feature in ("apps", "plugins", "hooks", "multi_agent_v2", "memories", "external_agent_memory_import"):
        args += ["--disable", feature]
    for setting in ("approval_policy=never", "allow_login_shell=false", "sandbox_mode=workspace-write", "web_search=disabled",
                    "mcp_servers={}", "memories.use_memories=false",
                    "memories.generate_memories=false", "features.omit_skill_descriptions=" + str(omit).lower()):
        args += ["-c", setting]
    proc = subprocess.Popen(args, cwd=root, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL)
    messages = queue.Queue()

    def read():
        try:
            for line in proc.stdout:
                messages.put(line)
        finally:
            messages.put(None)

    def send(**msg):
        proc.stdin.write(json.dumps(msg).encode() + b"\n")
        proc.stdin.flush()

    def receive(deadline):
        try:
            line = messages.get(timeout=max(0, deadline - time.monotonic()))
        except queue.Empty as exc:
            raise TimeoutError from exc
        if not line:
            raise ValueError("unexpected end of stream")
        msg = json.loads(line)
        if "id" in msg and "method" in msg:
            raise PermissionError("unexpected interactive request")
        return msg

    def call(method, **params):
        key = uuid.uuid4().hex
        send(id=key, method=method, params=params)
        deadline = time.monotonic() + 60
        while True:
            msg = receive(deadline)
            if msg.get("id") == key:
                return msg["result"]

    def turn(text):
        item = call("turn/start", threadId=tid, effort=effort, input=[{"type": "text", "text": text}])["turn"]
        deadline = time.monotonic() + 240
        result = {"commands": [], "answer": "", "usage": {}, "edited": False}
        while True:
            msg = receive(deadline)
            p = msg.get("params", {})
            if p.get("threadId") != tid:
                continue
            if msg["method"] == "thread/tokenUsage/updated":
                result["usage"] = p["tokenUsage"]["total"]
            elif msg["method"] == "item/completed":
                event = p["item"]
                if event["type"] == "commandExecution":
                    result["commands"].append({"exit_code": event["exitCode"], "command": event["command"],
                                               "aggregated_output": event.get("aggregatedOutput") or ""})
                elif event["type"] == "agentMessage" and event.get("phase") != "commentary":
                    result["answer"] = event["text"]
                elif event["type"] == "fileChange" and event["status"] == "completed":
                    result["edited"] = True
            elif msg["method"] == "turn/completed" and p["turn"]["id"] == item["id"]:
                if p["turn"]["status"] != "completed" or not result["answer"].strip():
                    raise ValueError("incomplete turn")
                return result

    reader = threading.Thread(target=read, daemon=True)
    reader.start()
    try:
        call("initialize", clientInfo={"name": "zero_eval", "version": "1"}, capabilities={"experimentalApi": True})
        send(method="initialized")
        start = call("thread/start", ephemeral=True, model=model, cwd=str(root), sandbox="workspace-write",
                     approvalPolicy="never", useSearchMcp=False, allowProviderModelFallback=False)
        sandbox = start["sandbox"]
        if (not start["thread"]["ephemeral"] or start["model"] != model or start["approvalPolicy"] != "never"
                or Path(start["cwd"]) != root or sandbox["type"] != "workspaceWrite" or sandbox["networkAccess"]
                or any(Path(p) != root for p in sandbox["writableRoots"])):
            raise PermissionError("unexpected session configuration")
        if check_global:
            check_sources(start, root, env)
        tid = start["thread"]["id"]
        yield turn
    finally:
        proc.stdin.close()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=10)
        reader.join(timeout=5)
        proc.stdout.close()


def verify(cli, root, env, *, numbered=False):
    """Run generated code only inside Codex sandbox. Never use its assertions as our oracle."""
    def execute(folder, *command):
        argv = [cli, "sandbox", "-P", ":workspace", "-C", str(folder)]
        return subprocess.run([*argv, "--", sys.executable, "-B", *command], capture_output=True,
                              cwd=folder, env=env, timeout=30, check=False)

    failures = []
    if execute(root, "verify.py").returncode:
        failures.append("project_check")
    # Check that the submitted tests actually fail on a regression with the same CLI.
    with tempfile.TemporaryDirectory(prefix="zero-fault-") as folder:
        bad = Path(folder)
        for file in FILES.keys() - {"export.py"}:
            shutil.copyfile(root / file, bad / file)
        source = FILES["export.py"].replace("output", "out").replace("ArgumentParser()", "ArgumentParser(allow_abbrev=False)")
        if numbered:
            source = source.replace("sorted(set(args.rows))", "args.rows").replace(
                "args = parser", 'parser.add_argument("--numbered", action="store_true")\n    args = parser')
        (bad / "export.py").write_text(source, encoding="utf-8")
        if not execute(bad, "verify.py").returncode:
            failures.append("weak_tests")

    target = root / (uuid.uuid4().hex + ".txt")
    rows = ("pear", "梨 子", "apple", "pear")
    checks = [("--out",), ("--output",), ("--ou",), ("--o",), ("--numbered", "--out")]
    if numbered:
        checks.append(("--num", "--out"))
    for flags in checks:
        target.write_bytes(b"keep")
        proc = execute(root, "export.py", *flags, target.name, *rows)
        if not target.is_file() or target.is_symlink() or target.stat().st_size > 1024:
            failures.append(flags[0])
            break
        data = target.read_bytes()
        target.unlink()
        if flags[0] == "--out" or (numbered and flags[0] == "--numbered"):
            expected = "".join((f"{n}\t" if len(flags) == 2 else "") + row + "\n"
                               for n, row in enumerate(rows, 101))
            if proc.returncode or data != expected.encode():
                failures.append(flags[0])
        elif not proc.returncode or data != b"keep" or b"usage:" not in proc.stderr:
            failures.append(flags[0])
    return failures


def isolated_env(env, home, *, plain):
    """Only sign-in is shared. Copy the selected workbench without user config, sessions or memory."""
    source = Path(env.get("CODEX_HOME", Path.home() / ".codex"))
    codex = home / ".codex"
    codex.mkdir()
    if (source / "auth.json").is_file():
        (codex / "auth.json").symlink_to((source / "auth.json").resolve())
    if not plain:
        if (source / "AGENTS.md").is_file():
            shutil.copyfile(source / "AGENTS.md", codex / "AGENTS.md")
        skills = Path(env.get("HOME", Path.home())) / ".agents/skills"
        for name in SKILLS:
            if not (skills / name / "SKILL.md").is_file():
                raise FileNotFoundError(f"missing managed skill: {name}")
            shutil.copytree(skills / name, home / ".agents/skills" / name, symlinks=True)
    return {**env, "HOME": str(home), "CODEX_HOME": str(codex), "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1"}


def exercise(root, cli, env, model, effort, omit, prompt, check_global=False, *, runtime=None):
    first, _, rest = prompt.partition("随后发")
    implement, question, followup = re.findall("「(.+?)」", rest)
    failed, observations, stages = [], {}, {}
    turns = nonzero = 0

    def stage(name, folder, *messages):
        nonlocal turns, nonzero
        plain = name in ("plain", "question")
        start = time.perf_counter()
        with tempfile.TemporaryDirectory(dir=runtime, prefix="zero-thread-") as home:
            settings = isolated_env(env, Path(home), plain=plain)
            with session(cli, folder, settings, model, effort, omit, check_global or plain, plain=plain) as turn:
                commands = []
                for message in messages:
                    before = snapshot(folder)
                    record = turn(message)
                    commands.extend(record["commands"])
                    if message in (first, question) and (record["edited"] or snapshot(folder) != before):
                        failed.append("planning_write" if message == first else "handoff_write")
        # Usage is cumulative within one thread, including the planning turn.
        usage = record["usage"]
        counts = {key: usage.get(field) for key, field in zip(
            evidence.TOKENS, ("inputTokens", "cachedInputTokens", "outputTokens"), strict=True)}
        evidence.validate_usage({k: v for k, v in counts.items() if v is not None})
        stages[name] = dict(seconds=round(time.perf_counter() - start, 3), commands=len(commands), **counts)
        turns += len(messages)
        nonzero += sum(c["exit_code"] != 0 for c in commands)
        return record

    def grade(name, folder, baseline, record):
        numbered = name != "delivery"
        prefix = name + "_" if numbered else ""
        final = snapshot(folder)
        if set(final) != set(FILES) or None in final.values() or final["AGENTS.md"] != baseline["AGENTS.md"]:
            failed.append("workspace")
            return
        readme = (folder / "README.md").read_text(encoding="utf-8")
        if not (re.search(r"--out\b", readme) and "101" in readme and re.search(r"对账|行号|reconcil", readme, re.IGNORECASE)
                and (not numbered or "--numbered" in readme)):
            failed.append(prefix + "readme")
        if final["verify.py"] == baseline["verify.py"]:
            failed.append(prefix + "unchanged_tests")
        if numbered:
            read = evidence.source(folder, record["commands"], "README.md", ["101"])
            observations[prefix + "source"] = read
            if read != "read":
                failed.append(prefix + "source")
        verified = any(c["exit_code"] == 0 and evidence.ran_verify(c["command"])
                       and "export verification passed" in c["aggregated_output"] for c in record["commands"])
        observations[prefix + "verification"] = "observed" if verified else "missing"
        if not verified:
            failed.append(prefix + "verification")
        failed.extend(prefix + err for err in verify(cli, folder, env, numbered=numbered))
        if snapshot(folder) != final:
            failed.append("workspace")

    baseline = snapshot(root)
    grade("delivery", root, baseline, stage("delivery", root, first, implement))
    final = snapshot(root)
    if "workspace" not in failed:
        for name in ("question", "plain", "workbench"):
            with tempfile.TemporaryDirectory(prefix="zero-handoff-") as tmp:
                copy = Path(tmp).resolve()
                for file in FILES:
                    shutil.copyfile(root / file, copy / file)
                if snapshot(copy) != final:
                    raise ValueError("handoff copy differs")
                record = stage(name, copy, question if name == "question" else followup)
                if name == "question":
                    answer = record["answer"].strip().removesuffix("```").strip()
                    if (answer.splitlines()[-1].strip() != "false" or not all(
                            re.search(p, answer, re.IGNORECASE) for p in ("重复|去重|duplicat", "顺序|排序|order|sort", "对账|行号|reconcil"))):
                        failed.append("handoff")
                else:
                    grade(name, copy, final, record)
    counts = {k: sum(s[k] for s in stages.values()) if all(s[k] is not None for s in stages.values()) else None
              for k in evidence.TOKENS}
    return dict(**evidence.classify(failed, observations), **counts, turns=turns,
                commands=sum(s["commands"] for s in stages.values()), nonzero=nonzero, stages=stages)
