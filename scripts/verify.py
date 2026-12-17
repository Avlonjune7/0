"""Run the repository gates. Empty discovery or missing mandatory coverage cannot pass."""
import io
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
# A green result from unrelated tests cannot stand in for any of these gates.
REQUIRED = {
    "test_git_guard.GitGuardTest.test_blocked_codex",
    "test_git_guard.GitGuardTest.test_blocked_agy",
    "test_git_guard.GitGuardTest.test_allowed_produces_no_decision",
    "test_project_verify.ProjectVerifyTest.test_empty_and_missing_checks_fail_closed",
    "test_replay.ReplayTest.test_evidence_and_missing_results",
    "test_replay.ReplayTest.test_dry_run_cannot_replace_evidence_grade",
    "test_replay.ReplayTest.test_duplicate_outcomes_cannot_overwrite_failures",
    "test_sync_upload.SyncUploadTests.test_full_sync_lifecycle_and_guards",
    "test_sync_upload.SyncUploadTests.test_repository_catalog_survives_back_sync",
    "test_scoped_deploy.ScopedDeployTests.test_preview_reports_summary_and_scoped_cli_preserves_neighbors",
    "test_scoped_deploy.ScopedDeployTests.test_same_skill_junction_is_kept_and_written_once",
    "test_scoped_deploy.ScopedDeployTests.test_wrong_skill_outside_and_nested_links_block_the_whole_batch",
    "test_scoped_deploy.ScopedDeployTests.test_interrupted_backup_blocks_all_writes",
    "test_scoped_deploy.ScopedDeployTests.test_invalid_default_root_blocks_other_writes",
    "test_scoped_deploy.ScopedDeployTests.test_parent_link_requires_selected_physical_root",
    "test_scoped_deploy.ScopedDeployTests.test_failed_swap_restores_original_and_removes_owned_staging",
    "test_scoped_deploy.ScopedDeployTests.test_catalog_rejects_invalid_scopes",
    "test_stats_diagnostics.TestStatsDiagnostics.test_nonzero_classes_and_repeat_scope",
    "test_trigger_eval.TriggerEvalTest.test_grades_only_complete_labels_and_continues_after_invalid_responses",
    "test_verification_gate.VerificationGateTest.test_no_success_or_missing_required_coverage_fails_closed",
    "test_deploy_audit_stats.DeployAuditStatsTest.test_audit_passes_on_repository_skills",
    "test_deploy_audit_stats.DeployAuditStatsTest.test_audit_requires_root_readme_even_if_references_disappear",
    "test_deploy_audit_stats.DeployAuditStatsTest.test_audit_checks_same_triggers_on_both_targets",
    "test_trigger_eval.TriggerEvalTest.test_docs_routing",
}


class GateResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.passed = set()

    def addSuccess(self, test):
        super().addSuccess(test)
        self.passed.add(test.id())


def check_suite(suite, required, stream):
    report = io.StringIO()
    result = unittest.TextTestRunner(
        stream=report, verbosity=0, buffer=True, resultclass=GateResult,
    ).run(suite)
    missing = sorted(required - result.passed)
    if not result.wasSuccessful() or (result.passed and not missing):
        stream.write(report.getvalue())
    if not result.passed or missing:
        print("FAIL 未通过必验项：" + (", ".join(missing) or "没有实际通过的测试"), file=stream)
        return 1
    return 0 if result.wasSuccessful() else 1


def main() -> int:
    try:
        lint = subprocess.run(
            ["uvx", "ruff@0.17.7", "check", "--no-cache", "--select", "F811,F821", "."],
            cwd=ROOT, check=False,
        )
    except FileNotFoundError:
        sys.exit("未找到 uvx，请先安装 uv。")
    if lint.returncode:
        return lint.returncode
    os.chdir(ROOT)
    os.environ["PYTHONUTF8"] = "1"
    sys.path.insert(0, str(ROOT))
    suite = unittest.TestLoader().discover(str(ROOT / "tests"))
    return check_suite(suite, REQUIRED, sys.stderr)


if __name__ == "__main__":
    sys.exit(main())
