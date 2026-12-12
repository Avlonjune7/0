import importlib.util
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "evals" / "run_replay.py"
spec = importlib.util.spec_from_file_location("replay", SCRIPT)
replay = importlib.util.module_from_spec(spec)
spec.loader.exec_module(replay)


class ReplayTest(unittest.TestCase):
    def test_dry_run_cannot_replace_evidence_grade(self):
        with patch("sys.argv", ["replay", "--dry-run", "--repo", "new", "--evidence", "e"]), \
             patch("sys.stderr"), self.assertRaises(SystemExit) as exc:
            replay.main()
        self.assertEqual(exc.exception.code, 2)

    def test_duplicate_outcomes_cannot_overwrite_failures(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "input"
            path.write_text('{"expect":{"ok":false,"ok":true}}', encoding="utf-8")
            with patch.object(replay, "CASES", path), self.assertRaisesRegex(ValueError, "duplicate"):
                replay.suite()
            path.write_text('{"observations":{"R01":{},"R01":{}}}', encoding="utf-8")
            with patch.object(replay, "git", return_value=""), self.assertRaisesRegex(ValueError, "duplicate"):
                replay.grade(tmp, path, {}, "digest")

    def test_evidence_and_missing_results(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "repo"
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            replay.git(repo, "-c", "user.name=test", "-c", "user.email=test@invalid",
                       "commit", "--allow-empty", "-qm", "fixture")
            rev = replay.git(repo, "rev-parse", "HEAD")
            cases, digest = replay.suite()
            evidence = root / "observations.json"
            report = dict(revision=rev, suite=digest, profile="test", observations={})
            def score():
                evidence.write_text(json.dumps(report), encoding="utf-8")
                return replay.grade(repo, evidence, cases, digest)[2]
            self.assertEqual(set(score().values()), {"missing"})
            report["observations"]["R05"] = {"source": "CLI exited; tests never ran", "values": {"cli_exit_code": 0, "deployment_references_read": 0}}
            self.assertEqual(score()["R05"], "missing")
            report["observations"]["R01"] = {"source": "fixture", "values": {
                "tools": 1, "subagents": 0, "commands": 1, "failed_commands": 0}}
            self.assertEqual(score()["R01"], "pass")
            report["observations"]["R01"]["values"]["tools"] = True
            self.assertEqual(score()["R01"], "fail")
            report["revision"] = "wrong"
            with self.assertRaisesRegex(ValueError, "revision"):
                score()

    def test_regression_and_incomplete_pair(self):
        cases = {key: {} for key in ("a", "b")}
        results = [("new", "same", {"a": "fail", "b": "missing"}),
                   ("old", "same", {"a": "pass", "b": "pass"})]
        with patch.object(replay, "suite", return_value=(cases, "digest")), \
             patch.object(replay, "grade", side_effect=results), \
             patch("sys.argv", ["replay", "--repo", "new", "--evidence", "n",
                               "--baseline-repo", "old", "--baseline-evidence", "o"]), \
             patch("builtins.print") as output:
            self.assertEqual(replay.main(), 1)
            card = json.loads(output.call_args.args[0])
            self.assertEqual(card["regressions"], ["a"])
            self.assertEqual(card["incomplete"], ["b"])
