"""Run the portable verification template like a project installed outside this repo."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


TEMPLATE = Path(__file__).resolve().parents[1] / "skills/me-tools/assets/verify.py"


class ProjectVerifyTest(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(TemporaryDirectory(prefix="verify demo "))
        self.root = Path(folder).resolve() / "sample"
        self.entry = self.root / "scripts/verify.py"
        self.entry.parent.mkdir(parents=True)

    def run_checks(self, *checks):
        source = TEMPLATE.read_text(encoding="utf-8")
        if checks:
            source = source.replace("CHECKS = [", f"CHECKS = [{', '.join(map(repr, checks))},", 1)
        self.entry.write_text(source, encoding="utf-8")
        return subprocess.run(
            [sys.executable, "-B", str(self.entry)], cwd=self.root.parent,
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )

    def test_empty_and_missing_checks_fail_closed(self):
        self.assertNotEqual(self.run_checks().returncode, 0)
        result = self.run_checks(("lint", ["./absent-check-tool"]))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("lint", result.stderr)

    def test_rejects_bad_result_and_stops_before_next_check_then_accepts_fix(self):
        order = self.root / "order.txt"
        order.write_text("charged twice", encoding="utf-8")
        checks = [
            ("order", [sys.executable, "-c", "from pathlib import Path; import sys; "
                       "sys.exit(0 if Path('order.txt').read_text() == 'charged once' else 7)"]),
            ("build", [sys.executable, "-c", "from pathlib import Path; Path('built').touch()"]),
        ]
        result = self.run_checks(*checks)
        self.assertEqual(result.returncode, 7)
        self.assertIn("order", result.stderr)
        self.assertFalse((self.root / "built").exists())
        order.write_text("charged once", encoding="utf-8")
        result = self.run_checks(*checks)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.root / "built").is_file())
