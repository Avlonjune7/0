"""Read-only Antigravity trials. Keep raw events in memory only."""
import json
import subprocess
import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.skill_catalog import SKILLS


def parse(stream):
    commands = {}
    result = None
    conversation = None
    expanded = []
    for line in stream.splitlines():
        event = json.loads(line)
        if not isinstance(event, dict) or result is not None:
            raise ValueError("invalid Antigravity event")
        kind = event["event"]
        if kind == "init" and conversation is None:
            conversation = event["conversation_id"]
            if not isinstance(conversation, str) or not conversation.strip():
                raise ValueError("missing Antigravity conversation")
            meta = event.get("init", {})
            if not isinstance(meta, dict):
                raise ValueError("invalid Antigravity initialization")
            expanded = meta.get("expanded_commands") or []
            if not isinstance(expanded, list) or any(not isinstance(item, dict) for item in expanded):
                raise ValueError("invalid Antigravity expansion")
        elif kind == "step_update":
            step = event["step_update"]
            if not isinstance(step, dict) or not conversation or step["conversation_id"] != conversation:
                raise ValueError("unexpected Antigravity step")
            name = step.get("tool_name")
            if not name or step["state"] != "DONE" or name in ("update_focus", "update_steps", "finish"):
                continue
            tool = step.get("tool_info")
            if tool is None and name != "read_file":
                tool = {}
            if not isinstance(tool, dict):
                raise ValueError("invalid Antigravity tool")
            output = tool.get("output")
            if output is not None and not isinstance(output, str):
                raise ValueError("invalid Antigravity tool")
            args = tool.get("parameters") if isinstance(tool.get("parameters"), dict) else {}
            path = args.get("Path")
            if name == "read_file" and (not path or not output):
                raise ValueError("incomplete read")
            command = name + " " + (path if path else json.dumps(args, ensure_ascii=False))
            commands[step["step_index"]] = {"command": command, "tool": name, "aggregated_output": output or "",
                                                 "exit_code": 0 if name == "read_file" else None}
        elif kind == "result":
            result = event["result"]
        else:
            raise ValueError("unrecognized Antigravity event")
    if isinstance(result, dict) and result.get("denied_actions"):
        raise PermissionError("Antigravity action denied")
    if (not conversation or not isinstance(result, dict) or result["conversation_id"] != conversation
            or result["status"] != "SUCCESS" or not isinstance(result["response"], str)
            or not result["response"].strip()):
        raise ValueError("incomplete Antigravity trial")
    counts = result.get("usage", {})
    if not isinstance(counts, dict):
        raise TypeError("invalid Antigravity usage")
    usage = {key: counts.get(key) for key in ("input_tokens", "cache_read_tokens", "output_tokens")}
    if any(type(n) is not int or n < 0 for n in usage.values() if n is not None):
        raise ValueError("invalid Antigravity token count")
    # AGY's cache reads can exceed input_tokens. Never subtract them from input.
    usage["cached_input_tokens"] = None
    # Native slash commands can inject the skill without a read_file event.
    for item in expanded:
        if item.get("type") == "skill" and item.get("name") in SKILLS:
            usage["expanded_skill"] = item["name"]
            break
    return list(commands.values()), result["response"], usage


def execute(root: Path, cli: str, model: str, effort: str, prompt: str, *, local=False):
    first = prompt.split(" ", 1)[0]
    prefix = first + " " if first.startswith("/") and first[1:] in SKILLS else ""
    prompt = prefix + "只读环境，文件用 read_file 工具查阅，终端不可用，不写入。\n" + prompt[len(prefix):]
    args = [cli, "--no-server", "--sandbox", "--mode", "plan", "--model", model, "--effort", effort,
            "--output-format", "stream-json", "--print-timeout", "120s"]
    if local:
        # Print mode cannot ask for read access outside the workspace. Scope the exception
        # to this process and to physical, managed directories only.
        base = Path.home() / ".agents/skills"
        paths = [base / name for name in SKILLS]
        if any(not p.is_dir() or p.resolve(strict=True) != p for p in paths):
            raise ValueError("missing or redirected local skill")
        rules = [f"read_file({p})" for p in paths]
        args.extend(["--settings", json.dumps({"permissions": {"allow": rules}})])
    result = subprocess.run([*args, "-p", prompt], cwd=root, stdin=subprocess.DEVNULL,
                            capture_output=True, timeout=150, check=True)
    return parse(result.stdout)
