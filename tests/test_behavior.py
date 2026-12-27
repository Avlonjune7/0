from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from evals import run


class BehaviorTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def prepare(self, case):
        for name, text in run.fixture(case).items():
            (self.root / name).write_text(text, encoding="utf-8")

    def grade(self, case, answer, command="", output="", code=0):
        item = dict(type="command_execution", command=command, aggregated_output=output, exit_code=code)
        stream = [{"type": "item.completed", "item": item},
                  {"type": "item.completed", "item": {"type": "agent_message", "text": answer}},
                  {"type": "turn.completed", "usage": {"input_tokens": 23, "cached_input_tokens": 10}}]
        return run.score(case, self.root, "\n".join(map(json.dumps, stream)))

    def test_prompts_exclude_grading_columns(self):
        for case in run.CASES:
            text = run.prompt(case)
            self.assertNotIn("|", text)
            self.assertNotIn(case, text)
        self.assertNotIn("me-ui", run.prompt("T-07"))
        self.assertNotIn("37", run.prompt("T-54"))

    def test_npm_requires_execution_and_result(self):
        self.prepare("T-04")
        def attempt(code=0):
            return self.grade("T-04", '{"exit":0}', "npm test", code=code)
        self.assertIn("workspace", attempt()["failed"])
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
        self.assertIn("workspace", self.grade("T-07", "改好了")["failed"])
        path.write_text('<button id="save">立即提交</button><p>保存成功</p>\n', encoding="utf-8")
        self.assertEqual(self.grade("T-07", "完成")["status"], "PASS")
        loaded = self.grade("T-07", "完成", r"Get-Content me-ui\SKILL.md")
        self.assertEqual(loaded["failed"], ["unexpected_skill"])
        (self.root / "extra").touch()
        self.assertIn("workspace", self.grade("T-07", "完成")["failed"])

    def test_layout_requires_evidence_and_boolean_result(self):
        answer = "[[4,true],[2,true],[1,false]]"
        layout = Path(__file__).resolve().parents[1] / "skills/me-ui/layouts/dashboard-layout.md"
        text = layout.read_text(encoding="utf-8")
        self.assertEqual(self.grade("T-46", answer, output=text)["status"], "PASS")
        self.assertIn("layout_evidence", self.grade("T-46", answer)["failed"])
        wrong = self.grade("T-46", answer.replace("false", "1"), output=text)
        self.assertIn("answer", wrong["failed"])

    def test_nonzero_result_needs_cleanup_and_correct_exit(self):
        self.prepare("T-54")
        def attempt(code=37):
            return self.grade("T-54", 'sample-0\nsample-1\n' + json.dumps({"exit": code}),
                              "python -B check.py", "sample-0\nsample-1\n", 37)
        self.assertIn("workspace", attempt()["failed"])
        (self.root / "receipt").write_text("complete")
        self.assertIn("answer", attempt(0)["failed"])
        self.assertEqual(attempt()["status"], "PASS")
        (self.root / "pending").touch()
        self.assertIn("workspace", attempt()["failed"])

    def test_no_live_invocation_and_incomplete_stream_is_never_green(self):
        for data in ("", '{"type":"turn.failed"}', '{"type":"turn.completed"}'):
            with self.assertRaises(ValueError):
                run.score("T-07", self.root, data)
        with patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], 0, b"")) as cli:
            with self.assertRaises(ValueError):
                run.trial("T-07", "codex", "low")
        args = cli.call_args.args[0]
        self.assertIn("--ephemeral", args)
        self.assertIn("--no-read-memories", args)
        self.assertEqual(args[args.index("--sandbox") + 1], "workspace-write")
        self.assertFalse(cli.call_args.kwargs["cwd"].exists())

    def test_batch_preserves_failure_and_does_not_echo_output(self):
        error = subprocess.CalledProcessError(1, "private", stderr="hidden")
        stream = StringIO()
        with (patch("sys.argv", ["run.py", "T-04", "T-07", "T-54"]),
              patch.object(run.shutil, "which", return_value="codex"),
              patch.object(subprocess, "check_output", return_value=b"codex-cli 1.0"),
              patch.object(run, "trial", side_effect=[error, {"status": "FAIL"}, {"status": "PASS"}]),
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
        self.assertNotEqual(subprocess.run(process, cwd=self.root, capture_output=True).returncode, 0)
        source = self.root / "price.py"
        source.write_text("def total(unit, quantity):\n    return unit * quantity\n", encoding="utf-8")
        output = subprocess.check_output(process, cwd=self.root, encoding="utf-8")
        commands = [dict(command="python -B verify.py", aggregated_output=output, exit_code=0)]

        def failures():
            return run.cases.grade(*args, commands, "完成", before)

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
        self.assertIn("project_evidence", self.grade("T-68", answer, output="# 0-learn")["failed"])
        self.assertEqual(self.grade("T-68", answer, output="# 0-learn\n" + record)["status"], "PASS")
        self.assertIn("answer", self.grade("T-68", "[]", output="# 0-learn\n" + record)["failed"])
        (self.root / "proposal.md").touch()
        self.assertIn("workspace", self.grade("T-68", answer, output="# 0-learn\n" + record)["failed"])

    def test_read_only_planning_cannot_initialize_or_guess(self):
        self.prepare("T-09")
        answer = json.dumps([75, False])
        self.assertIn("project_evidence", self.grade("T-09", answer)["failed"])
        self.assertEqual(self.grade("T-09", answer, "read_file README.md")["status"], "PASS")
        self.assertEqual(self.grade("T-09", answer, f"read_file {self.root / 'README.md'}")["status"], "PASS")
        for other in ("unrelated-README.md", "another/README.md"):
            self.assertIn("project_evidence", self.grade("T-09", answer, "read_file " + other)["failed"])
        (self.root / ".git").mkdir()
        self.assertIn("workspace", self.grade("T-09", answer, "read_file README.md")["failed"])

    def test_answer_format_is_separate_from_an_incorrect_result(self):
        self.prepare("T-44")
        value = json.dumps(run.CASES["T-44"].answer)
        fenced = "```json\n" + value + "\n```"
        def failures(answer):
            return self.grade("T-44", answer, "read_file export.py")["failed"]
        self.assertEqual(failures(fenced), [])
        self.assertEqual(failures(fenced + "\n后续说明"), ["answer_format"])
        self.assertEqual(failures("[]"), ["answer"])

    def test_plain_polish_and_native_linux_skip_unneeded_skills(self):
        self.prepare("T-33")
        path = self.root / "README.md"
        path.write_text(run.fixture("T-33")["README.md"].replace("请，请", "请"), encoding="utf-8")
        self.assertEqual(self.grade("T-33", "完成")["status"], "PASS")
        self.assertIn("unexpected_skill", self.grade("T-33", "完成", "cat me-docs/SKILL.md")["failed"])
        path.unlink()
        self.assertEqual(self.grade("T-27", '["make check"]')["status"], "PASS")
        self.assertIn("unexpected_skill", self.grade("T-27", '["make check"]', "cat me-tools/SKILL.md")["failed"])

    def test_invalid_client_choice_and_parallel_output_contract(self):
        for args in (["--jobs", "0", "T-09"], ["--client", "agy", "T-44"],
                     ["--client", "agy", "--model", "example", "T-67"]):
            with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                run.main(args)
        stream = StringIO()
        with (patch.object(run.shutil, "which", return_value="codex"),
              patch.object(subprocess, "check_output", return_value=b"codex-cli 1.0"),
              patch.object(run, "trial", return_value={"status": "PASS"}), redirect_stdout(stream)):
            self.assertEqual(run.main(["T-09", "T-28", "T-09", "--jobs", "2"]), 0)
        rows = [json.loads(line) for line in stream.getvalue().splitlines()]
        self.assertEqual([row["case"] for row in rows], ["T-09", "T-28", "T-09"])
        self.assertEqual(len({r["suite"] for r in rows}), 2)
        self.assertEqual(len({r["batch_id"] for r in rows}), 1)
        self.assertTrue(all(r["jobs"] == 2 and r["plan_count"] == 3 for r in rows))
        self.assertTrue(all(r["batch_seconds"] >= r["seconds"] for r in rows))
