import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

WORKSPACE = Path(__file__).resolve().parents[1]


def load_module(name: str, rel_path: str):
    path = WORKSPACE / rel_path
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


deploy_mod = load_module("deploy_mod", "scripts/deploy.py")
audit_mod = load_module("audit_mod", "skills/0-learn/scripts/audit_skills.py")
stats_mod = load_module("stats_mod", "skills/0-learn/scripts/stats.py")


def run_stats(sessions_dir: Path, *args: str, thread_id: str | None = None) -> str:
    env = os.environ.copy()
    if thread_id is None:
        env.pop("CODEX_THREAD_ID", None)
    else:
        env["CODEX_THREAD_ID"] = thread_id
    return subprocess.run(
        [sys.executable, "-B", stats_mod.__file__, "--sessions-dir", str(sessions_dir), *args],
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    ).stdout


class DeployAuditStatsTest(unittest.TestCase):
    def test_audit_passes_on_repository_skills(self):
        self.assertEqual(audit_mod.audit(WORKSPACE / "skills"), [])

    def test_audit_detects_missing_trigger_keyword_and_size_limit(self):
        with TemporaryDirectory(prefix="audit-test-") as tmp:
            root = Path(tmp)
            deploy_mod.deploy(targets=[root], check=False)
            me_ui = root / "me-ui" / "SKILL.md"
            me_ui.write_text("---\nname: me-ui\ndescription: short desc without keywords\n---\n" + ("line\n" * 35), encoding="utf-8")
            errors = audit_mod.audit(root)
            self.assertTrue(any("exceeds limit" in e for e in errors))
            self.assertTrue(any("missing trigger keyword" in e for e in errors))

    def test_deploy_fails_on_missing_explicit_target(self):
        with TemporaryDirectory(prefix="deploy-missing-") as tmp:
            missing = Path(tmp) / "does-not-exist"
            self.assertEqual(deploy_mod.deploy(targets=[missing], check=True), 1)
            self.assertEqual(deploy_mod.deploy(targets=[missing], check=False), 1)

    def test_deploy_syncs_and_check_passes_with_backup_cleanup(self):
        with TemporaryDirectory(prefix="deploy-sync-") as tmp:
            target = Path(tmp)
            self.assertEqual(deploy_mod.deploy(targets=[target], check=True), 1)
            self.assertEqual(deploy_mod.deploy(targets=[target], check=False), 0)
            self.assertEqual(deploy_mod.deploy(targets=[target], check=True), 0)
            # Modify one file and verify re-deploy replaces it and leaves no .bak/.tmp
            (target / "me-ui" / "SKILL.md").write_text("corrupted", encoding="utf-8")
            self.assertEqual(deploy_mod.deploy(targets=[target], check=True), 1)
            self.assertEqual(deploy_mod.deploy(targets=[target], check=False), 0)
            self.assertEqual(deploy_mod.deploy(targets=[target], check=True), 0)
            leftovers = [p.name for p in target.iterdir() if p.name.startswith(".")]
            self.assertEqual(leftovers, [])

    def test_stats_measures_peak_context_and_failed_commands(self):
        with TemporaryDirectory(prefix="stats-test-") as tmp:
            log = Path(tmp) / "rollout-2026-11-29T22-00-00-test.jsonl"
            events = [
                {"type": "turn_context", "payload": {"cwd": "D:/project/demo"}},
                {"type": "response_item", "payload": {"type": "custom_tool_call", "name": "exec"}},
                {"type": "response_item", "payload": {"type": "function_call", "name": "spawn_agent"}},
                {"type": "event_msg", "payload": {"type": "item_completed", "item": {"type": "CommandExecution", "exit_code": 0}}},
                {"type": "event_msg", "payload": {"type": "item_completed", "item": {"type": "CommandExecution", "exit_code": 1}}},
                {"type": "token_usage_record", "payload": {"usage": {"input_tokens": 40000}, "thread_token_usage": {"input_tokens": 40000, "cached_input_tokens": 30000, "output_tokens": 200}}},
                {"type": "token_usage_record", "payload": {"usage": {"input_tokens": 95000}, "thread_token_usage": {"input_tokens": 135000, "cached_input_tokens": 108000, "output_tokens": 600}}},
                {"type": "event_msg", "payload": {"type": "task_complete", "duration_ms": 12500}},
            ]
            log.write_text("\n".join(json.dumps(e) for e in events), encoding="utf-8")
            res = stats_mod.analyze_file(log)
            self.assertIsNotNone(res)
            self.assertAlmostEqual(res["peak_k"], 95.0)
            self.assertAlmostEqual(res["in_k"], 135.0)
            self.assertAlmostEqual(res["cache_pct"], 80.0)
            self.assertEqual(res["cmds"], 2)
            self.assertEqual(res["fail"], 1)
            self.assertEqual(res["agents"], 1)
            self.assertEqual(res["tools"], 2)

    def test_stats_selects_current_thread_and_reserves_recent_selection_for_explicit_limit(self):
        with TemporaryDirectory(prefix="stats-selection-") as tmp:
            root = Path(tmp)
            thread_a = "11111111-1111-4111-8111-111111111111"
            thread_b = "22222222-2222-4222-8222-222222222222"
            missing_thread = "33333333-3333-4333-8333-333333333333"
            for index, (thread, project) in enumerate(((thread_a, "project-a"), (thread_b, "project-b"))):
                log = root / "2026" / "11" / "29" / f"rollout-2026-11-29T22-00-00-{thread}.jsonl"
                log.parent.mkdir(parents=True, exist_ok=True)
                events = [
                    {"type": "session_meta", "payload": {"id": thread}},
                    {"type": "turn_context", "payload": {"cwd": project}},
                    {"type": "token_usage_record", "payload": {"thread_token_usage": {"input_tokens": 1000}}},
                ]
                log.write_text("\n".join(json.dumps(event) for event in events), encoding="utf-8")
                timestamp = 1764453600 + index
                os.utime(log, (timestamp, timestamp))

            current = run_stats(root, thread_id=thread_a)
            self.assertIn("project-a", current)
            self.assertNotIn("project-b", current)

            filtered = run_stats(root, "--project", "project-b", thread_id=thread_a)
            self.assertNotIn("project-b", filtered)
            self.assertNotIn("project-a", filtered)

            for thread_id in (None, missing_thread):
                with self.subTest(thread_id=thread_id):
                    unavailable = run_stats(root, thread_id=thread_id)
                    self.assertNotIn("project-a", unavailable)
                    self.assertNotIn("project-b", unavailable)

            recent = run_stats(root, "-n", "1", thread_id=thread_a)
            self.assertIn("project-b", recent)
            self.assertNotIn("project-a", recent)

            missing_transcript = run_stats(root, "--transcript", str(root / "missing.jsonl"), thread_id=thread_a)
            self.assertNotIn("project-a", missing_transcript)
            self.assertNotIn("project-b", missing_transcript)

    def test_stats_reads_explicit_antigravity_transcript(self):
        with TemporaryDirectory(prefix="stats-transcript-") as tmp:
            root = Path(tmp)
            transcript = root / "transcript.jsonl"
            events = [
                {"type": "USER_INPUT", "input_tokens": 9000},
                {"type": "PLANNER_RESPONSE", "input_tokens": 100, "cache_read_tokens": 300, "output_tokens": 14},
                {"type": "PLANNER_RESPONSE", "input_tokens": 25, "cache_read_tokens": 40, "output_tokens": None},
                {"type": "PLANNER_RESPONSE"},
            ]
            transcript.write_text("\n".join(json.dumps(event) for event in events), encoding="utf-8")

            output = run_stats(
                root / "no-codex-sessions",
                "--transcript",
                str(transcript),
                thread_id="11111111-1111-4111-8111-111111111111",
            )
            self.assertIn("Antigravity", output)
            self.assertIn("input_tokens=125", output)
            self.assertIn("cache_read_tokens=340", output)
            self.assertIn("output_tokens=14", output)
            self.assertIn("cache_pct=73.1%", output)

    def test_stats_diagnose_rows_flags_efficiency_bottlenecks(self):
        healthy = [{"in_k": 80.0, "cache_pct": 88.0, "out_tok": 1200, "tools": 8}]
        self.assertEqual(stats_mod.diagnose_rows(healthy), [])

        noisy = [{"in_k": 100.0, "cache_pct": 60.0, "out_tok": 9500, "tools": 30}]
        hints = stats_mod.diagnose_rows(noisy)
        self.assertEqual(len(hints), 3)
        self.assertTrue(any("low cache hit" in h for h in hints))
        self.assertTrue(any("high output/reasoning" in h for h in hints))
        self.assertTrue(any("high tool churn" in h for h in hints))


if __name__ == "__main__":
    unittest.main()
