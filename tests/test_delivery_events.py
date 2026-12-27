"""Native payload samples. No client configuration is installed during tests."""
import importlib.util
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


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
        for prompt in ("请独立评审这个项目", "帮我做一次独立代码评审", "独立评审已暂存的改动",
                       "请对这个项目做一次独立评审"):
            self.assertEqual(events.decode(codex("UserPromptSubmit", prompt=prompt))[2], {"0-review"})
            self.assertEqual(events.decode(agy("PreInvocation", lastUserInput=prompt))[2], {"0-review"})
        for prompt in ("为什么 0-optimize 漏查", "不要执行 0-review", "怎么用 $me-ui", "/me-ui-test", "这里提到 me-docs",
                       "请不要调用 $0-review", "请讨论一下 $0-review", "独立评审是什么", "不要独立评审",
                       "请对这个项目不要做独立评审", "对比普通评审和独立评审",
                       "帮我做个代码评审", "请解释独立评审的用法", "修改 $0-review 的说明", "对比 $me-docs 和 $me-ui 的入口"):
            self.assertEqual(events.decode(codex("UserPromptSubmit", prompt=prompt))[0], "ignore")

    def test_call_list_ends_before_later_mentions(self):
        prompt = "请用 $0-optimize 只诊断，不要调用 $0-review"
        self.assertEqual(events.decode(codex("UserPromptSubmit", prompt=prompt))[2], {"0-optimize"})
        self.assertTrue(events.restrictions(prompt)["readonly"])
        prompt = "[$me-ui](path)、$me-docs 和 /me-tools，修改 $0-review 的说明"
        self.assertEqual(events.decode(agy("PreInvocation", lastUserInput=prompt))[2],
                         {"me-ui", "me-docs", "me-tools"})

    def test_task_restrictions(self):
        self.assertFalse(events.restrictions("用 me-ui 给订单加入只读字段")["readonly"])
        for prompt in ("$me-docs 只读", "用 me-ui 只读检查页面"):
            self.assertTrue(events.restrictions(prompt)["readonly"], prompt)
        for prompt in ("请用 me-docs 修改说明，不要 git commit", "用 me-docs 改文档，这次不准提交",
                       "先别提交", "暂不提交代码"):
            self.assertTrue(events.restrictions(prompt)["no_commit"], prompt)
        self.assertFalse(events.restrictions("用 me-docs 修改 git commit 说明")["no_commit"])

    def test_observed_read_and_false_positives(self):
        home = Path(self.enterContext(TemporaryDirectory(prefix="skill home ")))
        self.enterContext(patch.object(Path, "home", return_value=home))
        ui = home / ".codex/skills/me-ui/SKILL.md"
        docs = home / ".gemini/config/skills/me-docs/SKILL.md"
        source = home / "project/skills/me-docs/SKILL.md"
        manual = home / ".codex/skills/0-review/SKILL.md"
        for entry in (ui, docs, source, manual):
            entry.parent.mkdir(parents=True)
            entry.touch()
        cmd = f"""Get-Content -LiteralPath '{ui}'; cat skills/me-docs/SKILL.md; cat "{ui}" """
        read_both = bash(cmd) | {"cwd": str(home / ".gemini/config")}
        self.assertEqual(events.decode(read_both)[2], {"me-ui", "me-docs"})
        context = events.reply(read_both, "check")
        self.assertEqual(context, {"hookSpecificOutput": {"hookEventName": "PreToolUse", "additionalContext": "check"}})
        read = agy("PreToolUse", toolCall={"name": "read_file", "args": {"Path": str(docs)}})
        self.assertEqual(events.decode(read)[2], {"me-docs"})
        self.assertNotIn("decision", events.reply(read, "check"))
        for other in (source, manual, ROOT / "skills/0-optimize/SKILL.md", home / ".codex/skills/me-tools/SKILL.md"):
            self.assertEqual(events.decode(bash(f'cat "{other}"'))[0], "ignore")
            read["toolCall"]["args"]["Path"] = str(other)
            self.assertEqual(events.decode(read)[0], "ignore")
        self.assertEqual(events.decode(bash(cmd) | {"cwd": str(home / "project")})[2], {"me-ui"})
        self.assertEqual(events.decode(bash('Get-Content "$HOME/.codex/skills/me-ui/SKILL.md"'))[2], {"me-ui"})
        for cmd in ('echo "git commit"', "git log --grep commit", "git -c a=push status", "git show skills/me-ui/SKILL.md",
                    "cat skills/not-me-ui/SKILL.md", "cat skills/me-ui/SKILL.md.bak"):
            self.assertEqual(events.decode(bash(cmd))[0], "ignore", cmd)

    def test_shared_install_resolves_both_paths(self):
        home = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch.object(Path, "home", return_value=home))
        shared = home / "cc switch/skills/me-tools"
        shared.mkdir(parents=True)
        (shared / "SKILL.md").touch()
        alias = home / ".codex/skills/me-tools"
        alias.parent.mkdir(parents=True)
        alias.symlink_to(shared, target_is_directory=True)
        for folder in (shared, alias):
            read = codex("PreToolUse", tool_name="exec_command", tool_input={"cmd": f'cat "{folder}/SKILL.md"'})
            self.assertEqual(events.decode(read)[2], {"me-tools"})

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
