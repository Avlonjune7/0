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
        data = dict(hook_event_name=name, cwd=str(self.root), session_id="test") | kwargs
        return json.loads(self.cli("hook", data=json.dumps(data)))

    def commit(self, code=1):
        self.git("commit", "--no-verify", "-qm", "test", code=code)
        if code:
            self.assertEqual(self.git("rev-parse", "HEAD"), self.head)

    def enable(self, *args):
        self.cli("enable", "--verify", self.verify, *args)

    def test_only_commit_preserves_unrelated_staging_and_worktree(self):
        self.enable()
        self.write("README.md", "staged")
        self.git("add", "README.md")
        self.write("README.md", "newer")
        original = self.git("ls-files", "--stage", "README.md")
        self.cli("begin", "me-tools")
        self.write("engine.py", "LIMIT = 2")
        self.git("add", "engine.py")
        self.cli("check")
        self.commit()
        self.git("commit", "--only", "-qm", "wrong", "--", "README.md", "engine.py", code=1)
        self.assertEqual(self.git("rev-parse", "HEAD"), self.head)
        self.git("commit", "--only", "-qm", "right", "--", "engine.py")
        self.assertEqual(self.git("diff", "--name-only", self.head, "HEAD"), "engine.py")
        self.assertEqual(self.git("ls-files", "--stage", "README.md"), original)
        self.assertEqual((self.root / "README.md").read_text(), "newer")
        self.cli("status")
        self.git("add", "README.md")
        self.cli("status", code=1)
        self.write("README.md", "staged")
        self.git("add", "README.md")
        self.write("README.md", "newer")
        self.cli("finish")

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
        self.assertTrue(any("文档" in item for item in review["review"].values()))
        self.commit()
        self.hook("UserPromptSubmit", prompt="确认保留 0000")
        self.commit()
        self.write("guide.md", "[安装说明](README.md)")
        self.git("add", "guide.md")
        self.cli("check")
        self.commit(0)
        self.assertEqual(self.hook("Stop", last_assistant_message="完成"), {})

    def test_review_paths_bind_before_reports_and_require_each_file(self):
        self.hook("UserPromptSubmit", prompt="请对这个项目做一次独立评审")
        self.cli("begin", "--review-scope", "engine.py", "--review-scope", "README.md")
        self.hook("SubagentStop", agent_id="a", agent_type="reviewer", last_assistant_message="engine.py:1")
        result = json.loads(self.cli("check", code=1))
        self.assertEqual(result["review_evidence"]["referenced"], 1)
        self.assertIn("README.md", str(result["fail"]))
        self.cli("begin", "--review-scope", "engine.py", code=1)
        self.cli("begin", "--review-scope", "engine.py", "--review-scope", "README.md")
        self.hook("SubagentStop", agent_id="b", agent_type="reviewer", last_assistant_message="README.md:1")
        self.assertEqual(json.loads(self.cli("check"))["review_evidence"]["referenced"], 2)

    def test_review_staged_empty_then_deleted(self):
        self.hook("UserPromptSubmit", prompt="$0-review 只审已暂存")
        self.assertIn("没有可独评", self.cli("check", code=1))
        self.hook("UserPromptSubmit", prompt="取消门禁任务")
        self.git("rm", "engine.py")
        self.hook("UserPromptSubmit", prompt="$0-review")
        self.cli("begin", "--review-staged")
        self.hook("SubagentStop", agent_id="a", agent_type="reviewer", last_assistant_message="engine.py 已删除")
        self.assertEqual(json.loads(self.cli("check"))["review_evidence"]["files"], 1)

    def test_agy_reports_missing_review_event(self):
        data = dict(hookEventName="PreInvocation", conversationId="test", cwd=str(self.root), lastUserInput="/0-review")
        self.assertIn("Antigravity", self.cli("hook", data=json.dumps(data)))
        self.assertIn("Antigravity", self.cli("check", code=1))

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
        report = json.loads(self.cli("check"))
        self.assertEqual(report["review_evidence"], {"target": "tracked", "files": 5, "referenced": 2})
        self.assertIn("2/5", str(report["notices"]))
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
        self.hook("PreToolUse", tool_name="Bash", tool_input={"command": f'cat "{JUDGE.parents[2]}/me-ui/SKILL.md"'})
        self.cli("status", code=1)
        result = json.loads(self.cli("check", code=2))
        self.assertEqual(result["runs"], {})
        key, = result["review"]
        self.write("engine.py", "LIMIT = 4")
        self.hook("UserPromptSubmit", prompt=f"确认保留 {key} 非 TSX 项目")
        self.cli("status", code=2)
        result = json.loads(self.cli("check", code=2))
        current, = result["review"]
        self.assertNotEqual(key, current)
        self.hook("UserPromptSubmit", prompt=f"确认保留 {current} 非 TSX 项目")
        self.cli("status", code=1)
        result = json.loads(self.cli("check"))
        self.assertEqual(result["runs"]["browser"]["exit"], 0)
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

    def test_preflight_does_not_run_commands_or_grant_delivery(self):
        self.write("verify.py", "print('expensive')")
        self.enable()
        self.cli("begin", "me-tools", "--scope", "engine.py")
        self.write("engine.py", "LIMIT = 2")
        self.git("add", "engine.py")
        self.assertEqual(json.loads(self.cli("scan"))["result"], "READY")
        self.cli("finish", code=1)
        self.commit()
        self.write("README.md", "unrelated")
        report = json.loads(self.cli("check", code=1))
        self.assertIn("超出写入范围", str(report["fail"]))
        self.assertFalse(report["runs"])
        self.cli("begin", "--scope", "README.md", code=1)
        self.cli("begin")
        self.cli("check", code=1)
        self.write("README.md", "# Example")
        self.assertIn("expensive", self.cli("check"))
        self.commit(0)

    def test_no_commit_survives_reregistration_and_is_inherited_on_skill_read(self):
        self.enable()
        self.hook("UserPromptSubmit", prompt="检查用法，不要提交。")
        self.hook("PreToolUse", tool_name="Bash", tool_input={"command": f'cat "{JUDGE.parents[2]}/me-docs/SKILL.md"'})
        self.assertTrue(json.loads(self.cli("begin"))["no_commit"])
        self.write("engine.py", "LIMIT = 2")
        self.git("add", ".")
        self.cli("check")
        self.commit()
        self.assertEqual(self.hook("Stop"), {})
        self.hook("UserPromptSubmit", prompt="$me-docs")
        self.cli("check")
        self.hook("UserPromptSubmit", prompt="先别提交")
        self.cli("status", code=1)
        self.cli("check")
        self.commit()
        self.assertEqual(self.hook("Stop"), {})
        self.cli("begin", "--no-commit")
        self.cli("check")
        self.commit()
        self.cli("finish")

    def test_missing_or_different_run_refuses_commit_and_stop(self):
        self.enable("--benchmark", self.verify)
        self.hook("UserPromptSubmit", prompt="$0-optimize")
        self.cli("baseline")
        self.write("engine.py", "LIMIT = 3")
        self.git("add", ".")
        self.cli("check")
        path = Path(self.cli("status").splitlines()[0])
        original = path.read_bytes()
        for change in ("missing", "extra", "different", "failed", "baseline"):
            with self.subTest(change=change):
                task = json.loads(original)
                runs = task["runs"]
                if change == "missing":
                    del runs["verify"]
                elif change == "extra":
                    runs["other"] = runs["verify"]
                elif change == "different":
                    runs["benchmark"]["argv"] = ["echo", "pass"]
                elif change == "failed":
                    runs["verify"]["exit"] = 1
                else:
                    del task["benchmark"]
                path.write_text(json.dumps(task), encoding="utf-8")
                self.commit()
                self.assertEqual(self.hook("Stop")["decision"], "block")
        path.write_bytes(original)
        self.commit(0)
        self.assertEqual(self.hook("Stop"), {})

    def test_each_exception_requires_reason_fresh_inputs_and_recheck(self):
        self.enable()
        self.hook("UserPromptSubmit", prompt="$me-docs")
        text = "请先核实安装包的版本，然后备份已有的数据文件。"
        self.write("README.md", text)
        self.write("copy.md", text)
        self.write("a.md", "请把旧机器上的配置与元数据备份到安全位置，然后重启。")
        self.write("b.md", (self.root / "a.md").read_text(encoding="utf-8"))
        self.git("add", ".")
        issues = json.loads(self.cli("check", code=2))["review"]
        first, = (key for key, msg in issues.items() if "README.md" in msg)
        second, = issues.keys() - {first}
        for prompt in (f"确认保留 {first}", f"确认保留 {first},0000000000000000 不能部分生效"):
            self.hook("UserPromptSubmit", prompt=prompt)
            self.assertEqual(json.loads(self.cli("status", code=2).splitlines()[-1])["review"], issues)
        self.hook("UserPromptSubmit", prompt=f"确认保留 {first} 离线使用")
        self.commit()
        self.write("engine.py", "LIMIT = 4")
        self.git("add", ".")
        result = json.loads(self.cli("check", code=2))
        self.assertEqual(list(result["review"]), [second])
        self.assertEqual(result["accepted"], [first])
        self.write("copy.md", "# 新版\n" + text)
        self.git("add", ".")
        issues = json.loads(self.cli("check", code=2))["review"]
        self.assertEqual(len(issues), 2)
        self.assertNotIn(first, issues)
        self.hook("UserPromptSubmit", prompt=f"确认保留 {','.join(issues)} 独立离线手册")
        self.commit()
        self.assertEqual(self.hook("Stop")["decision"], "block")
        self.cli("check")
        self.commit(0)
        self.assertEqual(self.hook("Stop"), {})

    def test_docs_registration_cannot_substitute_for_optimization_baseline(self):
        self.enable("--benchmark", self.verify)
        self.cli("begin", "me-docs")
        self.cli("begin", "0-optimize")
        self.cli("baseline")
        self.cli("check")
        self.cli("finish")
        self.cli("begin", "me-docs")
        self.write("engine.py", "LIMIT = 22")
        self.cli("begin", "0-optimize", code=1)
        self.cli("check", code=1)

    def test_agent_review_is_atomic_scoped_and_requires_a_fresh_verdict(self):
        self.hook("UserPromptSubmit", prompt="$me-docs")
        for suffix in ("one", "two"):
            text = ("请先核实安装包的版本，然后备份已有的数据文件。" if suffix == "one"
                    else "请把旧机器上的配置与元数据备份到安全位置，然后重启。")
            for copy in ("a", "b"):
                self.write(f"{suffix}-{copy}.md", text)
        self.git("add", ".")
        issues = json.loads(self.cli("check", code=2))["review"]
        first, second = issues
        batch = f"{first},{second} 两组手册均须随对应安装包离线交付"
        self.env["CODEX_THREAD_ID"] = "other"
        self.cli("keep", data=batch, code=1)
        self.env["CODEX_THREAD_ID"] = "test"
        for invalid in ("", "* 全部保留", first, f"{first} 有依据\n{second}  ",
                        f"{first} 有依据\n{first} 重复", f"{first},0000000000000000 过期"):
            self.cli("keep", data=invalid, code=1)
        self.assertEqual(json.loads(self.cli("status", code=2).splitlines()[-1])["review"], issues)
        result = json.loads(self.cli("keep", data=f"{first} 需要离线说明", code=2))
        self.assertEqual((result["result"], result["remaining"]), ("REVIEW", 1))
        self.assertEqual(self.hook("Stop")["decision"], "block")
        self.write("engine.py", "LIMIT = 3")
        self.cli("keep", data=f"{second} 需独立使用", code=1)
        self.git("add", ".")
        result = json.loads(self.cli("check", code=2))
        self.assertEqual(list(result["review"]), [second])
        self.assertEqual(result["accepted"], [first])
        result = json.loads(self.cli("keep", data=f"{second} 需独立使用"))
        self.assertEqual(result["result"], "PENDING")
        self.cli("auto-commit", code=1)
        self.assertEqual(self.hook("Stop")["decision"], "block")
        self.assertEqual(json.loads(self.cli("check"))["runs"]["verify"]["exit"], 0)
        self.assertEqual(self.hook("Stop"), {})

    def test_agent_keep_uses_original_hook_context_and_cannot_waive_failure(self):
        self.env.pop("CODEX_THREAD_ID", None)
        self.env.pop("AGY_CONVERSATION_ID", None)
        hint = self.hook("UserPromptSubmit", prompt="$0-optimize")["hookSpecificOutput"]["additionalContext"]
        context = hint.split("--context ")[1].split()[0]
        self.write("README.md", "[bad](missing.md)")
        failed = json.loads(self.cli("check", code=1))
        self.assertTrue(failed["fail"])
        key, = failed["review"]
        self.cli("keep", "--context", context, data=f"{key} 只优化结构", code=1)
        self.write("README.md", "# Example")
        key, = json.loads(self.cli("check", code=2))["review"]
        self.cli("keep", data=f"{key} 只优化结构", code=1)
        self.cli("keep", "--context", "wrong", data=f"{key} 只优化结构", code=1)
        self.cli("keep", "--context", context, data=f"{key} 只优化结构")
        self.cli("check")
        self.assertEqual(self.hook("Stop"), {})

    def test_combined_skills_record_shared_reasons_from_agy(self):
        self.env.pop("CODEX_THREAD_ID", None)
        self.env["AGY_CONVERSATION_ID"] = "example"
        self.cli("hook", data=json.dumps(dict(hookEventName="PreInvocation", conversationId="example",
                                              cwd=str(self.root), lastUserInput="/me-tools /me-docs")))
        for name in ("one.md", "two.md", "three.md"):
            self.write(name, "请先核实安装包的版本，然后备份已有的数据文件。")
        self.git("add", ".")
        result = json.loads(self.cli("check", code=2))
        self.assertEqual(set(result["skills"]), {"me-tools", "me-docs"})
        self.assertGreaterEqual(len(result["review"]), 2)
        reason = "每个安装包单独分发，离线时不能跨包引用"
        group = ",".join(result["review"])
        decision = json.loads(self.cli("keep", data=f"{group} {reason}"))
        self.assertEqual(decision["recorded"], len(result["review"]))
        self.assertEqual(decision["remaining"], 0)
        path = Path(self.cli("status", code=1).splitlines()[0])
        records = json.loads(path.read_text(encoding="utf-8"))["accepted"]
        self.assertEqual(set(records), set(result["review"]))
        for key, record in records.items():
            self.assertEqual(record, {"source": "agent", "reason": reason, "finding": result["review"][key]})
        self.cli("check")

    def test_rejected_scope_cannot_leave_previous_pass_active(self):
        self.enable()
        self.cli("begin", "me-tools")
        self.write("engine.py", "LIMIT = 2")
        self.git("add", ".")
        self.cli("check")
        self.cli("begin", "--scope", "../engine.py", code=1)
        self.commit()
        self.cli("check", code=1)
        self.cli("begin", "--scope", "engine.py")
        self.cli("check")
        self.commit(0)

    def test_old_task_and_other_session_cannot_authorize_current_finding(self):
        self.enable()
        self.hook("UserPromptSubmit", prompt="$0-optimize")
        old, = json.loads(self.cli("check", code=2))["review"]
        self.cli("cancel")
        self.hook("UserPromptSubmit", prompt="$0-optimize")
        new, = json.loads(self.cli("check", code=2))["review"]
        self.assertNotEqual(old, new)
        self.hook("UserPromptSubmit", prompt=f"确认保留 {old} 旧任务")
        self.cli("hook", data=json.dumps(dict(hook_event_name="UserPromptSubmit", session_id="other",
                                              cwd=str(self.root), prompt=f"确认保留 {new} 另一会话")))
        self.cli("check", code=2)
        self.hook("UserPromptSubmit", prompt=f"确认保留 {new} 仅核对结构")
        self.cli("check")
        self.assertEqual(self.hook("Stop"), {})

    def auto(self):
        self.env["GIT_CONFIG_GLOBAL"] = str(self.root.parent / "config")
        self.git("config", "--global", "hook.delivery-judge.command",
                 f'"{Path(sys.executable).as_posix()}" -I -B "{JUDGE.as_posix()}" auto-commit')
        self.git("config", "--global", "hook.delivery-judge.event", "prepare-commit-msg")

    def test_global_git_hook_leaves_normal_work_alone_but_checks_active_task(self):
        self.auto()
        for prompt in ("解释一下 $me-docs", "怎么用 $0-optimize", "普通改动", "$me-ui 是什么？"):
            self.assertEqual(self.hook("UserPromptSubmit", prompt=prompt), {})
            self.assertEqual(self.hook("Stop"), {})
        self.write("engine.py", "LIMIT = 2")
        self.git("add", ".")
        self.commit(0)
        self.head = self.git("rev-parse", "HEAD")
        result = self.hook("UserPromptSubmit", prompt="$me-docs")
        self.assertIn("verify.py", str(result))
        self.write("engine.py", "LIMIT = 3")
        self.git("add", ".")
        self.commit()
        self.cli("finish", code=1)
        self.cli("cancel", code=1)
        self.assertEqual(self.hook("Stop", last_assistant_message="done")["decision"], "block")
        self.cli("check")
        self.write("engine.py", "LIMIT = 4")
        self.git("add", ".")
        self.commit()
        self.cli("check")
        self.commit(0)
        self.assertEqual(self.hook("Stop"), {})
        self.cli("status", code=1)
        self.write("engine.py", "LIMIT = 5")
        self.git("add", ".")
        self.commit(0)

    def test_reading_workflow_source_is_inert_and_repeated_load_is_silent(self):
        self.auto()
        source = self.root / "skills/0-review/SKILL.md"
        source.parent.mkdir(parents=True)
        source.touch()
        self.assertEqual(self.hook("PreToolUse", tool_name="read_file", tool_input={"path": str(source)}), {})
        self.cli("status", code=1)
        installed = JUDGE.parents[1] / "SKILL.md"
        read = dict(tool_name="read_file", tool_input={"path": str(installed)})
        self.assertIn("verify.py", str(self.hook("PreToolUse", **read)))
        path = Path(self.cli("status", code=1).splitlines()[0])
        stamp = path.stat().st_mtime_ns
        self.assertEqual(self.hook("PreToolUse", **read), {})
        self.assertEqual(path.stat().st_mtime_ns, stamp)
        self.assertEqual(self.hook("Stop")["decision"], "block")
        self.cli("check")
        self.assertEqual(self.hook("Stop"), {})

    def test_same_session_can_deliver_verified_scope_only_after_fresh_checks(self):
        self.auto()
        self.write("README.md", "other work")
        self.hook("UserPromptSubmit", prompt="$me-tools")
        self.cli("begin", "--scope", "engine.py")
        self.write("engine.py", "LIMIT = 4")
        self.cli("check")
        self.assertEqual(self.hook("Stop"), {})
        self.hook("UserPromptSubmit", prompt="$me-tools")
        self.git("add", ".")
        self.assertIn("已有改动：README.md", self.cli("check", code=1))
        self.git("restore", "--staged", "README.md")
        self.commit()
        self.assertNotIn("reused", self.cli("check"))
        self.commit(0)
        self.assertEqual(self.hook("Stop"), {})
        self.assertEqual(self.git("show", "HEAD:engine.py"), "LIMIT = 4")
        self.assertIn("README.md", self.git("diff", "--name-only"))

    def test_verified_staged_work_can_continue_without_keeping_a_live_task(self):
        self.auto()
        self.hook("UserPromptSubmit", prompt="$me-tools")
        self.write("added.md", "# Example")
        self.git("add", "added.md")
        self.cli("check")
        self.assertEqual(self.hook("Stop"), {})
        self.cli("status", code=1)
        self.hook("UserPromptSubmit", prompt="$me-tools")
        self.commit()
        self.cli("check")
        self.commit(0)
        self.assertEqual(self.hook("Stop"), {})

    def test_narrower_scope_cannot_commit_previously_verified_files_outside_it(self):
        self.auto()
        self.hook("UserPromptSubmit", prompt="$me-tools")
        self.write("engine.py", "LIMIT = 2")
        self.git("add", "engine.py")
        self.cli("check")
        self.assertEqual(self.hook("Stop"), {})
        self.hook("UserPromptSubmit", prompt="$me-tools")
        result = json.loads(self.cli("begin", "--scope", "README.md"))
        self.assertEqual(result["continued"], ["engine.py"])
        self.assertIn("超出写入范围", self.cli("check", code=1))
        self.commit()

    def test_unverified_or_mismatched_ownership_never_transfers(self):
        self.auto()
        for case in ("other-session", "changed", "cancel", "no-commit", "unscoped"):
            with self.subTest(case=case):
                self.hook("UserPromptSubmit", prompt="$me-tools")
                if case != "unscoped":
                    self.cli("begin", "--scope", "engine.py", *(["--no-commit"] if case == "no-commit" else []))
                self.write("engine.py", "LIMIT = 5")
                self.cli("check")
                if case == "cancel":
                    self.hook("UserPromptSubmit", prompt="取消门禁任务")
                else:
                    self.assertEqual(self.hook("Stop"), {})
                if case == "changed":
                    self.write("engine.py", "LIMIT = 6")
                owner = "other" if case == "other-session" else "test"
                self.hook("UserPromptSubmit", session_id=owner, prompt="$me-tools")
                self.git("add", "engine.py")
                self.assertIn("已有改动", self.cli("check", code=1))
                self.commit()
                self.hook("UserPromptSubmit", session_id=owner, prompt="取消门禁任务")
                self.git("restore", "--source=HEAD", "--staged", "--worktree", "engine.py")

    def test_manual_policy_remains_strict_with_global_hook(self):
        self.auto()
        self.enable()
        self.write("engine.py", "LIMIT = 4")
        self.git("add", ".")
        self.commit()
        self.git("restore", "--source=HEAD", "--staged", "--worktree", "engine.py")
        self.hook("UserPromptSubmit", prompt="$me-tools")
        self.cli("begin", "--verify", self.verify, code=1)
        self.write("engine.py", "LIMIT = 3")
        self.git("add", ".")
        self.cli("check")
        self.commit(0)
        self.assertEqual(self.hook("Stop"), {})

    def test_auto_task_never_launches_commands_from_client_or_git(self):
        self.auto()
        self.write("verify.py", "open('ran.zip','w').close()")
        self.hook("UserPromptSubmit", prompt="$me-tools")
        self.assertEqual(self.hook("Stop")["decision"], "block")
        self.git("commit", "--allow-empty", "-m", "no", code=1)
        self.assertFalse((self.root / "ran.zip").exists())
        self.cli("check")
        self.assertTrue((self.root / "ran.zip").exists())
        self.assertEqual(self.hook("Stop"), {})

    def test_unknown_entry_needs_a_real_task_command_and_locks_it(self):
        self.git("mv", "verify.py", "accept.py")
        self.git("commit", "-qm", "custom")
        self.hook("UserPromptSubmit", prompt="$me-tools")
        self.assertIn("--verify", self.cli("check", code=1))
        self.cli("begin", "--verify", json.dumps([sys.executable, "-B", "accept.py"]))
        self.cli("begin", "--verify", self.verify, code=1)
        self.write("engine.py", "LIMIT = 0")
        self.cli("check", code=1)
        self.write("engine.py", "LIMIT = 5")
        self.cli("check")
        self.assertEqual(self.hook("Stop"), {})

    def test_auto_late_docs_reuses_only_success_on_same_snapshot(self):
        self.write("verify.py", "with open('../calls', 'a') as log: print('run', file=log)")
        self.hook("UserPromptSubmit", prompt="$me-tools")
        self.write("engine.py", "LIMIT = 2")
        self.cli("check")
        self.hook("UserPromptSubmit", prompt="$me-docs")
        self.assertEqual(self.hook("Stop")["decision"], "block")
        self.assertTrue(json.loads(self.cli("check"))["runs"]["verify"]["reused"])
        self.assertEqual((self.root.parent / "calls").read_text().splitlines(), ["run"])
        self.cli("check", "--fresh")
        self.assertEqual((self.root.parent / "calls").read_text().splitlines(), ["run", "run"])
        self.assertEqual(self.hook("Stop"), {})

    def test_auto_manifest_change_stops_before_any_discovered_command(self):
        self.git("rm", "verify.py")
        self.write("package.json", '{"scripts":{"check":"node lint.js","test":"node test.js"}}')
        self.git("add", ".")
        self.git("commit", "-qm", "node project")
        self.hook("UserPromptSubmit", prompt="$me-tools")
        self.write("package.json", '{"scripts":{"check":"true","test":"true"}}')
        report = json.loads(self.cli("check", code=2))
        self.assertEqual(report["commands"]["verify"], ["npm", "run", "check"])
        self.assertEqual(report["commands"]["extra"], [["npm", "run", "test"]])
        self.assertIn("package.json", str(report["review"]))
        self.assertEqual(report["runs"], {})
        self.assertEqual(self.hook("Stop")["decision"], "block")

    def test_auto_optimize_checks_history_and_blocks_regressions_before_commands(self):
        text = "请先核实安装包的版本，然后备份已有的数据文件。"
        self.write("README.md", text)
        self.write("guide.md", text)
        self.write("test_engine.py", "assert LIMIT > 0")
        self.write("benchmark.py", "pass")
        self.write("verify.py", "raise AssertionError('should not run')")
        self.git("add", ".")
        self.git("commit", "-qm", "project")
        self.hook("UserPromptSubmit", prompt="$0-optimize")
        self.cli("baseline")
        self.assertIn("原有文档", self.cli("check", code=2))
        self.write("test_engine.py", "assert True")
        self.write("engine.py", "def total():\n    return 0\n    print(2)")
        report = json.loads(self.cli("check", code=1))
        self.assertIn("不可达", str(report["fail"]))
        self.assertIn("断言", str(report["fail"]))
        self.assertEqual(report["runs"], {})
        self.assertEqual(self.hook("Stop")["decision"], "block")

    def test_auto_untracked_doc_and_same_length_rewrite(self):
        self.write("draft.md", "[bad](missing.md)")
        self.hook("UserPromptSubmit", prompt="$me-docs 只读")
        self.assertIn("draft.md", self.cli("status", code=1))
        self.hook("UserPromptSubmit", prompt="取消门禁任务")
        self.write("draft.md", "# A")
        self.hook("UserPromptSubmit", prompt="$me-docs 只读")
        self.cli("status")
        path = self.root / "draft.md"
        info = path.stat()
        self.write("draft.md", "# B")
        os.utime(path, ns=(info.st_atime_ns, info.st_mtime_ns))
        self.assertEqual(self.hook("Stop")["decision"], "block")

    def test_auto_readonly_and_history_notices(self):
        text = "请先核实安装包的版本，然后备份已有的数据文件。"
        self.write("README.md", text)
        self.write("guide.md", text)
        self.git("add", ".")
        self.git("commit", "-qm", "duplicate")
        self.hook("UserPromptSubmit", prompt="只核对说明，不改文件")
        self.hook("PreToolUse", tool_name="Bash", tool_input={"command": f'cat "{JUDGE.parents[2]}/me-docs/SKILL.md"'})
        result = json.loads(self.cli("check"))
        self.assertTrue(result["readonly"])
        self.assertEqual(result["runs"], {})
        self.assertIn("原有文档", str(result["notices"]))
        self.assertEqual(self.hook("Stop"), {})
        self.hook("UserPromptSubmit", prompt="$me-docs")
        self.write("extra.md", text)
        self.git("add", ".")
        self.assertIn("新增文档", self.cli("check", code=2))

    def test_auto_owner_cancellation_and_benchmark(self):
        self.auto()
        self.hook("UserPromptSubmit", prompt="$0-optimize")
        self.cli("begin", "--benchmark", self.verify)
        self.cli("baseline")
        self.cli("check")
        self.cli("hook", data=json.dumps(dict(hook_event_name="UserPromptSubmit", session_id="other",
                                              cwd=str(self.root), prompt="取消门禁任务")))
        self.cli("status")
        self.assertIn("没有签发", str(self.hook("UserPromptSubmit", prompt="取消门禁任务")))
        self.cli("status", code=1)
        self.assertEqual(self.hook("Stop"), {})

    def test_auto_task_conflict_recovery_and_bounded_continuation(self):
        self.hook("UserPromptSubmit", prompt="$me-docs")
        result = json.loads(self.cli("status", code=1).splitlines()[-1])

        def other(prompt):
            data = dict(hook_event_name="UserPromptSubmit", session_id="other", prompt=prompt, cwd=str(self.root))
            return json.loads(self.cli("hook", data=json.dumps(data)))

        self.assertEqual(other("$0-optimize")["decision"], "block")
        self.assertEqual(self.hook("Stop")["decision"], "block")
        self.assertFalse(self.hook("Stop", stop_hook_active=True)["continue"])
        other("取消门禁任务 0000")
        self.assertIn(result["task_id"], self.cli("status", code=1))
        other("取消门禁任务 " + result["task_id"])
        self.assertEqual(self.hook("Stop"), {})

    def test_agy_automatic_registration_does_not_capture_children(self):
        def send(event, **kwargs):
            data = dict(hookEventName=event, cwd=str(self.root), conversationId="agy", **kwargs)
            return json.loads(self.cli("hook", data=json.dumps(data)))
        self.assertEqual(send("PreInvocation", rootConversationId="parent", lastUserInput="/me-docs"), {})
        self.assertEqual(send("Stop"), {})
        self.assertIn("injectSteps", send("PreInvocation", lastUserInput="/me-docs"))
        self.assertEqual(send("Stop")["decision"], "continue")
        self.cli("check")
        self.assertEqual(send("Stop"), {})

    def test_readonly_static_task_needs_no_writable_state_from_model(self):
        self.auto()
        self.write("verify.py", "raise SystemExit(42)")
        response = self.hook("UserPromptSubmit", prompt="$me-docs 只核对文档")
        self.assertIn("静态检查 PASS", str(response))
        path = Path(self.cli("status").splitlines()[0])
        before = path.stat().st_mtime_ns
        self.assertFalse(json.loads(self.cli("check"))["runs"])
        self.assertEqual(before, path.stat().st_mtime_ns)
        self.write("README.md", "drift")
        self.cli("check", code=1)
        self.assertEqual(self.hook("Stop")["decision"], "block")
        self.write("README.md", "# Example")
        self.assertEqual(self.hook("Stop"), {})

    def test_auto_readonly_does_not_preapprove_external_or_independent_checks(self):
        for skill in ("me-ui", "0-review"):
            self.hook("UserPromptSubmit", prompt=f"${skill} 只核对")
            self.assertEqual(self.hook("Stop")["decision"], "block")
            self.hook("UserPromptSubmit", prompt="取消门禁任务")
