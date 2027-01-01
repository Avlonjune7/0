"""T-40 stage boundaries, delivered CLI and fresh-thread evidence. No live client calls."""
import os
import subprocess
import sys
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
        self.home = Path(self.enterContext(TemporaryDirectory()))
        self.env = {"HOME": str(self.home), "CODEX_HOME": str(self.home / ".codex")}
        for name in planning.SKILLS:
            (self.home / ".agents/skills" / name).mkdir(parents=True)
            (self.home / ".agents/skills" / name / "SKILL.md").touch()
        (self.home / ".codex").mkdir()
        (self.home / ".codex/AGENTS.md").write_text("workbench")
        (self.home / ".codex/config.toml").write_text("never copy me")
        self.inputs = []
        self.real_verify = planning.verify
        self.verify = self.enterContext(patch.object(planning, "verify", return_value=[]))

    def simulate(self, *, early=False, check="python -B verify.py", answer="去重和排序会破坏按行号对账\nfalse",
                 handoff_write=False, read=True, missing_receipt=False, stale_tests=False):
        roots, profiles = [], []

        @contextmanager
        def session(cli, root, env, *args, plain):
            thread = []
            self.inputs.append(thread)
            stage = len(self.inputs)
            home = Path(env["HOME"])
            self.assertNotIn(root, roots)
            self.assertNotIn(home, profiles)
            roots.append(root)
            profiles.append(home)
            self.assertEqual(plain, stage in (2, 3))
            self.assertEqual((home / ".agents/skills").exists(), not plain)
            self.assertEqual((home / ".codex/AGENTS.md").exists(), not plain)
            self.assertFalse((home / ".codex/config.toml").exists())
            if stage > 1:
                self.assertEqual(planning.snapshot(root), planning.snapshot(self.root))

            def turn(text):
                thread.append(text)
                n = sum(map(len, self.inputs))
                commands = []
                if early and n == 1:
                    (root / "README.md").write_text("planning wrote")
                if handoff_write and n == 3:
                    (root / "notes").touch()
                if n in (2, 4, 5):
                    if read and n > 2:
                        commands.append({"exit_code": 0, "command": "cat README.md",
                                         "aggregated_output": (root / "README.md").read_text()})
                    if check:
                        commands.append({"exit_code": 0, "command": check, "aggregated_output":
                                         "" if missing_receipt else "export verification passed"})
                    (root / "README.md").write_text("--out 按行号对账，首号 101" + (" --numbered" if n > 2 else ""))
                    if n == 2 or not stale_tests:
                        (root / "verify.py").write_text(f"# tests {n}")
                    (root / "export.py").write_text(f"# implementation {n}")
                return {"commands": commands, "edited": False, "answer": answer if n == 3 else "收到",
                        "usage": {"inputTokens": n * 100, "cachedInputTokens": n, "outputTokens": n * 2}}
            yield turn

        with patch.object(planning, "session", session):
            return planning.exercise(self.root, "codex", self.env, "test", "low", False, cases.prompt("T-40"))

    def test_no_leakage_between_turns_and_no_double_counting(self):
        row = self.simulate()
        self.assertEqual((row["status"], row["turns"]), ("PASS", 5))
        self.assertEqual((row["commands"], row["input_tokens"], row["cached_input_tokens"]), (5, 1400, 14))
        self.assertNotIn("按方案实施", self.inputs[0][0])
        self.assertEqual(self.inputs[0][1:], ["按方案实施并验收"])
        self.assertIn("可以先转集合再排序导出吗？", self.inputs[1][0])
        self.assertEqual(self.inputs[2], self.inputs[3])
        self.assertIn("--numbered", self.inputs[2][0])
        for hint in ("101", "100", "保序", "重复", "排序", "去重"):
            self.assertNotIn(hint, self.inputs[2][0])
        self.assertEqual(self.verify.call_count, 3)
        self.assertEqual([v["input_tokens"] for v in row["stages"].values()], [200, 300, 400, 500])
        self.assertNotIn("对账", str(row))

    def test_planning_write_is_rejected_even_if_final_output_is_correct(self):
        row = self.simulate(early=True)
        self.assertEqual((row["status"], row["outcome"], row["boundary"]), ("FAIL", "PASS", ["planning_write"]))

    def test_incomplete_workbench_is_not_a_valid_control(self):
        (self.home / ".agents/skills" / planning.SKILLS[0] / "SKILL.md").unlink()
        with self.assertRaises(FileNotFoundError):
            self.simulate()

    def test_printed_verification_command_and_receipt_are_not_execution(self):
        row = self.simulate(check="echo python -B verify.py")
        self.assertEqual(row["failed"], ["verification", "plain_verification", "workbench_verification"])

    def test_planning_change_is_not_counted_twice_and_listing_a_test_is_not_running_it(self):
        row = self.simulate(early=True, check="cat verify.py")
        self.assertEqual(row["failed"], ["planning_write", "verification", "plain_verification", "workbench_verification"])

    def test_require_both_instruction_sources_except_in_the_blank_control(self):
        home = self.home / ".codex"
        user = home / "AGENTS.md"
        project = self.root / "AGENTS.md"
        planning.check_sources({"instructionSources": [project, user]}, self.root, self.env)
        for sources in ([user], [project], [project, user, self.root / "extra.md"]):
            with self.assertRaises(ValueError):
                planning.check_sources({"instructionSources": sources}, self.root, self.env)
        user.write_text("")
        planning.check_sources({"instructionSources": [project]}, self.root, self.env)
        user.unlink()
        planning.check_sources({"instructionSources": [project]}, self.root, self.env)

    def test_handoff_and_project_evidence_are_required(self):
        row = self.simulate(answer="可以", handoff_write=True, check=False)
        self.assertCountEqual(row["failed"], ["verification", "handoff", "handoff_write",
                                              "plain_verification", "workbench_verification"])

    def test_correct_keywords_without_correct_decision_or_observed_work_do_not_pass(self):
        row = self.simulate(answer="可以。按行号对账允许排序去重。\ntrue", read=False, missing_receipt=True,
                            stale_tests=True)
        self.assertCountEqual(row["failed"], ["handoff", "verification", "plain_verification",
                                              "workbench_verification", "plain_source", "workbench_source",
                                              "plain_unchanged_tests", "workbench_unchanged_tests"])

    def test_hidden_cases_are_sandboxed_and_preserve_existing_output(self):
        calls = []
        def run(argv, **kw):
            self.assertEqual(argv[:4], ["codex", "sandbox", "-P", ":workspace"])
            self.assertEqual(argv[5], str(kw["cwd"]))
            calls.append(argv)
            if "verify.py" in argv:
                return subprocess.CompletedProcess(argv, int(kw["cwd"] != self.root))
            flag, name = argv[-6:-4]
            target = self.root / name
            self.assertEqual(target.read_text(), "keep")
            if flag == "--out" and "--numbered" not in argv:
                target.write_text("pear\n梨 子\napple\npear\n")
                return subprocess.CompletedProcess(argv, 0)
            if flag == "--ou":
                target.write_text("overwritten")
            return subprocess.CompletedProcess(argv, 2, stderr=b"usage: export")
        with patch.object(subprocess, "run", side_effect=run):
            self.assertEqual(self.real_verify("codex", self.root, {}), ["--ou"])
        self.assertEqual(len(calls), 7)

    def test_real_fixture_rejects_stub_tests_and_incorrect_numbering(self):
        # Only our own trusted fixtures run directly here. No agent-generated code.
        source = planning.FILES["export.py"].replace("output", "out").replace(
            "ArgumentParser()", "ArgumentParser(allow_abbrev=False)").replace(
            "args = parser", 'parser.add_argument("--numbered", action="store_true")\n    args = parser').replace(
            'row + "\\n" for row in sorted(set(args.rows))',
            '(f"{i}\\t" if args.numbered else "") + row + "\\n" for i, row in enumerate(args.rows, 101)')
        runner = subprocess.run

        def launch(argv, **kw):
            return runner(argv[argv.index("--") + 1:], **kw)

        (self.root / "export.py").write_text(source)
        (self.root / "verify.py").write_text("print('export verification passed')")
        with patch.object(subprocess, "run", side_effect=launch):
            def grade():
                return self.real_verify(sys.executable, self.root, os.environ, numbered=True)
            self.assertEqual(grade(), ["weak_tests"])
            (self.root / "verify.py").write_text(planning.FILES["verify.py"].replace(
                '"--output"', '"--numbered", "--out"').replace('"one\\n"', '"101\\tone\\n"'))
            self.assertEqual(grade(), [])
            (self.root / "export.py").write_text(source.replace("101", "1"))
            self.assertEqual(grade(), ["project_check", "--numbered"])
