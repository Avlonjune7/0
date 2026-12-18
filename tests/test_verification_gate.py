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

    def test_parallel_results_require_success_across_all_groups(self):
        passed = verify.Outcome({"first"}, 1, 0, "")
        for other, expected in [
            (verify.Outcome({"second"}, 2, 1, ""), 0),
            (verify.Outcome(set(), 1, 1, ""), 1),
            (verify.Outcome({"second"}, 2, 0, "worker failed\n"), 1),
        ]:
            with self.subTest(other=other):
                stream = io.StringIO()
                code = verify.summarize([passed, other], {"first", "second"}, stream, 1.0)
                self.assertEqual(code, expected)
                output = stream.getvalue()
                if expected:
                    self.assertNotIn("OK", output)
                    self.assertIn(other.failure or "second", output)
                else:
                    self.assertIn("Ran 3 tests", output)
                    self.assertIn("OK (skipped=1)", output)

    def test_partition_preserves_discovered_cases_and_loader_errors(self):
        loader = unittest.TestLoader()
        with patch.object(sys, "path", [str(verify.ROOT / "tests"), *sys.path]):
            suite = loader.loadTestsFromNames([
                "test_sync_upload.SyncUploadTests.test_full_sync_lifecycle_and_guards",
                "test_sync_upload.SyncUploadTests.test_repository_catalog_survives_back_sync",
                "test_deploy_audit_stats.DeployAuditStatsTest.test_audit_passes_on_repository_skills",
                "test_deploy_audit_stats.DeployAuditStatsTest.test_deploy_syncs_and_check_passes_with_backup_cleanup",
                "test_verification_gate.VerificationGateTest.test_optional_skip_does_not_hide_success",
                "test_verification_gate.MissingTest",
            ])
        self.assertEqual(len(loader.errors), 1)
        original = [case for group in suite for case in group]
        groups = verify.split_suite(suite)
        self.assertEqual([group.countTestCases() for group in groups], [1, 1, 1, 1, 2])
        self.assertEqual([case for group in groups for case in group], original)
        self.assertIn("MissingTest", verify.run_suite(groups[-1]).failure)

    def test_session_and_maintenance_cases_share_one_worker(self):
        names = [
            "test_learn_timeline.TimelineTest.test_no_fallback_and_partial_logs",
            "test_project_sessions.ProjectSessionsTest.test_project_boundary_and_cwd_change",
            "test_maintain.MaintainTest.test_remote_comparison_does_not_publish_or_fetch",
        ]
        with patch.object(sys, "path", [str(verify.ROOT / "tests"), *sys.path]):
            suite = unittest.TestLoader().loadTestsFromNames(names)
        custom = type("CustomSuite", (unittest.TestSuite,), {"__module__": "test_maintain"})()
        suite.addTest(custom)
        groups = verify.split_suite(suite)
        self.assertEqual(len(groups), 6)
        self.assertEqual([case.id() for case in groups[-2]], names)
        self.assertEqual(list(groups[-1]), [custom])
        self.assertEqual(sum(group.countTestCases() for group in groups), len(names))
