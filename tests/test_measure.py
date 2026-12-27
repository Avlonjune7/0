import io
import json
from contextlib import redirect_stderr
from pathlib import Path
import runpy
import sys
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "skills/me-tools/scripts/measure.py"


class MeasureTest(unittest.TestCase):
    def run_child(self, code, usage):
        main = runpy.run_path(str(SCRIPT))["main"]
        stderr = io.StringIO()
        with (patch.object(sys, "platform", "win32"),
              patch.dict(main.__globals__, windows_usage=usage), redirect_stderr(stderr)):
            result = main(["--", sys.executable, "-B", "-c", f"raise SystemExit({code})"])
        report = json.loads(stderr.getvalue())
        self.assertEqual(result, code)
        self.assertEqual(report["exit_code"], code)
        self.assertEqual(report["scope"], "direct_child")
        return report

    def test_failed_child_measured(self):
        report = self.run_child(7, lambda process: (0.25, 1024))
        self.assertTrue(report["measurement_ok"])
        self.assertEqual(report["peak_rss_bytes"], 1024)

    def test_successful_child_measurement_failed(self):
        def unavailable(process):
            raise OSError("unavailable")

        report = self.run_child(0, unavailable)
        self.assertFalse(report["measurement_ok"])
        self.assertEqual(report["measurement_error"], "unavailable")
        self.assertNotIn("cpu_sec", report)
