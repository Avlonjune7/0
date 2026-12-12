import io
import unittest

from scripts import verify


class VerificationGateTest(unittest.TestCase):
    def run_gate(self, *outcomes, required=None):
        class Probe(unittest.TestCase):
            def good(self):
                pass

            def skipped(self):
                self.skipTest("no coverage")

            def broken(self):
                self.fail("real failure")

        stream = io.StringIO()
        suite = unittest.TestSuite(Probe(name) for name in outcomes)
        if required is None:
            required = {Probe("good").id()}
        else:
            prefix = Probe("good").id().rsplit(".", 1)[0]
            required = {f"{prefix}.{name}" for name in required}
        code = verify.check_suite(suite, required, stream)
        return code, stream.getvalue()

    def test_no_success_or_missing_required_coverage_fails_closed(self):
        for outcomes, required in [((), set()), (("skipped",), set()), (("good",), {"absent"}),
                                   (("good", "skipped"), {"skipped"})]:
            with self.subTest(outcomes=outcomes):
                code, output = self.run_gate(*outcomes, required=required)
                self.assertNotEqual(code, 0)
                self.assertIn("FAIL", output)
                self.assertNotIn("OK", output)

    def test_real_failure_survives_another_success(self):
        code, output = self.run_gate("broken", "good")
        self.assertNotEqual(code, 0)
        self.assertIn("real failure", output)

    def test_optional_skip_does_not_hide_success(self):
        code, output = self.run_gate("skipped", "good")
        self.assertEqual(code, 0, output)
