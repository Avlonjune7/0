"""Translate native Codex and Antigravity hook payloads without reading transcripts."""
from pathlib import Path
import re
import sys


SKILLS = frozenset({"0-optimize", "0-review", "0-learn", "me-docs", "me-ui", "me-tools"})
_NAME = "(" + "|".join(sorted(SKILLS)) + r")(?![a-zA-Z0-9_-])"
_CALL = re.compile(r"(?:^|[\s，,。；;、])(?:请|帮我)?(?:读取并执行|执行|调用|使用|启用|运行|用)\s*"
                   r"\[?[$/]?" + _NAME)
_DIRECT = re.compile(r"(?:^|[\s，,。；;、])\[?[$/]" + _NAME)
_FILE = re.compile(r"(?:^|[/\\])" + _NAME + r"[/\\]SKILL\.md$", re.I)
_TOKENS = re.compile(r'''(?:"[^"]*"|'[^']*'|[^\s;&|'"()])+|[;&|\n()]''')


def no_commit(prompt):
    return bool(re.search(r"(?:不要|不许|禁止|暂不|先不|不|别)(?:自动|直接|自行|帮我)?"
                          r"(?:提交|commit)(?:代码|改动)?(?=$|[，。！,;；\s])", prompt, re.I))


def restrictions(prompt):
    return {"readonly": bool(re.search(
        r"只(?:诊断|读|查|分析|看|核对|给建议|给方案|报差异)|不(?:要)?(?:改动?|修改|写)(?:文件|代码|项目|仓库|[，。！,;；\s]|$)",
        prompt)), "no_commit": no_commit(prompt), "staged": "只审已暂存" in prompt or "只审暂存" in prompt}


def _requested(prompt):
    prompt = prompt.strip()
    if prompt in SKILLS:
        return {prompt}
    # Quoted examples and prose that merely discuss a skill are not invocations.
    if re.match(r"^(?:解释|介绍|讨论|不要|别|不调用|为什么|什么是|如何|怎么)", prompt):
        return set()
    if re.match(r"^(?:\[?[$/]?)" + _NAME + r"(?:\]\([^)]*\))?\s*(?:是什么|怎么用|如何用|的用法|有什么用|[?？])", prompt):
        return set()
    return set(_CALL.findall(prompt)) | set(_DIRECT.findall(prompt))


def _tool_action(data):
    tool = data.get("toolCall") or {}
    name = tool.get("name") or data.get("tool_name")
    if name in {"apply_patch", "write_file", "edit_file"}:
        return "edit", set()
    args = tool.get("args") or data.get("tool_input") or {}
    if not isinstance(args, dict):
        return "ignore", set()
    if name == "read_file":
        path = args.get("Path") or args.get("path") or ""
        match = _FILE.search(path)
        return ("start", {match[1].lower()}) if match else ("ignore", set())
    if name not in {"Bash", "run_command", "exec_command"}:
        return "ignore", set()

    command = args.get("CommandLine") or args.get("command") or args.get("cmd") or ""
    skills = set()
    reader = False
    start = True
    for word in _TOKENS.findall(command):
        if word in {";", "&", "|", "\n", "(", ")"}:
            start = True
            continue
        word = word.strip("'\"")
        if start:
            reader = word.lower() in {"get-content", "gc", "cat", "type", "more", "head", "tail", "sed", "less"}
            start = False
        elif reader:
            for path in word.split(","):
                if match := _FILE.search(path.strip("'\"")):
                    skills.add(match[1].lower())
    return ("start" if skills else "ignore"), skills


def decode(data: dict) -> tuple[str, str, set[str], str]:
    session = data.get("session_id") or data.get("conversationId") or ""
    event = data.get("hook_event_name") or data.get("hookEventName")
    message = data.get("last_assistant_message") or ""
    if data.get("rootConversationId") not in (None, "", session):
        return "ignore", session, set(), ""
    if event == "UserPromptSubmit" or (event == "PreInvocation" and data.get("invocationNum", 0) == 0):
        skills = _requested(data.get("prompt") or data.get("lastUserInput") or "")
        if skills:
            return "start", session, skills, ""
    elif event == "PreToolUse":
        action, skills = _tool_action(data)
        return action, session, skills, ""
    elif event == "Stop":
        if not data.get("error") and data.get("terminationReason") not in {"USER_CANCELED", "ERROR"}:
            return "stop", session, set(), message
    elif event == "SubagentStop" and data.get("agent_type") == "reviewer":
        if data.get("agent_id") and message.strip() and not data.get("error"):
            return "reviewer", session, set(), ""
    return "ignore", session, set(), ""


def reject(data, reason):
    if data.get("hookEventName") == "PreInvocation":
        return {"terminationBehavior": "terminate", "injectSteps": [{"errorMessage": {"userMessage": reason}}]}
    if data.get("hookEventName") == "PreToolUse":
        return {"decision": "deny", "reason": reason}
    return {"decision": "block", "reason": reason}


def reply(data: dict, reason: str) -> dict:
    if not reason:
        return {}
    action = decode(data)[0]
    if action == "start" or data.get("hook_event_name") == "UserPromptSubmit" or data.get("hookEventName") == "PreInvocation":
        if "hook_event_name" in data:
            return {"hookSpecificOutput": {"hookEventName": data["hook_event_name"], "additionalContext": reason}}
        if data.get("hookEventName") == "PreInvocation":
            return {"injectSteps": [{"systemMessage": {"systemMessage": reason}}]}
        return {"reason": reason}
    if action not in {"stop", "edit"}:
        return {}
    if action == "stop" and data.get("stop_hook_active"):
        return {"continue": False, "stopReason": reason, "systemMessage": "【未交付】" + reason}
    decision = "block" if "hook_event_name" in data else ("continue" if action == "stop" else "deny")
    return {"decision": decision, "reason": reason}


def command(judge, action):
    python = Path(sys.executable).as_posix()
    path = judge.as_posix()
    if any(c in python + path for c in '"$`%\r\n'):
        raise ValueError("无法安全引用解释器或脚本路径")
    if re.search(r"[^A-Za-z0-9:/_.-]", python):
        python = f'"{python}"'
    return f'{python} -I -B "{path}" {action}'


def config(command: str, client: str) -> dict:
    handler = {"type": "command", "command": command, "timeout": 60}
    group = {"hooks": [handler]}
    if client == "codex":
        return {"hooks": {
            "UserPromptSubmit": [group],
            "PreToolUse": [{"matcher": "^(Bash|exec_command|read_file|apply_patch)$", **group}],
            "SubagentStop": [{"matcher": "^reviewer$", **group}],
            "Stop": [group],
        }}
    if client == "agy":
        return {"delivery": {
            "PreInvocation": [handler],
            "PreToolUse": [{"matcher": "run_command|read_file|write_file|edit_file", **group}],
            "Stop": [handler],
        }}
    raise ValueError(f"unknown hook client: {client}")
