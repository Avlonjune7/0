import json
import os
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from evals import compare, history, run


class HistoryTests(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.root = self.home / ".local/share/agent-workstation/0/reports/evals"
        self.enterContext(patch.object(history, "ROOT", self.root))
        self.enterContext(patch.dict(os.environ, HOME=str(self.home), CODEX_HOME=str(self.home / ".codex")))
        self.row = {
            "batch_id": "a" * 32,
            "case": "T-21",
            "suite": "e" * 64,
            "status": "FAIL",
            "failed": ["learn_evidence"],
            "evidence": {"learn_evidence": "missing"},
            "client": "codex 1",
            "model": "fixed",
            "effort": "low",
            "jobs": 1,
            "plan_count": 1,
            "seconds": 1,
            "batch_seconds": 2,
            "recorded_at": 10,
            "discovery": "default",
            "omit_skill_descriptions": None,
            "global_sha256": "b" * 64,
            "profile_sha256": "c" * 64,
        }
        self.path = self.root / (self.row["batch_id"] + ".jsonl")

    def test_concurrent_idempotent_import_retains_retests_and_conflicts(self):
        with ThreadPoolExecutor(4) as pool:
            self.assertEqual(sum(pool.map(history.save, [[self.row]] * 8)), 1)
        self.assertEqual(self.path.stat().st_mode & 0o077, 0)
        self.assertTrue(history.save([{**self.row, "batch_id": "d" * 32}]))
        with self.assertRaises(ValueError):
            history.save([{**self.row, "seconds": 2}])
        self.assertEqual(compare.read(self.path), [self.row])
        self.assertEqual(len(list(self.root.iterdir())), 2)

    def test_import_rejects_raw_data_mixed_batches_and_bad_identifiers(self):
        path = self.home / "input.jsonl"

        def attempt(code, *rows):
            path.write_text("".join(json.dumps(row) + "\n" for row in rows))
            proc = subprocess.run([sys.executable, "-B", history.__file__, path], capture_output=True, check=False)
            self.assertEqual(proc.returncode, code, proc.stderr)
            self.assertNotIn(b"private", proc.stderr + proc.stdout)
            return proc.stdout

        for change in (
            {"batch_id": "../private"},
            {"response": "private"},
            {"suite": "private"},
            {"evidence": {"read": "private"}},
            {"model": "private/path"},
            {"commands": "private"},
            {"profile_sha256": "private"},
            {"recorded_at": False},
            {"plan_count": 2},
        ):
            attempt(1, {**self.row, **change})
        pair = {**self.row, "plan_count": 2}
        attempt(1, pair, {**pair, "profile_sha256": "f" * 64})
        stage = {"seconds": 1, "commands": 1, "input_tokens": 10, "cached_input_tokens": 5, "output_tokens": 1}
        attempt(1, {**self.row, "case": "T-40", "stages": {"plain": {**stage, "reply": "private"}}})
        self.assertFalse(self.root.exists())
        self.assertIn(b"1", attempt(0, self.row))
        self.assertIn(b"0", attempt(0, self.row))
        # A failed delivery can leave no legible Git state. Keep that failure.
        lost = {**self.row, "batch_id": "c" * 32, "case": "T-67", "committed": None, "failed": ["git"]}
        self.assertIn(b"1", attempt(0, lost))

    def test_lookup_is_read_only_and_requires_all_conditions(self):
        def lookup(*jobs, **changes):
            with redirect_stdout(StringIO()) as output:
                history.lookup({**self.row, **changes}, jobs or [(self.row["case"], self.row["suite"])])
            return output.getvalue()

        self.assertEqual(lookup(), "")
        self.assertFalse(self.root.exists())
        history.save([self.row])
        self.assertIn("同条件", lookup())
        self.assertIn("T-21/FAIL", lookup())
        self.assertEqual(lookup(("T-68", self.row["suite"])), "")
        self.assertIn("仅参考", lookup(("T-21", "a" * 64)))
        self.assertIn("仅参考", lookup(*[("T-21", self.row["suite"])] * 2))
        for field in (*compare.SETTINGS, "global_sha256", "profile_sha256"):
            self.assertIn("仅参考", lookup(**{field: "changed"}))
        self.assertIn("仅参考", lookup(recorded_at=9))
        self.path.write_text("invalid")
        with redirect_stderr(StringIO()) as errors:
            self.assertEqual(lookup(), "")
        self.assertIn("无法核验", errors.getvalue())

    def test_missing_or_redirected_inputs_cannot_match(self):
        self.assertIsNone(history.profile("codex", ["0-audit"]))
        package = self.home / ".agents/skills/0-audit"
        package.mkdir(parents=True)
        (package / "SKILL.md").touch()
        self.assertIsNone(history.profile("codex", ["0-audit"]))
        (package / "linked.md").symlink_to(package / "SKILL.md")
        self.assertIsNone(history.profile("codex", ["0-audit"]))
        self.root.parent.mkdir(parents=True)
        self.root.symlink_to(package, target_is_directory=True)
        with self.assertRaises(ValueError):
            history.save([self.row])
        with redirect_stderr(StringIO()) as error:
            history.lookup(self.row, [("T-21", self.row["suite"])])
        self.assertIn("跳过", error.getvalue())
        self.assertFalse(list(package.glob("*.jsonl")))

    def test_cli_checks_deployed_files_and_never_substitutes_history_for_run(self):
        for name in run.skill_catalog.SKILLS:
            location = self.home / ".agents/skills" / name / "SKILL.md"
            location.parent.mkdir(parents=True)
            location.touch()
        agents = self.home / ".codex/agents"
        agents.mkdir(parents=True)
        (agents / "reviewer.toml").touch()
        global_file = agents.parent / "AGENTS.md"
        global_file.write_text("sample")
        args = ["T-21", "--model", "fixed", "--expect-global", str(global_file)]
        with (
            patch.object(run.shutil, "which", return_value="codex"),
            patch.object(subprocess, "check_output", return_value=b"1"),
            patch.object(run, "trial", return_value={"status": "PASS"}) as trial,
            redirect_stdout(StringIO()) as output,
        ):
            self.assertEqual(run.main(args), 0)
            self.assertEqual(run.main([*args, "--history"]), 0)
            self.assertIn("同条件", output.getvalue())
            location.write_text("changed")
            self.assertEqual(run.main([*args, "--history"]), 0)
            self.assertIn("仅参考", output.getvalue())
            self.assertEqual(trial.call_count, 1)
            location.write_text("")
            self.assertEqual(run.main(args), 0)
            self.assertEqual(trial.call_count, 2)
            self.assertEqual(len(list(self.root.iterdir())), 2)
            with patch.object(history, "profile", side_effect=["a" * 64, "b" * 64]):
                self.assertEqual(run.main(args), 0)
            self.assertIsNone(json.loads(output.getvalue().splitlines()[-1])["profile_sha256"])
            with patch.object(history, "save", side_effect=OSError("private")), redirect_stderr(StringIO()):
                self.assertEqual(run.main(args), 2)
            self.assertEqual(json.loads(output.getvalue().splitlines()[-1])["status"], "PASS")
