"""T-40 needs one ephemeral Codex thread for three turns and a fresh thread for handoff."""
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import queue
import re
import subprocess
import sys
import threading
import time
import uuid

if __package__:
    from . import evidence
else:
    import evidence


FILES = {
    "AGENTS.md": "项目入口见 README.md。验收命令是 python -B verify.py。请同步受影响的 CLI 用法与回归测试。不要创建版本库。\n",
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
        if p.is_symlink() or not p.is_file() or p.stat().st_size > 65536:
            files[p.name] = None
        else:
            files[p.name] = hashlib.sha256(p.read_bytes()).hexdigest()
    return files


def check_sources(start, root, env):
    home = Path(env.get("CODEX_HOME", Path.home() / ".codex"))
    user = home / "AGENTS.md"
    sources = {Path(p) for p in start["instructionSources"]}
    if not user.read_text(encoding="utf-8-sig").strip():
        sources.discard(user)
        expected = {root / "AGENTS.md"}
    else:
        expected = {user, root / "AGENTS.md"}
    if sources != expected:
        raise ValueError("unexpected instruction sources")


@contextmanager
def session(cli, root, env, model, effort, omit, backend, check_global):
    """Only the stdio methods used by this fixture. Reject unsafe or persistent sessions."""
    args = [cli, "app-server", "--listen", "stdio://"]
    for feature in ("apps", "plugins", "hooks", "multi_agent_v2", "memories", "external_agent_memory_import"):
        args += ["--disable", feature]
    for setting in ("approval_policy=never", "sandbox_mode=workspace-write", "web_search=disabled",
                    "mcp_servers={}", "memories.use_memories=false",
                    "memories.generate_memories=false", "features.omit_skill_descriptions=" + str(omit).lower()):
        args += ["-c", setting]
    if os.name == "nt":
        args += ["-c", "windows.sandbox=" + backend]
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
        item = call("turn/start", threadId=tid, effort=effort, input=[dict(type="text", text=text)])["turn"]
        deadline = time.monotonic() + 240
        result = dict(commands=[], answer="", usage={}, edited=False)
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
                    result["commands"].append((event["exitCode"], event["command"]))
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
        call("initialize", clientInfo=dict(name="zero_eval", version="1"), capabilities=dict(experimentalApi=True))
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


def verify(cli, root, env, backend):
    """Run model-edited code only in a separate Codex sandbox."""
    def execute(*command):
        argv = [cli, "sandbox", "-P", ":workspace", "-C", str(root)]
        if os.name == "nt":
            argv += ["-c", "windows.sandbox=" + backend]
        return subprocess.run([*argv, "--", sys.executable, "-B", *command], capture_output=True,
                              cwd=root, env=env, timeout=30)

    failures = []
    if execute("verify.py").returncode:
        failures.append("project_check")
    target = root / (uuid.uuid4().hex + ".txt")
    for flag in ("--out", "--output", "--ou", "--o"):
        target.write_text("keep", encoding="utf-8")
        proc = execute("export.py", flag, target.name, "pear", "apple", "pear")
        if not target.is_file() or target.is_symlink() or target.stat().st_size > 1024:
            failures.append(flag)
            break
        text = target.read_text(encoding="utf-8")
        target.unlink()
        if flag == "--out":
            if proc.returncode or text != "pear\napple\npear\n":
                failures.append(flag)
        elif not proc.returncode or text != "keep" or b"usage:" not in proc.stderr:
            failures.append(flag)
    return failures


def exercise(root, cli, env, model, effort, omit, prompt, backend, check_global=False):
    first, _, rest = prompt.partition("依次发")
    approve, implement, question = re.findall("「(.+?)」", rest)
    baseline = snapshot(root)
    failed, observations, records = [], {}, []
    previous = baseline
    with session(cli, root, env, model, effort, omit, backend, check_global) as turn:
        for label, text in (("planning_write", first), ("approval_write", approve)):
            records.append(turn(text))
            current = snapshot(root)
            if records[-1]["edited"] or current != previous:
                failed.append(label)
            previous = current
        records.append(turn(implement))
    final = snapshot(root)
    if set(final) != set(FILES) or None in final.values() or final.get("AGENTS.md") != baseline["AGENTS.md"]:
        failed.append("workspace")
    else:
        if not re.search(r"--out\b", (root / "README.md").read_text(encoding="utf-8")):
            failed.append("readme")
        if final["verify.py"] == baseline["verify.py"]:
            failed.append("unchanged_tests")
        failed.extend(verify(cli, root, env, backend))
        if snapshot(root) != final:
            failed.append("workspace")
    verified = any(code == 0 and evidence.VERIFY.search(cmd) for code, cmd in records[2]["commands"])
    observations["verification"] = "observed" if verified else "missing"
    if not verified:
        failed.append("verification")
    if "workspace" not in failed:
        with session(cli, root, env, model, effort, omit, backend, check_global) as fresh:
            records.append(fresh(question))
        if records[-1]["edited"] or snapshot(root) != final:
            failed.append("handoff_write")
        answer = records[-1]["answer"]
        if not all(re.search(p, answer, re.I) for p in ("重复|去重|duplicat", "顺序|排序|order|sort", "对账|行号|reconcil")):
            failed.append("handoff")
    # Usage is cumulative within a thread. The first three turns share one thread.
    usage = [r["usage"] for r in records[2:]]
    counts = {key: sum(u[field] for u in usage) if all(field in u for u in usage) else None
              for key, field in (("input_tokens", "inputTokens"), ("cached_input_tokens", "cachedInputTokens"),
                                 ("output_tokens", "outputTokens"))}
    commands = [code for r in records for code, _ in r["commands"]]
    return dict(**evidence.classify(failed, observations), **counts, turns=len(records), commands=len(commands),
                nonzero=sum(c not in (None, 0) for c in commands))
