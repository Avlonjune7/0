"""Run the repository gates. Empty discovery or missing mandatory coverage cannot pass."""
from concurrent.futures import ProcessPoolExecutor
import io
import os
from pathlib import Path
import subprocess
import sys
import time
from typing import NamedTuple
import unittest

ROOT = Path(__file__).resolve().parents[1]
# A green result from unrelated tests cannot stand in for any of these gates.
REQUIRED = {
    "test_bootstrap.BootstrapTest.test_entry",
    "test_installer.InstallerTest.test_revert_and_recheck_on_health_failure",
    "test_installer_pull.InstallerPullTest.test_redirect_never_forwards_token",
    "test_installer_pull.InstallerPullTest.test_signed_release",
    "test_git_guard.GitGuardTest.test_parser_failure_returns_explicit_deny_without_payload",
    "test_git_guard.GitGuardTest.test_blocked_codex",
    "test_git_guard.GitGuardTest.test_blocked_agy",
    "test_git_guard.GitGuardTest.test_allowed_produces_no_decision",
    "test_project_verify.ProjectVerifyTest.test_empty_and_missing_checks_fail_closed",
    "test_baseline_snapshot.CommandMeasurementTest.test_real_cpu_and_peak_with_child_output",
    "test_baseline_snapshot.CommandMeasurementTest.test_failure_and_launch_error_stay_distinct",
    "test_install.InstallTest.test_invalid_baseline_is_preserved_and_atomic_failure_leaves_no_temp",
    "test_install.InstallTest.test_explicit_revision_must_resolve_to_a_commit",
    "test_learn_timeline.TimelineTest.test_chain_stats_separates_main_subagents_and_merges_wall_clock",
    "test_replay.ReplayTest.test_evidence_and_missing_results",
    "test_replay.ReplayTest.test_dry_run_cannot_replace_evidence_grade",
    "test_replay.ReplayTest.test_duplicate_outcomes_cannot_overwrite_failures",
    "test_replay.ReplayTest.test_subset_selection_by_scope_and_case",
    "test_replay.ReplayTest.test_global_selection_and_diagnostics",
    "test_install.InstallTest.test_codex_guard_repair_keeps_personal_matcher_and_custom_settings",
    "test_scoped_deploy.CommittedSourceTests.test_only_committed_snapshot_is_installed_and_base_cannot_override_edits",
    "test_scoped_deploy.ScopedDeployTests.test_conflict_keeps_local_files_and_updates_independent_skills",
    "test_deploy_audit_stats.DeployAuditStatsTest.test_deploy_and_audit_handle_retired_skill_directories",
    "test_stats_diagnostics.TestStatsDiagnostics.test_child_project_and_command_mirrors",
    "test_stats_diagnostics.TestStatsDiagnostics.test_incomplete_fork_excluded_from_trend",
    "test_scoped_deploy.ScopedDeployTests.test_preview_reports_summary_and_scoped_cli_preserves_neighbors",
    "test_scoped_deploy.ScopedDeployTests.test_cli_recheck_retains_disappearing_default_target",
    "test_scoped_deploy.ScopedDeployTests.test_combined_deploy_stops_on_early_drift_and_detects_late_drift",
    "test_scoped_deploy.ScopedDeployTests.test_only_source_is_reused_and_only_within_one_deployment",
    "test_scoped_deploy.CommittedSourceTests.test_revision_pins_the_preview_across_a_head_change",
    "test_learn_timeline.TimelineTest.test_batch_reports_each_unmatched_range_without_expanding_scope",
    "test_maintain.MaintainTest.test_preview_distinguishes_drift_from_errors_and_never_writes",
    "test_maintain.MaintainTest.test_remote_comparison_does_not_publish_or_fetch",
    "test_scoped_deploy.ScopedDeployTests.test_same_skill_junction_is_kept_and_written_once",
    "test_scoped_deploy.ScopedDeployTests.test_wrong_skill_outside_and_nested_links_block_the_whole_batch",
    "test_scoped_deploy.ScopedDeployTests.test_interrupted_backup_blocks_all_writes",
    "test_scoped_deploy.ScopedDeployTests.test_invalid_default_root_blocks_other_writes",
    "test_scoped_deploy.ScopedDeployTests.test_parent_link_requires_selected_physical_root",
    "test_scoped_deploy.ScopedDeployTests.test_failed_swap_restores_original_and_removes_owned_staging",
    "test_scoped_deploy.ScopedDeployTests.test_catalog_rejects_invalid_scopes",
    "test_stats_diagnostics.TestStatsDiagnostics.test_nonzero_classes_and_repeat_scope",
    "test_trigger_eval.TriggerEvalTest.test_grades_only_complete_labels_and_continues_after_invalid_responses",
    "test_trigger_eval.TriggerEvalTest.test_parallel_requests_keep_order_and_bound_failures",
    "test_verification_gate.VerificationGateTest.test_no_success_or_missing_required_coverage_fails_closed",
    "test_deploy_audit_stats.DeployAuditStatsTest.test_manual_skill_requires_explicit_disable",
    "test_deploy_audit_stats.DeployAuditStatsTest.test_audit_passes_on_repository_skills",
    "test_deploy_audit_stats.DeployAuditStatsTest.test_audit_requires_root_readme_even_if_references_disappear",
    "test_deploy_audit_stats.DeployAuditStatsTest.test_audit_reports_char_stats_without_enforcing_char_limits",
    "test_trigger_eval.TriggerEvalTest.test_docs_routing",
    "test_docs_sync.DocsSyncTest.test_orders_omissions_and_stale_content",
    "test_docs_sync.DocsSyncTest.test_contract_and_config_changes_require_documentation",
    "test_trigger_eval.TriggerEvalTest.test_requires_explicit_eval_model",
}


class GateResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.passed = set()

    def addSuccess(self, test):
        super().addSuccess(test)
        self.passed.add(test.id())


class Outcome(NamedTuple):
    passed: set[str]
    count: int
    skipped: int
    failure: str


def run_suite(suite):
    report = io.StringIO()
    result = unittest.TextTestRunner(
        stream=report, verbosity=0, buffer=True, resultclass=GateResult,
    ).run(suite)
    return Outcome(result.passed, result.testsRun, len(result.skipped),
                   "" if result.wasSuccessful() else report.getvalue())


def summarize(outcomes, required, stream, elapsed):
    passed = set().union(*(o.passed for o in outcomes))
    missing = sorted(required - passed)
    for outcome in outcomes:
        if outcome.failure:
            stream.write(outcome.failure)
    if not passed or missing:
        print("FAIL 未通过必验项：" + (", ".join(missing) or "没有实际通过的测试"), file=stream)
        return 1
    if any(o.failure for o in outcomes):
        return 1
    skipped = sum(o.skipped for o in outcomes)
    print(f"Ran {sum(o.count for o in outcomes)} tests in {elapsed:.3f}s", file=stream)
    print(f"OK (skipped={skipped})" if skipped else "OK", file=stream)
    return 0


def split_suite(suite):
    # Only split cases with independent temp directories. Keep custom suites intact.
    audit, deploy, sessions, docs_sync, scoped_deploy, install, rest = (unittest.TestSuite() for _ in range(7))
    isolated_modules = {
        "test_docs_sync": docs_sync,
        "test_scoped_deploy": scoped_deploy,
        "test_install": install,
    }

    def assign(test):
        if type(test) is unittest.TestSuite:
            for child in test:
                assign(child)
        elif test.__class__.__module__ == "test_deploy_audit_stats":
            target = audit if ".test_audit_" in test.id() else deploy
            target.addTest(test)
        elif isinstance(test, unittest.TestCase) and test.__class__.__module__ in (
            "test_learn_timeline", "test_project_sessions", "test_maintain",
        ):
            sessions.addTest(test)
        elif isinstance(test, unittest.TestCase) and test.__class__.__module__ in isolated_modules:
            isolated_modules[test.__class__.__module__].addTest(test)
        else:
            rest.addTest(test)

    assign(suite)
    optional = tuple(g for g in (docs_sync, scoped_deploy, install, sessions) if g.countTestCases())
    return (audit, deploy, *optional, rest)


def check_suite(suite, required, stream, *, parallel=False):
    start = time.perf_counter()
    if parallel:
        *isolated, rest = split_suite(suite)
        with ProcessPoolExecutor(max_workers=len(isolated)) as pool:
            jobs = [pool.submit(run_suite, group) for group in isolated]
            outcomes = [run_suite(rest), *(job.result() for job in jobs)]
    else:
        outcomes = [run_suite(suite)]
    return summarize(outcomes, required, stream, time.perf_counter() - start)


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
    return check_suite(suite, REQUIRED, sys.stderr, parallel=True)


if __name__ == "__main__":
    sys.exit(main())
