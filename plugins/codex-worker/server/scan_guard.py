"""Honor explicit requests not to delegate a Neon turn."""
import json
import re
import sys

NO_DELEGATION = re.compile(r"(?:不要|不许|不用|别|禁止)\s*(?:再|额外)?\s*(?:用|开|启用|派|调用)?\s*(?:委派|派单|子代理|agent|codex)", re.I)


def user_text(raw):
    match = re.search(r"<USER_REQUEST>(.*?)</USER_REQUEST>", raw, re.S)
    return (match[1] if match else raw).strip()


def is_dispatch(call):
    args = call.get("args", {})
    if call.get("name") != "call_mcp_tool" or str(args.get("ToolName", "")).strip('"') not in ("codex_run_task", "codex_run_batch"):
        return False
    return "codex-worker" in str(args.get("ServerName", ""))


def gate(payload):
    call = payload.get("toolCall", {})
    if "neon" not in str(payload.get("modelName", "")).lower():
        return False
    request = user_text(payload.get("lastUserInput", ""))
    if is_dispatch(call) and NO_DELEGATION.search(request):
        return "本轮已指定主会话直办。"
    return False


if __name__ == "__main__":
    try:
        blocked = gate(json.load(sys.stdin.buffer))
    except (ValueError, OSError, KeyError, TypeError, AttributeError):
        blocked = False
    print(json.dumps({"decision": "deny", "reason": blocked} if blocked else {"decision": "allow"}))
