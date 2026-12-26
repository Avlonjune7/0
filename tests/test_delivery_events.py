"""Native payload samples. No client configuration is installed during tests."""
import importlib.util
from pathlib import Path
import runpy
import unittest


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("events", ROOT / "skills/me-tools/scripts/delivery/events.py")
events = importlib.util.module_from_spec(spec)
spec.loader.exec_module(events)


def codex(event, **payload):
    return dict(hook_event_name=event, session_id="session", **payload)


def agy(event, **payload):
    return dict(hookEventName=event, conversationId="conversation", **payload)


def bash(command):
    return codex("PreToolUse", tool_name="Bash", tool_input={"command": command})


class DeliveryEvents(unittest.TestCase):
    def test_explicit_requests_cover_catalog_and_do_not_rearm_on_inference(self):
        catalog = runpy.run_path(str(ROOT / "scripts/skill_catalog.py"))["SKILLS"]
        self.assertEqual(events.SKILLS, set(catalog))
        for skill in catalog:
            for prompt in (f"请读取并执行 {skill} 技能", "[$" + skill + "](path)", "$" + skill + " 诊断", skill):
                start = codex("UserPromptSubmit", prompt=prompt)
                self.assertEqual(events.decode(start), ("start", "session", {skill}, ""))
                self.assertEqual(events.reply(start, "check")["hookSpecificOutput"]["additionalContext"], "check")
            ag = agy("PreInvocation", invocationNum=0, lastUserInput=f"/{skill}")
            self.assertEqual(events.decode(ag), ("start", "conversation", {skill}, ""))
            self.assertIn("injectSteps", events.reply(ag, "check"))
            ag["invocationNum"] = 1
            self.assertEqual(events.decode(ag)[0], "ignore")
        combined = codex("UserPromptSubmit", prompt="使用 me-docs 和 $me-ui")
        self.assertEqual(events.decode(combined)[2], {"me-docs", "me-ui"})
        for prompt in ("为什么 0-optimize 漏查", "不要执行 0-review", "怎么用 $me-ui", "/me-ui-test", "这里提到 me-docs"):
            self.assertEqual(events.decode(codex("UserPromptSubmit", prompt=prompt))[0], "ignore")

    def test_observed_read_and_false_positives(self):
        cmd = r"""Get-Content -LiteralPath 'D:\dir with space\skills\me-ui\SKILL.md'; cat skills/me-docs/SKILL.md"""
        self.assertEqual(events.decode(bash(cmd))[2], {"me-ui", "me-docs"})
        context = events.reply(bash(cmd), "check")
        self.assertEqual(context, {"hookSpecificOutput": {"hookEventName": "PreToolUse", "additionalContext": "check"}})
        read = agy("PreToolUse", toolCall={"name": "read_file", "args": {"Path": "/skills/0-review/SKILL.md"}})
        self.assertEqual(events.decode(read)[2], {"0-review"})
        self.assertNotIn("decision", events.reply(read, "check"))
        for cmd in ('echo "git commit"', "git log --grep commit", "git -c a=push status", "git show skills/me-ui/SKILL.md",
                    "cat skills/not-me-ui/SKILL.md", "cat skills/me-ui/SKILL.md.bak"):
            self.assertEqual(events.decode(bash(cmd))[0], "ignore", cmd)

    def test_no_git_command_filter(self):
        for cmd in ("git push", "git commit -m msg", "git clean -fd", "git reset --hard"):
            for data in (bash(cmd), agy("PreToolUse", toolCall={"name": "run_command", "args": {"CommandLine": cmd}})):
                self.assertEqual(events.decode(data)[0], "ignore")
                self.assertEqual(events.reply(data, "anything"), {})
        write = agy("PreToolUse", toolCall={"name": "write_file"})
        self.assertEqual(events.reply(write, "read only")["decision"], "deny")

    def test_stop_and_reviewer(self):
        stop = codex("Stop", last_assistant_message="done")
        self.assertEqual(events.decode(stop), ("stop", "session", set(), "done"))
        self.assertEqual(events.reply(stop, "fail")["decision"], "block")
        self.assertEqual(events.reply(agy("Stop", fullyIdle=True), "fail")["decision"], "continue")
        self.assertEqual(events.reply(agy("Stop", terminationReason="USER_CANCELED"), "fail"), {})
        agent = codex("SubagentStop", agent_type="reviewer", agent_id="agent", last_assistant_message="findings")
        self.assertEqual(events.decode(agent)[0], "reviewer")
        for change in ({"agent_type": "worker"}, {"last_assistant_message": ""}, {"error": "interrupt"}):
            self.assertEqual(events.decode(agent | change)[0], "ignore")

    def test_native_handler_shapes(self):
        cmd = "python -B judge.py hook"
        cod = events.config(cmd, "codex")["hooks"]
        self.assertEqual(cod["SubagentStop"][0]["matcher"], "^reviewer$")
        self.assertEqual(cod["UserPromptSubmit"][0]["hooks"][0]["command"], cmd)
        ag = events.config(cmd, "agy")["delivery"]
        self.assertEqual(ag["PreToolUse"][0]["hooks"][0]["command"], cmd)
        self.assertEqual(ag["Stop"][0]["command"], cmd)
        self.assertEqual(ag["PreInvocation"][0]["command"], cmd)
        with self.assertRaises(ValueError):
            events.config(cmd, "unknown")
