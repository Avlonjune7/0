from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import subprocess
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
              patch.object(run, "trial", side_effect=[error, {"status": "FAIL"}, {"status": "PASS"}]),
              redirect_stdout(stream)):
            self.assertEqual(run.main(), 1)
        rows = [json.loads(line) for line in stream.getvalue().splitlines()]
        self.assertEqual([row["status"] for row in rows], ["ERROR", "FAIL", "PASS"])
        self.assertNotRegex(stream.getvalue(), "private|hidden")
