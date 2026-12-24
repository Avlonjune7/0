import io
import sys
import unittest
from unittest.mock import patch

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
            required = {Probe.__module__}
        code = verify.check_suite(suite, required, stream)
        return code, stream.getvalue()

    def test_no_success_or_missing_required_coverage_fails_closed(self):
        for outcomes, required in [
            ((), set()),
            (("skipped",), set()),
            (("good",), {"test_missing_module"}),
            (("good", "skipped"), {f"{VerificationGateTest.__module__}.absent"}),
        ]:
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

    def test_package_prefixed_module_names_satisfy_gate(self):
        passed = {"tests.test_alpha.AlphaTest.test_one"}
        self.assertEqual(verify._satisfied(passed, {"tests.test_alpha"}), [])
        self.assertEqual(verify._satisfied(passed, {"test_alpha"}), [])
        self.assertEqual(verify._satisfied(passed, {"tests.test_alpha.AlphaTest.test_one"}), [])
        self.assertEqual(verify._satisfied(passed, {"tests.test_alpha.absent"}), ["tests.test_alpha.absent"])
        self.assertEqual(verify._satisfied(passed, {"test_alpha_other"}), ["test_alpha_other"])
        self.assertEqual(verify._satisfied({"test_alpha.AlphaTest.test_one"}, {"tests.test_alpha"}), [])
        self.assertEqual(verify._satisfied(passed, {"tests.test_alpha.AlphaTest.test_two"}),
                         ["tests.test_alpha.AlphaTest.test_two"])

    def test_parallel_results_require_success_across_all_modules(self):
        passed = verify.Outcome({"test_alpha.AlphaTest.test_one"}, 1, 0, "")
        for other, expected in [
            (verify.Outcome({"test_beta.BetaTest.test_two"}, 2, 1, ""), 0),
            (verify.Outcome(set(), 1, 1, ""), 1),
            (verify.Outcome({"test_beta.BetaTest.test_two"}, 2, 0, "worker failed\n"), 1),
        ]:
            with self.subTest(other=other):
                stream = io.StringIO()
                code = verify.summarize([passed, other], {"test_alpha", "test_beta"}, stream, 1.0)
                self.assertEqual(code, expected)
                output = stream.getvalue()
                if expected:
                    self.assertNotIn("OK", output)
                    self.assertIn(other.failure or "test_beta", output)
                else:
                    self.assertIn("Ran 3 tests", output)
                    self.assertIn("OK (skipped=1)", output)

    def test_partition_balances_independent_cases_and_preserves_class_fixtures_and_errors(self):
        class WithFixture(unittest.TestCase):
            @classmethod
            def setUpClass(cls):
                pass

            def test_a(self):
                pass

            def test_b(self):
                pass

        class Independent(unittest.TestCase):
            def test_1(self):
                pass

            def test_2(self):
                pass

        loader = unittest.TestLoader()
        with patch.object(sys, "path", [str(verify.ROOT / "tests"), *sys.path]):
            err_suite = loader.loadTestsFromNames(["test_verification_gate.MissingTest"])
        self.assertEqual(len(loader.errors), 1)
        suite = unittest.TestSuite([
            WithFixture("test_a"),
            WithFixture("test_b"),
            Independent("test_1"),
            Independent("test_2"),
            err_suite,
            type("CustomSuite", (unittest.TestSuite,), {})(),
        ])
        groups = verify.split_suite(suite, max_buckets=3)
        self.assertEqual(len(groups), 3)
        self.assertEqual(sum(g.countTestCases() for g in groups), 5)
        fixture_buckets = [g for g in groups if any(isinstance(t, WithFixture) for t in g)]
        self.assertEqual(len(fixture_buckets), 1)
        failures = [verify.run_suite(g).failure for g in groups]
        self.assertTrue(any("MissingTest" in f for f in failures))


if __name__ == "__main__":
    unittest.main()
