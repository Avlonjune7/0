"""Exercise real Git hooks and native event payloads, without touching the operator's settings."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import zipfile


JUDGE = Path(__file__).resolve().parents[1] / "skills/me-tools/scripts/judge.py"


class DeliveryGateTest(unittest.TestCase):
    def setUp(self):
        home = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.env = dict(os.environ, USERPROFILE=str(home), HOME=str(home), PYTHONUTF8="1",
                        GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
        self.root = home / "my project"
        self.root.mkdir()
        self.git("init", "-q")
        self.git("config", "user.name", "Example")
        self.git("config", "user.email", "test@example.invalid")
        self.write("engine.py", "LIMIT = 1")
        self.write("README.md", "# Example")
        self.write("verify.py", "from engine import LIMIT\nassert LIMIT > 0")
        self.write(".gitignore", "*.zip\n")
        self.git("add", ".")
        self.git("commit", "-qm", "initial")
        self.head = self.git("rev-parse", "HEAD")
        self.verify = json.dumps([sys.executable, "-B", "verify.py"])

    def write(self, name, content):
        (self.root / name).write_text(content, encoding="utf-8")

    def invoke(self, *args, code=0, data=None):
        result = subprocess.run(args, env=self.env, cwd=self.root, capture_output=True,
                                encoding="utf-8", errors="replace", input=data)
        self.assertEqual(result.returncode, code, (args, result.stdout, result.stderr))
        return result.stdout.strip()

    def git(self, *args, **kwargs):
        return self.invoke("git", *args, **kwargs)

    def cli(self, *args, **kwargs):
        return self.invoke(sys.executable, "-B", JUDGE, *args, **kwargs)

    def hook(self, name, **kwargs):
        data = dict(hook_event_name=name, cwd=str(self.root), session_id="test", **kwargs)
        return json.loads(self.cli("hook", data=json.dumps(data)))

    def commit(self, code=1):
        self.git("commit", "--no-verify", "-qm", "test", code=code)
        if code:
            self.assertEqual(self.git("rev-parse", "HEAD"), self.head)

    def enable(self, *args):
        self.cli("enable", "--verify", self.verify, *args)

    def test_git_refuses_skip_failure_stale_and_wrong_index(self):
        self.enable()
        self.write("engine.py", "LIMIT = 99")
        self.git("add", "engine.py")
        self.commit()
        self.git("restore", "--source=HEAD", "--staged", "--worktree", "engine.py")
        self.cli("begin", "me-tools")
        self.write("engine.py", "LIMIT = 0")
        self.git("add", "engine.py")
        self.commit()
        self.cli("check", code=1)
        self.commit()
        self.write("engine.py", "LIMIT = 2")
        self.cli("check", code=1)
        self.commit()
        self.git("add", "engine.py")
        self.cli("check")
        self.write("README.md", "drift")
        self.commit()
        self.git("add", "README.md")
        self.commit()
        self.cli("check")
        self.commit(0)
        self.cli("status")
        self.cli("finish")
        self.cli("disable")
        self.assertFalse((self.root / ".git/hooks/prepare-commit-msg").exists())

    def test_explicit_optimization_cannot_skip_docs_or_benchmark(self):
        self.enable("--benchmark", self.verify)
        self.hook("UserPromptSubmit", prompt="请读取并执行 0-optimize 技能")
        self.assertEqual(json.loads(self.cli("status", code=1).splitlines()[-1])["next"], "baseline")
        self.assertEqual(self.hook("Stop", last_assistant_message="做完了")["decision"], "block")
        self.cli("check", code=1)
        self.assertEqual(json.loads(self.cli("baseline").splitlines()[-1])["next"], "check")
        self.write("engine.py", "LIMIT = 2")
        self.cli("baseline", code=1)
        self.write("guide.md", "请先核实安装包的版本，然后备份已有的数据文件。")
        self.write("README.md", (self.root / "guide.md").read_text(encoding="utf-8"))
        self.git("add", ".")
        review = json.loads(self.cli("check", code=2).splitlines()[-1])
        self.assertTrue(any("文档" in item for item in review["review"]))
        self.commit()
        self.hook("UserPromptSubmit", prompt="确认保留 0000")
        self.commit()
        self.write("guide.md", "[安装说明](README.md)")
        self.git("add", "guide.md")
        self.cli("check")
        self.commit(0)
        self.assertEqual(self.hook("Stop", last_assistant_message="完成"), {})

    def test_readonly_and_reviewer(self):
        (self.root / "lib").mkdir()
        self.write("lib/sub.py", "B = 1")
        self.git("add", ".")
        self.git("commit", "-qm", "module")
        self.enable()
        self.hook("UserPromptSubmit", prompt="$0-review")
        self.cli("check", code=1)
        self.hook("SubagentStop", agent_id="a", agent_type="reviewer", last_assistant_message="engine.py:1")
        self.cli("check", code=1)
        self.hook("SubagentStop", agent_id="b", agent_type="reviewer", last_assistant_message="lib/sub.py:1")
        self.cli("check")
        self.assertEqual(self.hook("Stop"), {})
        self.hook("UserPromptSubmit", prompt="$0-learn")
        self.assertEqual(self.hook("PreToolUse", tool_name="apply_patch")["decision"], "block")
        self.assertEqual(self.hook("PreToolUse", tool_name="Bash", tool_input={"command": "git push"}), {})
        self.cli("check")
        self.write("engine.py", "LIMIT = 3")
        self.cli("check", code=1)
        self.assertEqual(self.hook("Stop")["decision"], "block")
        self.assertEqual(self.hook("Stop", last_assistant_message="【未交付】现场有变化"), {})
        self.cli("status", code=1)

    def test_stale_zip_and_failed_recheck_revoke_pass(self):
        self.enable("--archive", "dist.zip")
        self.cli("begin", "me-tools")
        self.cli("check", code=1)
        with zipfile.ZipFile(self.root / "dist.zip", "w") as archive:
            archive.writestr("app", b"app")
        self.cli("check")
        self.write("dist.zip", "invalid")
        self.cli("status", code=1)
        self.cli("check", code=1)
        self.cli("finish", code=1)

    def test_combined_checks_and_user_decision_bound_to_version(self):
        self.enable("--browser", self.verify)
        self.hook("UserPromptSubmit", prompt="$me-docs")
        self.write("README.md", "[bad](unknown.md)")
        self.cli("check", code=1)
        self.write("README.md", "# Example")
        self.cli("check")
        self.hook("PreToolUse", tool_name="Bash", tool_input={"command": "cat skills/me-ui/SKILL.md"})
        self.cli("status", code=1)
        result = json.loads(self.cli("check", code=2))
        self.assertEqual(result["runs"]["browser"]["exit"], 0)
        self.write("engine.py", "LIMIT = 4")
        self.hook("UserPromptSubmit", prompt=result["decision"])
        self.cli("status", code=2)
        result = json.loads(self.cli("check", code=2))
        self.hook("UserPromptSubmit", prompt=result["decision"])
        self.cli("status")

    def test_existing_hook_preserved(self):
        hook = self.root / ".git/hooks/prepare-commit-msg"
        hook.write_bytes(b"existing")
        self.cli("enable", "--verify", self.verify, code=1)
        self.assertEqual(hook.read_bytes(), b"existing")

    def test_late_skill_registration_cannot_leave_a_weaker_pass(self):
        self.enable()
        self.cli("begin", "me-tools")
        self.write("engine.py", "LIMIT = 2")
        self.git("add", "engine.py")
        self.cli("check")
        self.cli("begin", "0-optimize", code=1)
        self.commit()
        self.cli("check", code=1)
        self.assertIn("0-optimize", self.cli("status", code=1))

    def test_native_task_requires_stop_after_check(self):
        self.enable()
        self.hook("UserPromptSubmit", prompt="$me-docs")
        self.cli("check")
        self.cli("finish", code=1)
        self.write("README.md", "drift")
        self.assertEqual(self.hook("Stop")["decision"], "block")
        self.cli("check")
        self.assertEqual(self.hook("Stop"), {})

    def test_readonly_never_executes_project_commands(self):
        self.enable("--benchmark", self.verify)
        self.write("verify.py", "raise SystemExit(7)")
        task = json.loads(self.cli("begin", "0-optimize", "--readonly"))
        self.assertEqual(task["next"], "check")
        self.cli("baseline", code=1)
        self.assertEqual(json.loads(self.cli("check"))["runs"], {})
        self.cli("finish")

    def test_missing_new_file_and_obsolete_usage(self):
        self.write("cli.py", 'option = "--out"')
        self.write("README.md", "run --out")
        self.git("add", ".")
        self.git("commit", "-qm", "CLI")
        self.enable()
        self.cli("begin", "me-docs")
        self.write("forgotten.md", "[bad](none.md)")
        self.cli("check", code=1)
        (self.root / "forgotten.md").unlink()
        self.write("cli.py", 'option = "--dest"')
        self.assertIn("--out", self.cli("check", code=2))
        self.write("README.md", "run --dest")
        self.cli("check")

    def test_fixed_facts_apply_even_without_declaring_docs(self):
        self.enable("--expect", "README.md", "tool export", "--forbid", "README.md", "tool legacy")
        self.cli("begin")
        self.assertIn("expect", self.cli("check", code=1))
        self.write("README.md", "tool export and tool legacy")
        self.assertIn("forbid", self.cli("check", code=1))
        self.write("README.md", "tool export")
        self.cli("check")

    def test_design_only_requires_recognized_tokens_but_not_a_browser(self):
        self.enable()
        self.cli("begin", "me-ui")
        self.write("DESIGN.md", "# Empty")
        self.git("add", "DESIGN.md")
        self.assertIn("Token", self.cli("check", code=2))
        template = JUDGE.parents[2] / "me-ui/assets/design-template.md"
        self.write("DESIGN.md", template.read_text(encoding="utf-8"))
        self.git("add", "DESIGN.md")
        self.cli("check")
        self.write("App.tsx", "export const App = () => <div />")
        self.git("add", ".")
        self.assertIn("browser", self.cli("check", code=1))

    def test_agy_readonly_blocks_edits_and_requests_continuation_once(self):
        self.enable()

        def send(event, **kwargs):
            data = dict(hookEventName=event, cwd=str(self.root), conversationId="agy", **kwargs)
            return json.loads(self.cli("hook", data=json.dumps(data)))

        send("PreInvocation", invocationNum=0, lastUserInput="/0-learn")
        self.assertEqual(send("PreToolUse", toolCall={"name": "edit_file"})["decision"], "deny")
        self.assertEqual(send("Stop")["decision"], "continue")
        self.assertEqual(send("Stop", continuationActive=True), {})
        self.cli("check")
        self.assertEqual(send("Stop"), {})
