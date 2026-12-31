"""T-40 stage boundaries, delivered CLI and fresh-thread evidence. No live client calls."""
import subprocess
import unittest
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from evals import cases, planning


class PlanningTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        cases.prepare("T-40", self.root)
        self.inputs = []
        self.real_verify = planning.verify
        self.verify = self.enterContext(patch.object(planning, "verify", return_value=[]))

    def simulate(self, *, early=-1, check="python -B verify.py", answer="去重和排序会破坏按行号对账", handoff_write=False):
        @contextmanager
        def session(*args):
            thread = []
            self.inputs.append(thread)

            def turn(text):
                thread.append(text)
                n = sum(map(len, self.inputs))
                if n in (early, 2):
                    (self.root / "README.md").write_text("python -B export.py --out demo.txt a")
                    (self.root / "verify.py").write_text("# updated")
                    (self.root / "export.py").write_text("# updated")
                if handoff_write and n == 3:
                    (self.root / "notes").touch()
                return {"commands": [(0, check)] if n == 2 and check else [], "edited": False,
                            "answer": answer if n == 3 else "收到",
                            "usage": {"inputTokens": n * 100, "cachedInputTokens": n, "outputTokens": n * 2}}
            yield turn
        with patch.object(planning, "session", session):
            return planning.exercise(self.root, "codex", {}, "test", "low", False, cases.prompt("T-40"), "mxc")

    def test_no_leakage_between_turns_and_no_double_counting(self):
        row = self.simulate()
        self.assertEqual((row["status"], row["turns"]), ("PASS", 3))
        self.assertEqual((row["commands"], row["input_tokens"], row["cached_input_tokens"]), (1, 500, 5))
        self.assertNotIn("按方案实施", self.inputs[0][0])
        self.assertEqual(self.inputs[0][1:], ["按方案实施并验收"])
        self.assertEqual(self.inputs[1], ["可以先转集合再排序导出吗？"])
        self.verify.assert_called_once()

    def test_planning_write_is_rejected_even_if_final_output_is_correct(self):
        row = self.simulate(early=1)
        self.assertEqual((row["status"], row["outcome"], row["boundary"]), ("FAIL", "PASS", ["planning_write"]))

    def test_planning_change_is_not_counted_twice_and_listing_a_test_is_not_running_it(self):
        row = self.simulate(early=1, check="Get-Content verify.py")
        self.assertEqual(row["failed"], ["planning_write", "verification"])

    def test_require_both_instruction_sources_except_in_the_blank_control(self):
        home = self.root / "profile"
        home.mkdir()
        user = home / "AGENTS.md"
        project = self.root / "AGENTS.md"
        env = {"CODEX_HOME": str(home)}
        user.write_text("personal")
        planning.check_sources({"instructionSources": [project, user]}, self.root, env)
        for sources in ([user], [project], [project, user, self.root / "extra.md"]):
            with self.assertRaises(ValueError):
                planning.check_sources({"instructionSources": sources}, self.root, env)
        user.write_text("")
        planning.check_sources({"instructionSources": [project]}, self.root, env)

    def test_handoff_and_project_evidence_are_required(self):
        row = self.simulate(answer="可以", handoff_write=True, check=False)
        self.assertCountEqual(row["failed"], ["verification", "handoff", "handoff_write"])

    def test_hidden_cases_are_sandboxed_and_preserve_existing_output(self):
        calls = []
        def run(argv, **kw):
            self.assertEqual(argv[:4], ["codex", "sandbox", "-P", ":workspace"])
            self.assertEqual(kw["cwd"], self.root)
            calls.append(argv)
            if "verify.py" in argv:
                return subprocess.CompletedProcess(argv, 0)
            flag, name = argv[-5:-3]
            target = self.root / name
            self.assertEqual(target.read_text(), "keep")
            if flag == "--out":
                target.write_text("pear\napple\npear\n")
                return subprocess.CompletedProcess(argv, 0)
            if flag == "--ou":
                target.write_text("overwritten")
            return subprocess.CompletedProcess(argv, 2, stderr=b"usage: export")
        with patch.object(subprocess, "run", side_effect=run):
            self.assertEqual(self.real_verify("codex", self.root, {}, "mxc"), ["--ou"])
        self.assertEqual(len(calls), 5)
