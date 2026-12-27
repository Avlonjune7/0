"""Exercise one task across repeated checks, added skills and changed inputs."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import zipfile

with patch.object(sys, "path", [str(Path(__file__).resolve().parents[1] / "skills/me-tools/scripts"), *sys.path]):
    from delivery import evaluation, gate


class ReuseTest(unittest.TestCase):
    def setUp(self):
        home = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.root = home / "example"
        self.root.mkdir()
        self.log = home / "calls"
        (self.root / "verify.py").write_text(
            "import sys\nwith open('../calls','a') as f: print(sys.argv[1], file=f)\n")
        (self.root / "README.md").write_text("# Example")
        (self.root / ".gitignore").write_text("*.zip\n")
        for args in (["init", "-q"], ["add", "."],
                     ["-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "base"]):
            subprocess.run(["git", *args], cwd=self.root, check=True,
                           env=dict(os.environ, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull))
        self.verify = [sys.executable, "-B", "verify.py", "verify"]
        self.policy = dict(verify=self.verify, archives=[], expect=[], forbid=[])
        self.task = {}

    def start(self, *skills):
        gate.start(self.root, self.policy, self.task, set(skills), "owner", False, lambda _: None)

    def check(self, result="PASS", scan=False):
        gate.invalidate(self.task)
        self.task = json.loads(json.dumps(self.task))
        evaluation.check(self.root, self.policy, self.task, scan_only=scan)
        self.assertEqual(self.task["result"], result, self.task.get("fail"))
        if result == "PASS":
            gate.guard(self.root, self.policy, self.task)

    def calls(self):
        return self.log.read_text().splitlines()

    def test_lazy_docs_preserves_flags_and_reports_changes_before_registration(self):
        (self.root / "cli.py").write_text('flag = "--old"')
        (self.root / "README.md").write_text("use --old")
        subprocess.run(["git", "add", "."], cwd=self.root, check=True)
        subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "cli"],
                       cwd=self.root, check=True, env=dict(os.environ, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull))
        self.start("me-tools")
        self.assertNotIn("metrics", self.task)
        (self.root / "cli.py").write_text('flag = "--new"')
        (self.root / "README.md").write_text("still use --old")
        subprocess.run(["git", "add", "."], cwd=self.root, check=True)
        self.start("me-docs")
        self.check("REVIEW")
        self.assertIn("原文", str(self.task["review"]))
        self.assertIn("--old", str(self.task["review"]))

    def test_extension_rechecks_rules_and_runs_only_missing_commands(self):
        self.policy["browser"] = [*self.verify[:-1], "browser"]
        self.start("me-tools")
        self.check()
        self.start("me-ui", "me-docs")
        with self.assertRaises(ValueError):
            gate.guard(self.root, self.policy, self.task)
        with patch.object(evaluation.checks, "check", return_value=([], [])) as rules:
            self.check("READY", scan=True)
            self.check()
            self.assertEqual(rules.call_count, 2)
        self.assertTrue(self.task["runs"]["verify"]["reused"])
        self.assertEqual(self.calls(), ["verify", "browser"])
        with patch.object(evaluation.checks, "check", return_value=(["regression"], [])):
            self.check("FAIL")
        with patch.object(evaluation.checks, "check", return_value=([], [])):
            self.check()
        self.assertEqual(self.calls(), ["verify", "browser", "browser", "verify"])

    def test_extra_commands_deduplicated_but_baseline_independent(self):
        self.policy.update(benchmark=self.verify, extra=[self.verify, [*self.verify[:-1], "second"]])
        self.start("0-optimize")
        evaluation.baseline(self.root, self.policy, self.task)
        self.check()
        self.assertEqual(len(self.task["runs"]), 4)
        self.assertEqual(self.calls(), ["verify", "verify", "second"])
        self.task["runs"].pop("verify:2")
        with self.assertRaises(ValueError):
            gate.guard(self.root, self.policy, self.task)

    def test_receipt_rejects_edited_logs_and_stale_inputs(self):
        self.start("me-tools")
        self.check()
        self.task["runs"]["verify"]["seconds"] = -1
        with self.assertRaises(ValueError):
            gate.guard(self.root, self.policy, self.task)
        self.check()
        (self.root / "README.md").write_text("# New")
        self.check()
        subprocess.run(["git", "add", "."], cwd=self.root, check=True)
        self.check()
        self.assertEqual(self.calls(), ["verify"] * 4)

    def test_changed_packages_cannot_reuse(self):
        self.policy["archives"] = ["dist.zip"]
        self.start("me-tools")
        for data in ("first", "second"):
            with zipfile.ZipFile(self.root / "dist.zip", "w") as archive:
                archive.writestr("example", data)
            self.check()
        self.assertEqual(self.calls(), ["verify", "verify"])

    def test_untracked_code_is_not_an_automatic_command_or_fixed_assertion(self):
        (self.root / "scripts").mkdir()
        (self.root / "scripts/verify.py").write_text("raise AssertionError()")
        self.task["automatic"] = self.policy = {}
        self.start("me-tools")
        self.assertEqual(self.policy["verify"][-1], "verify.py")
        self.assertIn("scripts/verify.py", self.task["before"]["files"])
        self.policy["expect"] = [["scripts/verify.py", "AssertionError"]]
        self.task["rules"] = evaluation.fingerprint(self.policy)
        self.check("FAIL")
        self.assertIn("缺少受检文件", str(self.task["fail"]))
