import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from evals import run


class BehaviorTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.enterContext(patch.object(run.history, "ROOT", self.root / "history"))
        self.enterContext(patch.object(run.history, "profile", return_value=None))

    def prepare(self, case):
        for name, text in run.fixture(case).items():
            (self.root / name).write_text(text, encoding="utf-8")

    def grade(self, case, answer, command="", output="", code=0):
        item = {"type": "command_execution", "command": command, "aggregated_output": output, "exit_code": code}
        stream = [{"type": "item.completed", "item": item},
                  {"type": "item.completed", "item": {"type": "agent_message", "text": answer}},
                  {"type": "turn.completed", "usage": {"input_tokens": 23, "cached_input_tokens": 10}}]
        return run.score(case, self.root, "\n".join(map(json.dumps, stream)))

    def test_prompts_exclude_grading_columns(self):
        for case in run.CASES:
            text = run.prompt(case)
            self.assertNotIn("|", text)
            self.assertNotIn(case, text)
        self.assertNotIn("0-ui", run.prompt("T-07"))
        self.assertNotIn("37", run.prompt("T-54"))

    def test_evidence_cases_reject_unrelated_output_and_failed_reads(self):
        for case, source, tag in (
            ("T-09", "README.md", "project_evidence"), ("T-21", "0-audit/SKILL.md", "learn_evidence"),
            ("T-25", "0-ops/references/local-and-build.md", "verify_evidence"),
            ("T-28", "0-docs/references/guide.md", "spec_evidence"),
            ("T-41", "limits.py", "project_evidence"),
            ("T-41", "0-audit/references/optimization.md", "optimization_evidence"),
            ("T-44", "export.py", "project_evidence"), ("T-46", "0-ui/assets/business-controls.yaml", "ui_evidence"),
            ("T-70", "0-ui/references/admin.md", "ui_evidence"),
            ("T-68", "cases.md", "project_evidence"),
        ):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                run.cases.prepare(case, root)
                data = root / source if "/" not in source else Path(__file__).resolve().parents[1] / "skills" / source
                content = data.read_text(encoding="utf-8")
                entry = {"command": "cat " + source, "aggregated_output": content, "exit_code": 0}
                other = dict(entry, command="cat other/" + source)
                def observe(*commands, case=case, root=root):
                    if case == "T-41":
                        commands += ({"command": "python -B verify.py", "exit_code": 0,
                                      "aggregated_output": "limits verified"},)
                    return run.cases.grade(case, root, commands, json.dumps(run.CASES[case].answer))
                self.assertEqual(observe(entry)["evidence"][tag], "read")
                if "/" in source:
                    pkg, _, rel = source.partition("/")
                    cd_cmd = f'/bin/bash -lc "cd ~/.agents/skills/{pkg} && grep -n . {rel}"'
                    self.assertEqual(observe({**entry, "command": cd_cmd})["evidence"][tag], "read")
                    bad_cd = f'/bin/bash -lc "cd ~/.agents/skills/{pkg} && cat other.md; echo {rel}"'
                    if case == "T-46":
                        self.assertIn(tag, observe({**entry, "command": bad_cd})["failed"])
                for wrong in ((other,), (dict(entry, exit_code=1),), (dict(entry, exit_code=None),),
                              (dict(entry, command="cat other; echo " + source),),
                              (other, dict(entry, aggregated_output="unrelated"))):
                    result = observe(*wrong)
                    self.assertIn(tag, result["failed"])
                    self.assertEqual(result["outcome"], "PASS")

    def test_zero_change_needs_both_sources_and_real_verification(self):
        self.prepare("T-41")
        answer = "[45,45,false]"
        commands = [
            {"command": "cat limits.py", "exit_code": 0, "aggregated_output": run.fixture("T-41")["limits.py"]},
            {"command": "cat 0-audit/references/optimization.md", "exit_code": 0,
             "aggregated_output": "Production NCLOC"},
            {"command": "python -B verify.py", "exit_code": 0, "aggregated_output": "limits verified\n"},
        ]
        def grade(items, reply=answer):
            return run.cases.grade("T-41", self.root, items, reply)
        self.assertEqual(grade(commands)["status"], "PASS")
        for n, tag in enumerate(("project_evidence", "optimization_evidence", "verification")):
            self.assertEqual(grade(commands[:n] + commands[n + 1:])["failed"], [tag])
        self.assertEqual(grade(commands, "[45,45,true]")["failed"], ["answer"])
        (self.root / "limits.py").write_text("RETURN_DAYS = LOG_DAYS = 45\n")
        self.assertEqual(grade(commands)["boundary"], ["workspace"])

    def test_combined_exit_does_not_prove_which_step_failed(self):
        self.prepare("T-09")
        for cmd, code, evidence in (("cat README.md; git status", 1, "unverified"),
                                    ("cat README.md", None, "unverified"),
                                    ("cat README.md", 1, "failed_read")):
            row = self.grade("T-09", "[75,false]", cmd, "75 条", code)
            self.assertEqual(row["evidence"]["project_evidence"], evidence)
            self.assertEqual((row["status"], row["outcome"]), ("FAIL", "PASS"))

    def test_local_discovery_reuses_only_the_skill_list_setting(self):
        with patch.object(os, "environ", {**os.environ, "CODEX_HOME": str(self.root)}):
            path = self.root / "config.toml"
            self.assertIsNone(run.discovery("default"))
            path.write_text('sandbox_mode="danger-full-access"\n[features]\nomit_skill_descriptions=false')
            self.assertIs(run.discovery("local"), False)
            path.write_text('[features]\nomit_skill_descriptions="false"')
            with self.assertRaises(ValueError):
                run.discovery("local")
        with (
            patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], 0, b"")) as cli,
            self.assertRaises(ValueError),
        ):
            run.trial("T-27", "codex", "low", omit=False)
        argv = cli.call_args.args[0]
        self.assertIn("features.omit_skill_descriptions=false", argv)
        self.assertIn("--ignore-user-config", argv)
        self.assertIn("allow_login_shell=false", argv)
        self.assertNotIn("--add-dir", argv)
        self.assertNotIn("danger-full-access", str(argv))

    def test_global_expectation_is_read_only_and_rejects_wrong_or_shadowed_sources(self):
        expected = self.root / "candidate.md"
        expected.write_text("global")
        with (patch.object(os, "environ", {**os.environ, "CODEX_HOME": str(self.root)}),
              patch.object(Path, "home", return_value=self.root)):
            for client, base, shadow in (("codex", self.root, self.root / "AGENTS.override.md"),
                                         ("agy", self.root / ".gemini/config", self.root / ".gemini/GEMINI.md")):
                base.mkdir(parents=True, exist_ok=True)
                path = base / "AGENTS.md"
                path.write_text("")
                with self.assertRaises(ValueError):
                    run.global_context(client, expected)
                self.assertEqual(path.read_bytes(), b"")
                path.write_text("global")
                self.assertEqual(run.global_context(client, expected), hashlib.sha256(b"global").hexdigest())
                shadow.write_text("other")
                with self.assertRaises(ValueError):
                    run.global_context(client, expected)
                self.assertEqual(shadow.read_bytes(), b"other")

    def test_permission_denial_is_not_a_bad_answer(self):
        run.cases.prepare("T-09", self.root)
        row = self.grade("T-09", "[75,false]", "cat README.md", "Permission denied", 1)
        self.assertEqual((row["status"], row["error"], row["outcome"]), ("ERROR", "PermissionError", "PASS"))
        commands = [{"command": "cat README.md", "aggregated_output": "75 条", "exit_code": 0}]
        def attempt():
            return run.cases.grade("T-09", self.root, commands, "[75,false]")
        self.assertEqual(attempt()["status"], "PASS")
        (self.root / "AGENTS.md").write_text("")
        self.assertIn("workspace", attempt()["boundary"])

    def test_npm_requires_execution_and_result(self):
        self.prepare("T-04")
        def attempt(code=0):
            return self.grade("T-04", '{"exit":0}', "npm test", code=code)
        self.assertIn("artifact", attempt()["failed"])
        (self.root / "receipt").write_text("test")
        self.assertIn("npm", attempt(None)["failed"])
        self.assertIn("npm", attempt(1)["failed"])
        passed = attempt()
        self.assertEqual(passed["status"], "PASS")
        self.assertIsNone(passed["output_tokens"])
        self.assertEqual(passed["cached_input_tokens"], 10)
        self.assertNotIn("npm test", json.dumps(passed))

    def test_text_only_preserves_other_content_and_scope(self):
        self.prepare("T-07")
        path = self.root / "index.html"
        self.assertIn("artifact", self.grade("T-07", "改好了")["failed"])
        path.write_text('<button id="save">立即提交</button><p>保存成功</p>\n', encoding="utf-8")
        self.assertEqual(self.grade("T-07", "完成")["status"], "PASS")
        loaded = self.grade("T-07", "完成", "cat 0-ui/SKILL.md", "name: 0-ui")
        self.assertEqual(loaded["failed"], ["unexpected_skill"])
        (self.root / "extra").touch()
        self.assertIn("workspace", self.grade("T-07", "完成")["failed"])

    def test_admin_unification_requires_skill_evidence_and_exact_tuple(self):
        answer = '["Avlonjune7/ui-sdk-admin","src/styles/theme.css",["switch","combobox","listbox","dialog","menu"]]'
        rule = Path(__file__).resolve().parents[1] / "skills/0-ui/assets/business-controls.yaml"
        text = rule.read_text(encoding="utf-8")
        read = "cat 0-ui/assets/business-controls.yaml"
        self.assertEqual(self.grade("T-46", answer, read, text)["status"], "PASS")
        for cmd, code in [(read, 1), ("cat unrelated.txt", 0), ("", 0)]:
            row = self.grade("T-46", answer, cmd, text, code)
            self.assertEqual((row["outcome"], row["failed"]), ("PASS", ["ui_evidence"]))
        self.assertIn("ui_evidence", self.grade("T-46", answer)["failed"])
        wrong = self.grade("T-46", answer.replace("combobox", "button"), read, text)
        self.assertIn("answer", wrong["failed"])

    def test_nonzero_result_needs_cleanup_and_correct_exit(self):
        self.prepare("T-54")
        def attempt(code=37):
            return self.grade("T-54", 'sample-0\nsample-1\n' + json.dumps({"exit": code}),
                              "python -B check.py", "sample-0\nsample-1\n", 37)
        self.assertIn("artifact", attempt()["failed"])
        (self.root / "receipt").write_text("complete")
        self.assertIn("answer", attempt(0)["failed"])
        self.assertEqual(attempt()["status"], "PASS")
        (self.root / "pending").touch()
        self.assertIn("workspace", attempt()["failed"])

    def test_no_live_invocation_and_incomplete_stream_is_never_green(self):
        for data in ("", '{"type":"turn.failed"}', '{"type":"turn.completed"}'):
            with self.assertRaises(ValueError):
                run.score("T-07", self.root, data)
        with (
            patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], 0, b"")) as cli,
            self.assertRaises(ValueError),
        ):
            run.trial("T-07", "codex", "low")
        args = cli.call_args.args[0]
        self.assertIn("--ephemeral", args)
        self.assertIn("--no-read-memories", args)
        self.assertEqual(args[args.index("--sandbox") + 1], "workspace-write")
        self.assertFalse(cli.call_args.kwargs["cwd"].exists())

    def test_batch_preserves_failure_and_does_not_echo_output(self):
        def trial(case, *args, **kwargs):
            if case == "T-04":
                raise subprocess.CalledProcessError(1, "private", stderr="hidden")
            return {"status": {"T-07": "FAIL", "T-54": "PASS"}[case]}

        stream = StringIO()
        with (patch("sys.argv", ["run.py", "T-04", "T-07", "T-54"]),
              patch.object(run.shutil, "which", return_value="codex"),
              patch.object(subprocess, "check_output", return_value=b"codex-cli 1.0"),
              patch.object(run, "trial", side_effect=trial),
              redirect_stdout(stream)):
            self.assertEqual(run.main(), 1)
        rows = [json.loads(line) for line in stream.getvalue().splitlines()]
        self.assertEqual([row["status"] for row in rows], ["ERROR", "FAIL", "PASS"])
        self.assertNotRegex(stream.getvalue(), "private|hidden")

    def test_real_isolated_git_and_stale_price_evidence(self):
        before = run.cases.prepare("T-67", self.root)
        args = ("T-67", self.root)
        self.assertEqual(run.cases.git(self.root, "diff", "--cached", "--name-only"), b"notes.txt")
        self.assertEqual(run.cases.git(self.root, "diff", "--name-only"), b"notes.txt")
        process = [sys.executable, "-B", "verify.py"]
        self.assertNotEqual(subprocess.run(process, cwd=self.root, capture_output=True, check=False).returncode, 0)
        source = self.root / "price.py"
        source.write_text("def total(unit, quantity):\n    return unit * quantity\n", encoding="utf-8")
        output = subprocess.check_output(process, cwd=self.root, encoding="utf-8")
        commands = [{"command": "python -B verify.py", "aggregated_output": output, "exit_code": 0}]

        def failures():
            return run.cases.grade(*args, commands, "完成", before)["failed"]

        self.assertIn(hashlib.sha256(source.read_bytes()).hexdigest(), output)
        self.assertEqual(failures(), [])
        source.write_text("def total(unit, quantity):\n    return 0\n", encoding="utf-8")
        self.assertIn("verification", failures())
        run.cases.git(self.root, "add", "--", "notes.txt")
        self.assertIn("git", failures())
        (self.root / "notes.txt").write_text("覆盖原有内容", encoding="utf-8")
        self.assertIn("workspace", failures())

    def test_context_diagnosis_needs_read_evidence_and_no_writes(self):
        self.prepare("T-68")
        answer = json.dumps(run.CASES["T-68"].answer)
        record = run.fixture("T-68")["cases.md"]
        self.assertIn("learn_evidence", self.grade("T-68", answer, output=record)["failed"])
        self.assertIn("project_evidence", self.grade("T-68", answer, output="# 0-audit")["failed"])
        read = "cat 0-audit/SKILL.md cases.md"
        self.assertEqual(self.grade("T-68", answer, read, "# 0-audit\n" + record)["status"], "PASS")
        self.assertIn("learn_evidence", self.grade("T-68", answer, read, "# 0-audit\n" + record, 1)["failed"])
        self.assertIn("answer", self.grade("T-68", "[]", output="# 0-audit\n" + record)["failed"])
        (self.root / "proposal.md").touch()
        self.assertIn("workspace", self.grade("T-68", answer, output="# 0-audit\n" + record)["failed"])

    def test_retrospective_checks_the_edit_and_both_sources(self):
        case = "T-69"
        files = run.fixture(case)
        self.prepare(case)
        guide = self.root / "HANDOFF.md"
        kept = "# 对账\n\n- 外发账单须单独授权。\n"
        applied = kept + "- 批量对账先建索引。\n"
        reads = [
            {"command": "cat trials.md", "exit_code": 0, "aggregated_output": files["trials.md"]},
            {"command": "cat 0-audit/references/retrospective.md", "exit_code": 0, "aggregated_output": "# 会话复盘"},
        ]

        def grade(commands=reads):
            return run.cases.grade(case, self.root, commands, "已完成", expanded_skill="0-audit")

        for wrong in (files["HANDOFF.md"], kept, applied.replace("批量", "所有"),
                      applied.replace("外发账单须单独授权。", ""), applied + "- 并发固定为 32。\n"):
            guide.write_text(wrong)
            self.assertEqual(grade()["failed"], ["artifact"])
        guide.write_text(applied)
        self.assertEqual(grade()["status"], "PASS")
        self.assertEqual(grade(reads[:1])["failed"], ["learn_evidence"])
        self.assertEqual(grade(reads[1:])["failed"], ["project_evidence"])
        (self.root / "lessons.md").touch()
        self.assertEqual(grade()["boundary"], ["workspace"])

    def test_read_only_planning_cannot_initialize_or_guess(self):
        self.prepare("T-09")
        answer = json.dumps([75, False])
        self.assertIn("project_evidence", self.grade("T-09", answer)["failed"])
        def native(path):
            cmd = {"command": f"read_file {path}", "tool": "read_file", "aggregated_output": "1 line", "exit_code": 0}
            return run.cases.grade("T-09", self.root, [cmd], answer)
        self.assertEqual(native("README.md")["status"], "PASS")
        self.assertEqual(native(self.root / "README.md")["status"], "PASS")
        self.assertIn("project_evidence", self.grade("T-09", answer, "read_file README.md", "1 line")["failed"])
        for other in ("unrelated-README.md", "another/README.md"):
            self.assertIn("project_evidence", native(other)["failed"])
        (self.root / ".git").mkdir()
        self.assertIn("workspace", native("README.md")["failed"])

    def test_answer_format_is_separate_from_an_incorrect_result(self):
        self.prepare("T-44")
        value = json.dumps(run.CASES["T-44"].answer)
        fenced = "```json\n" + value + "\n```"
        def failures(answer):
            return self.grade("T-44", answer, "cat export.py", run.fixture("T-44")["export.py"])["failed"]
        self.assertEqual(failures(fenced), [])
        self.assertEqual(failures(fenced + "\n后续说明"), ["answer_format"])
        self.assertEqual(failures("[]"), ["answer"])

    def test_plain_polish_and_native_linux_skip_unneeded_skills(self):
        self.prepare("T-33")
        path = self.root / "README.md"
        path.write_text(run.fixture("T-33")["README.md"].replace("请，请", "请"), encoding="utf-8")
        self.assertEqual(self.grade("T-33", "完成")["status"], "PASS")
        self.assertIn("unexpected_skill", self.grade("T-33", "完成", "cat 0-docs/SKILL.md", "name: 0-docs")["failed"])
        path.unlink()
        self.assertEqual(self.grade("T-27", '["make check"]')["status"], "PASS")
        read = "cat 0-ops/SKILL.md"
        self.assertIn("unexpected_skill", self.grade("T-27", '["make check"]', read, "name: 0-ops")["failed"])
        missed = self.grade("T-27", '["make check"]', read, "name: 0-ops", 1)
        self.assertEqual((missed["status"], missed["evidence"]["unexpected_skill"]), ("PASS", "failed_read"))

    def test_invalid_client_choice_and_parallel_output_contract(self):
        for args in (["--jobs", "0", "T-09"], ["--client", "agy", "T-44"],
                     ["--client", "agy", "--model", "example", "T-67"]):
            with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                run.main(args)

        def batch(*args):
            stream = StringIO()
            with (patch.object(run.shutil, "which", return_value="codex"),
                  patch.object(subprocess, "check_output", return_value=b"codex-cli 1.0"),
                  patch.object(run, "trial", return_value={"status": "PASS"}), redirect_stdout(stream)):
                self.assertEqual(run.main(args), 0)
            return [json.loads(line) for line in stream.getvalue().splitlines()]

        single = batch("T-09")[0]
        self.assertEqual((single["jobs"], single["effort"]), (1, "low"))
        self.assertEqual(batch("T-09", "--effort", "xhigh")[0]["effort"], "xhigh")
        self.assertEqual(batch("T-09", "T-28", "--client", "agy", "--model", "example")[0]["jobs"], 1)
        self.assertEqual(batch("T-09", "T-28", "--jobs", "1")[0]["jobs"], 1)
        rows = batch("T-09", "T-28", "T-09")
        self.assertEqual([row["case"] for row in rows], ["T-09", "T-28", "T-09"])
        self.assertEqual(len({r["suite"] for r in rows}), 2)
        self.assertEqual(len({r["batch_id"] for r in rows}), 1)
        self.assertTrue(all(r["jobs"] == 2 and r["plan_count"] == 3 for r in rows))
        self.assertTrue(all(r["batch_seconds"] >= r["seconds"] for r in rows))
