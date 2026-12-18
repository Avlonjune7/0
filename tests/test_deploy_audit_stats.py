import io
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import shutil
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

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


def make_audit_skills(root: Path) -> None:
    # Keep real metadata and link checking without copying the entire UI catalog.
    source = WORKSPACE / "skills"
    for name in audit_mod.EXPECTED_SKILLS:
        (root / name / "agents").mkdir(parents=True)
        entry = (source / name / "SKILL.md").read_text(encoding="utf-8")
        header, delimiter, _ = entry.partition("\n---\n")
        body = ""
        if name == "me-docs":
            body = "[template](assets/root-readme.md)\n"
            (root / name / "assets").mkdir()
            (root / name / "assets/root-readme.md").write_text("# Project", encoding="utf-8")
        (root / name / "SKILL.md").write_text(header + delimiter + body, encoding="utf-8")
        policy = Path(name, "agents", "openai.yaml")
        shutil.copyfile(source / policy, root / policy)
    for script in ("me-docs/scripts/check_links.py", "0-learn/scripts/audit_skills.py"):
        (root / script).parent.mkdir()
        shutil.copyfile(source / script, root / script)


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
    def test_docs_requires_direct_implicit_policy(self):
        with TemporaryDirectory() as tmp:
            skills = Path(tmp)
            make_audit_skills(skills)
            policy = skills / "me-docs" / "agents" / "openai.yaml"
            for fields in (
                "  # allow_implicit_invocation: true\n  allow_implicit_invocation: false",
                "  nested:\n    allow_implicit_invocation: true",
                "  example: |\n    allow_implicit_invocation: true",
            ):
                with self.subTest(fields=fields):
                    policy.write_text(f"policy:\n{fields}\n", encoding="utf-8")
                    self.assertTrue(any("me-docs: openai.yaml" in e for e in audit_mod.audit(skills)))

    def test_unmanaged_directory_does_not_enable_automatic_install(self):
        with TemporaryDirectory() as tmp:
            home = Path(tmp)
            skills = home / ".unmanaged" / "skills"
            skills.mkdir(parents=True)
            with patch.object(Path, "home", return_value=home):
                deploy = load_module("deploy_local", "scripts/deploy.py")
                install = load_module("install_local", "scripts/install.py")
            self.assertNotIn(skills, deploy.resolve_targets(None, check=True)[0])
            self.assertEqual(install.run_install(), 0)
            self.assertEqual(list(skills.parent.iterdir()), [skills])

    def test_audit_passes_on_repository_skills(self):
        subprocess.run([sys.executable, "-B", audit_mod.__file__, "--repo-root", str(WORKSPACE)], check=True)

    def test_audit_requires_repo_entries_only_in_repository_mode(self):
        with TemporaryDirectory() as tmp:
            repo = Path(tmp).resolve()
            skills = repo / "skills"
            make_audit_skills(skills)
            (repo / "evals").mkdir()
            (repo / "global").mkdir()
            entries = ("AGENTS.md", "global/AGENTS.md", "evals/triggers.md")
            for rel in entries:
                shutil.copyfile(WORKSPACE / rel, repo / rel)
            extra = skills / "other" / "SKILL.md"
            extra.parent.mkdir()
            extra.write_text("external", encoding="utf-8")
            self.assertIn("skill missing from catalog: other", audit_mod.audit(skills, repository=True))
            self.assertEqual(audit_mod.audit(skills), [])
            extra.unlink()
            def run(*args):
                return subprocess.run([sys.executable, "-B", audit_mod.__file__, *args],
                                      capture_output=True, text=True, encoding="utf-8")
            for rel in entries:
                with self.subTest(rel=rel):
                    (repo / rel).unlink()
                    result = run("--repo-root", repo)
                    self.assertEqual(result.returncode, 1)
                    self.assertIn(str(repo / rel), result.stdout)
                    shutil.copyfile(WORKSPACE / rel, repo / rel)
            for rel in entries:
                (repo / rel).unlink()
            (repo / "README.md").write_text("unrelated parent README", encoding="utf-8")
            result = run("--skills-root", skills)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_invalid_last_source_blocks_all_deploy_writes(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, target = root / "src", root / "target"
            make_audit_skills(source)
            target.mkdir()
            existing = target / deploy_mod.SKILLS[0]
            existing.mkdir()
            (existing / "only.txt").write_bytes(b"preserve")
            entry = source / deploy_mod.SKILLS[-1] / "SKILL.md"
            entry.unlink()
            with patch.object(deploy_mod, "REPO_SKILLS", source):
                for bad in (None, "", "---\nname: wrong\n---\nname: me-ui\n"):
                    if bad is not None:
                        entry.write_text(bad, encoding="utf-8")
                    for check in (True, False):
                        with self.subTest(bad=bad, check=check):
                            self.assertEqual(deploy_mod.deploy([target], check=check), 1)
                            self.assertEqual(list(target.iterdir()), [existing])
                            self.assertEqual(list(existing.iterdir()), [existing / "only.txt"])
                            self.assertEqual((existing / "only.txt").read_bytes(), b"preserve")
                with patch.object(sys, "argv", ["deploy"]), patch.object(deploy_mod, "deploy_global") as glob:
                    self.assertEqual(deploy_mod.main(), 1)
                    glob.assert_not_called()

    def test_audit_detects_missing_trigger_keyword_and_size_limit(self):
        with TemporaryDirectory(prefix="audit-test-") as tmp:
            root = Path(tmp)
            make_audit_skills(root)
            me_ui = root / "me-ui" / "SKILL.md"
            me_ui.write_text("---\nname: me-ui\ndescription: short desc without keywords\n---\n" + ("x" * 1600), encoding="utf-8")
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
            target = Path(tmp).resolve()
            self.assertEqual(deploy_mod.deploy(targets=[target], check=True), 1)
            self.assertEqual(deploy_mod.deploy(targets=[target], check=False), 0)
            with patch("sys.stdout", new_callable=io.StringIO) as out:
                self.assertEqual(deploy_mod.deploy(targets=[target], check=True), 0)
            self.assertIn(str(target), out.getvalue())

            entry = target / "me-ui" / "SKILL.md"
            original = entry.read_bytes()
            entry.write_text("corrupted", encoding="utf-8")
            self.assertEqual(deploy_mod.deploy(targets=[target], check=True), 1)
            self.assertEqual(deploy_mod.deploy(targets=[target], check=False), 0)
            self.assertEqual(entry.read_bytes(), original)
            self.assertFalse((target / ".me-ui.bak").exists())
            self.assertFalse((target / ".me-ui.tmp").exists())
            self.assertEqual(deploy_mod.deploy(targets=[target], check=True), 0)

    def test_deploy_rejects_conflicting_mode_flags(self):
        with TemporaryDirectory(prefix="deploy-flags-") as tmp:
            for argv in (
                ["deploy", "--skills-only", "--global-only", "--check"],
                ["deploy", "--target", tmp, "--global-only"],
            ):
                with self.subTest(argv=argv), patch.object(sys, "argv", argv), patch("sys.stderr", new_callable=io.StringIO):
                    with self.assertRaises(SystemExit) as ctx:
                        deploy_mod.main()
                    self.assertEqual(ctx.exception.code, 2)

    def test_retired_cache_preserved_but_unknown_files_still_fail(self):
        with TemporaryDirectory() as tmp:
            skills = Path(tmp)
            make_audit_skills(skills)
            retired = skills / "0-retro"
            cache = retired / "scripts/__pycache__"
            cache.mkdir(parents=True)
            bytecode = cache / "project_sessions.cpython-315.pyc"
            bytecode.write_bytes(b"cache")
            (skills / "me-style/scripts/__pycache__").mkdir(parents=True)
            self.assertEqual(audit_mod.audit(skills), [])
            self.assertEqual(bytecode.read_bytes(), b"cache")
            for path in (cache / "notes.txt", retired / "scripts/run.py", retired / "SKILL.md"):
                with self.subTest(path=path):
                    path.write_text("keep", encoding="utf-8")
                    self.assertIn("0-retro: retired skill directory must be removed", audit_mod.audit(skills))
                    self.assertEqual(path.read_text(encoding="utf-8"), "keep")
                    path.unlink()
            link = cache / "alias"
            if os.name == "nt":
                from _winapi import CreateJunction
                CreateJunction(str(skills / "me-style"), str(link))
            else:
                link.symlink_to(skills / "me-style", target_is_directory=True)
            self.assertIn("0-retro: retired skill directory must be removed", audit_mod.audit(skills))

    def test_deploy_and_audit_handle_retired_skill_directories(self):
        with TemporaryDirectory(prefix="deploy-retired-") as tmp:
            root = Path(tmp).resolve()
            source = root / "source"
            make_audit_skills(source)
            self.enterContext(patch.object(deploy_mod, "REPO_SKILLS", source))
            target = root / "target"
            target.mkdir()
            self.assertEqual(deploy_mod.deploy(targets=[target], check=False), 0)
            legacy = target / "0-docs"
            legacy.mkdir()
            (legacy / "SKILL.md").write_text("---\nname: 0-docs\n---\n", encoding="utf-8")
            self.assertEqual(deploy_mod.deploy(targets=[target], check=False, skills=["me-docs"]), 0)
            self.assertTrue(legacy.is_dir())
            retired_dir = target / "0-setup"
            (target / "me-docs").rename(retired_dir)
            (retired_dir / "SKILL.md").write_text("---\nname: 0-setup\n---\n", encoding="utf-8")
            (target / ".0-setup.bak").mkdir()
            errors = audit_mod.audit(target)
            self.assertTrue(any("0-setup: retired skill directory must be removed" in e for e in errors))
            with patch("sys.stdout", new_callable=io.StringIO) as out:
                self.assertEqual(deploy_mod.deploy(targets=[target], check=True), 1)
            self.assertIn(str(retired_dir), out.getvalue())
            self.assertIn(str(target / ".0-setup.bak"), out.getvalue())
            self.assertIn(str(legacy), out.getvalue())
            self.assertTrue(legacy.is_dir())
            self.assertTrue(retired_dir.exists())
            self.assertFalse((target / "me-docs").exists())
            self.assertEqual(deploy_mod.deploy(targets=[target], check=False), 0)
            self.assertFalse(legacy.exists())
            self.assertFalse(retired_dir.exists())
            self.assertFalse((target / ".0-setup.bak").exists())
            self.assertTrue((target / "me-docs" / "scripts" / "check_links.py").is_file())
            self.assertEqual(deploy_mod.deploy(targets=[target], check=True), 0)
            self.assertEqual(audit_mod.audit(target), [])

            # Verify broken link detection in --skills-root mode and missing checker reporting
            with (target / "0-build" / "SKILL.md").open("a", encoding="utf-8") as entry:
                entry.write("\n[bad](missing.md)\n")
            self.assertTrue(any("broken links" in e for e in audit_mod.audit(target)))
            (target / "me-docs" / "scripts" / "check_links.py").unlink()
            self.assertTrue(any("missing link checker" in e for e in audit_mod.audit(target)))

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
            self.assertEqual(res["uncached_in"], 27000)
            output = run_stats(Path(tmp), "-n", "1")
            self.assertIn("Uncached", output)
            self.assertIn("27000", output)
            self.assertEqual(res["cmds"], 2)
            self.assertEqual(res["fail"], 1)
            self.assertEqual(res["agents"], 1)
            self.assertEqual(res["tools"], 2)
            del events[-2]["payload"]["thread_token_usage"]["cached_input_tokens"]
            log.write_text("\n".join(json.dumps(e) for e in events), encoding="utf-8")
            self.assertIsNone(stats_mod.analyze_file(log)["uncached_in"])
            output = run_stats(Path(tmp), "-n", "1")
            self.assertIn("n/a", output)
            self.assertNotIn("low cache hit", output)

    def test_stats_excludes_replayed_fork_calls_only_at_the_first_local_boundary(self):
        parent = {"type": "session_meta", "payload": {"id": "parent"}}
        child = {"type": "session_meta", "payload": {"id": "child", "forked_from_id": "parent"}}
        start = {"type": "event_msg", "payload": {"type": "thread_settings_applied", "thread_id": "child"}}
        spawn = {"type": "response_item", "payload": {"type": "function_call", "name": "spawn_agent",
                                                      "arguments": "skills/me-ui/SKILL.md"}}
        read = {"type": "response_item", "payload": {"type": "custom_tool_call", "name": "read_file"}}
        def command(exit_code):
            return {"type": "event_msg", "payload": {"type": "item_completed",
                    "item": {"type": "CommandExecution", "exit_code": exit_code}}}

        parent_done = {"type": "event_msg", "payload": {"type": "task_complete", "duration_ms": 9000}}
        child_done = {"type": "event_msg", "payload": {"type": "task_complete", "duration_ms": 2000}}
        with TemporaryDirectory() as tmp:
            log = Path(tmp) / "rollout-2026-12-03T12-43-00-child.jsonl"
            for events, expected in [
                ([child, parent, spawn, command(1), parent_done, start, read, command(0), child_done, start], (1, 0, {}, 2, 1, 0)),
                ([child, parent, spawn, command(1), parent_done, read, command(0), child_done], (2, 1, {"me-ui/SKILL.md": 1}, 11, 2, 1)),
                ([child, spawn, command(1), start, read, command(0), child_done], (2, 1, {"me-ui/SKILL.md": 1}, 2, 2, 1)),
            ]:
                with self.subTest(events=events):
                    log.write_text("\n".join(map(json.dumps, events)), encoding="utf-8")
                    row = stats_mod.analyze_file(log)
                    self.assertEqual((row["tools"], row["agents"], row["skill_hits"], row["sec"],
                                      row["cmds"], row["fail"]), expected)

            def usage(inputs, cached, outputs):
                return {"type": "token_usage_record", "payload": {"usage": {"input_tokens": inputs},
                        "thread_token_usage": {"input_tokens": inputs, "cached_input_tokens": cached,
                                               "output_tokens": outputs}}}
            events = [child, parent, usage(100000, 70000, 500), start, read, usage(5000, 3000, 100), start]
            log.write_text("\n".join(map(json.dumps, events)), encoding="utf-8")
            row = stats_mod.analyze_file(log)
            self.assertEqual((row["peak_k"], row["in_k"], row["uncached_in"], row["out_tok"], row["cache_pct"]),
                             (5.0, 5.0, 2000, 100, 60.0))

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
        self.assertTrue(any("high tool count" in h for h in hints))
        self.assertNotIn("reasoning_effort", " ".join(hints))
        self.assertNotIn("offload", " ".join(hints))

    def test_stats_counts_tool_text_without_replayed_outputs_or_images(self):
        cutoff = stats_mod.LARGE_RESULT_CHARS
        events = [
            {"type": "session_meta", "payload": {"id": "c", "forked_from_id": "p"}},
            {"type": "session_meta", "payload": {"id": "p"}},
            {"type": "response_item", "payload": {"type": "function_call_output", "output": "x" * (cutoff + 1)}},
            {"type": "event_msg", "payload": {"type": "thread_settings_applied", "thread_id": "c"}},
            {"type": "response_item", "payload": {"type": "function_call", "name": "read_file"}},
            {"type": "response_item", "payload": {"type": "function_call_output", "output": "中" * cutoff}},
            {"type": "response_item", "payload": {"type": "custom_tool_call_output", "output": [
                {"type": "text", "text": "a" * cutoff}, {"type": "text", "text": "b"},
                {"type": "image", "data": "ignored"}]}},
        ]
        with TemporaryDirectory() as tmp:
            log = Path(tmp) / "rollout-2026-12-12T10-00-00-child.jsonl"
            log.write_text("\n".join(json.dumps(e) for e in events), encoding="utf-8")
            row = stats_mod.analyze_file(log)
            self.assertEqual(row["result_chars"], 2 * cutoff + 1)
            self.assertEqual((row["large_results"], row["large_chars"]), (1, cutoff + 1))
            self.assertIn("50.0% of text", run_stats(Path(tmp), "-n", "1"))


    def test_stats_tracks_skill_hits_and_antigravity_diagnostics(self):
        with TemporaryDirectory(prefix="stats-hits-") as tmp:
            root = Path(tmp)
            codex_log = root / "rollout-2026-12-03T10-00-00-11111111-1111-4111-8111-111111111111.jsonl"
            codex_events = [
                {"type": "response_item", "payload": {"type": "function_call", "name": "read_file", "arguments": '{"path": "skills/me-ui/SKILL.md"}'}},
                {"type": "response_item", "payload": {"type": "function_call", "name": "read_file", "arguments": '{"path": "skills/me-tools/references/windows-and-cli.md"}'}},
                {"type": "response_item", "payload": {"type": "function_call", "name": "read_file", "arguments": '{"path": "skills/0-optimize/references/audit-profiles.md,AGENTS.md"}'}},
                {"type": "token_usage_record", "payload": {"usage": {"input_tokens": 1000}, "thread_token_usage": {"input_tokens": 1000, "cached_input_tokens": 800, "output_tokens": 50}}},
            ]
            codex_log.write_text("\n".join(json.dumps(e) for e in codex_events), encoding="utf-8")
            res = stats_mod.analyze_file(codex_log)
            self.assertEqual(res["skill_hits"], {
                "me-ui/SKILL.md": 1,
                "me-tools/references/windows-and-cli.md": 1,
                "0-optimize/references/audit-profiles.md": 1,
            })

            ag_log = root / "ag.jsonl"
            ag_events = [
                {
                    "type": "PLANNER_RESPONSE",
                    "input_tokens": 30000,
                    "cache_read_tokens": 10000,
                    "output_tokens": 9000,
                    "tool_calls": [
                        {"name": "run_command", "args": {"CommandLine": "echo hi"}},
                        {"name": "run_command", "args": {"CommandLine": "exit 2"}},
                        {"name": "invoke_subagent", "args": {"Role": "test"}},
                        {"name": "read_file", "args": {"Path": "C:/repo/skills/0-learn/SKILL.md"}},
                    ],
                },
                {"type": "RUN_COMMAND", "status": "DONE", "content": "Command exited with code 1."},
                {"type": "GENERIC", "content": "Command exited with code 2."},
                {"type": "GENERIC", "status": "ERROR", "content": "target content not found"},
                {"type": "GENERIC", "status": "ERROR", "content": "edit denied in plan mode"},
            ]
            ag_log.write_text("\n".join(json.dumps(e) for e in ag_events), encoding="utf-8")
            output = run_stats(root / "no-codex", "--transcript", str(ag_log))
            self.assertIn("peak_k=40.0", output)
            self.assertIn("tools=4", output)
            self.assertIn("cmds_fail=2/2", output)
            self.assertIn("subagents=1", output)
            self.assertIn("[Efficiency Hints]", output)
            self.assertIn("[Skill/Reference Hits] (Antigravity tool-arg refs only; excludes slash-injected prompts)", output)
            self.assertIn("0-learn/SKILL.md: 1", output)
            codex_out = run_stats(root, "-n", "1")
            self.assertIn("[Skill/Reference Hits] (Codex tool-arg refs only; excludes slash-injected & other clients)", codex_out)

    def test_audit_requires_root_readme_even_if_references_disappear(self):
        with TemporaryDirectory() as tmp:
            skills = Path(tmp) / "skills"
            make_audit_skills(skills)
            entry = skills / "me-docs/SKILL.md"
            template = skills / "me-docs/assets/root-readme.md"
            self.assertEqual(audit_mod.audit(skills), [])
            entry.write_text(entry.read_text(encoding="utf-8").split("[template]")[0], encoding="utf-8")
            for state in ("unlinked", "removed"):
                if state == "removed":
                    template.unlink()
                with self.subTest(state=state):
                    self.assertTrue(any("root-readme.md" in e for e in audit_mod.audit(skills)))

    def test_audit_checks_same_triggers_on_both_targets(self):
        self.assertEqual(set(audit_mod.TRIGGER_KEYWORDS), set(audit_mod.CATALOG["IMPLICIT_SKILLS"]))
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            skills = root / "skills"
            make_audit_skills(skills)
            for rel in ("AGENTS.md", "global/AGENTS.md", "evals/triggers.md"):
                (root / rel).parent.mkdir(exist_ok=True)
                shutil.copyfile(WORKSPACE / rel, root / rel)
            for name, keyword in (("me-ui", "DESIGN.md"), ("me-ui", "沿用现成模式的小改"),
                                  ("me-tools", "Git 仓库初始化与远端接入"), ("me-tools", "get.ktkk.net"),
                                  ("me-docs", "根 README"), ("me-docs", "漂移")):
                path = skills / name / "SKILL.md"
                text = path.read_text(encoding="utf-8")
                path.write_text(text.replace(keyword, ""), encoding="utf-8")
                with self.subTest(keyword=keyword):
                    errors = audit_mod.audit(skills, repository=True)
                    self.assertTrue(any(keyword in e for e in errors))
                    self.assertEqual(errors, audit_mod.audit(skills))
                path.write_text(text, encoding="utf-8")

    def test_trigger_eval_dry_run(self):
        proc = subprocess.run(
            [sys.executable, "-B", str(WORKSPACE / "evals" / "run_trigger_eval.py"), "--dry-run"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("T-01", proc.stdout)
        self.assertIn("T-08", proc.stdout)
        self.assertIn("T-33 -> expect=me-docs", proc.stdout)

    def test_audit_reference_soft_warn_and_hard_limits(self):
        with TemporaryDirectory(prefix="audit-ref-limits-") as tmp:
            skills = Path(tmp) / "skills"
            make_audit_skills(skills)
            target_label = "me-ui/references/workflow.md"
            ref = skills / "me-ui" / "references" / "workflow.md"
            ref.parent.mkdir()

            def run_cli():
                return subprocess.run(
                    [sys.executable, "-B", audit_mod.__file__, "--skills-root", str(skills)],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    check=False,
                )

            ref.write_text("x" * 3000, encoding="utf-8")
            warnings: list[str] = []
            self.assertEqual(audit_mod.audit(skills, warnings=warnings), [])
            self.assertEqual([w for w in warnings if target_label in w], [])
            cli = run_cli()
            self.assertEqual(cli.returncode, 0, cli.stdout + cli.stderr)
            self.assertNotIn(f"WARN: {target_label}", cli.stdout)

            ref.write_text("x" * 3001, encoding="utf-8")
            warnings = []
            self.assertEqual(audit_mod.audit(skills, warnings=warnings), [])
            self.assertEqual(len([w for w in warnings if target_label in w]), 1)
            cli = run_cli()
            self.assertEqual(cli.returncode, 0, cli.stdout + cli.stderr)
            self.assertIn(f"WARN: {target_label}", cli.stdout)
            self.assertIn("OK:", cli.stdout)

            ref.write_text("x" * 5000, encoding="utf-8")
            warnings = []
            self.assertEqual(audit_mod.audit(skills, warnings=warnings), [])
            self.assertEqual(len([w for w in warnings if target_label in w]), 1)
            cli = run_cli()
            self.assertEqual(cli.returncode, 0, cli.stdout + cli.stderr)
            self.assertIn(f"WARN: {target_label}", cli.stdout)

            ref.write_text("x" * 5001, encoding="utf-8")
            errors = audit_mod.audit(skills)
            self.assertTrue(any(target_label in e and "exceeds limit" in e for e in errors))
            cli = run_cli()
            self.assertEqual(cli.returncode, 1)

            ref.write_text("line\n" * 60, encoding="utf-8")
            warnings = []
            self.assertEqual(audit_mod.audit(skills, warnings=warnings), [])
            self.assertEqual([w for w in warnings if target_label in w], [])

            ref.write_text("line\n" * 61, encoding="utf-8")
            self.assertEqual(audit_mod.audit(skills), [])

    def test_audit_enforces_document_budgets_and_allows_descriptive_triggers(self):
        with TemporaryDirectory(prefix="audit-budgets-") as tmp:
            repo = Path(tmp)
            skills = repo / "skills"
            make_audit_skills(skills)
            (repo / "evals").mkdir()
            (repo / "global").mkdir()
            for rel in ("AGENTS.md", "global/AGENTS.md", "evals/triggers.md"):
                shutil.copyfile(WORKSPACE / rel, repo / rel)

            me_ui = skills / "me-ui" / "SKILL.md"
            original_me = me_ui.read_bytes()
            kws = " ".join(audit_mod.TRIGGER_KEYWORDS["me-ui"])
            desc_250 = kws + " " + ("x" * (250 - len(kws) - 1))
            self.assertEqual(len(desc_250), 250)
            me_ui.write_text(f"---\nname: me-ui\ndescription: {desc_250}\n---\n", encoding="utf-8")
            self.assertEqual(audit_mod.audit(skills), [])

            desc_251 = desc_250 + "x"
            me_ui.write_text(f"---\nname: me-ui\ndescription: {desc_251}\n---\n", encoding="utf-8")
            warnings = []
            self.assertEqual(audit_mod.audit(skills, warnings=warnings), [])
            self.assertEqual(warnings, [])
            me_ui.write_text(f"---\nname: me-ui\ndescription: {desc_251.replace('换肤', '换装')}\n---\n", encoding="utf-8")
            self.assertTrue(any("missing trigger keyword" in e for e in audit_mod.audit(skills)))

            base_me = f"---\nname: me-ui\ndescription: {kws}\n---\n"
            me_ui.write_text(base_me + ("a" * (1500 - len(base_me))), encoding="utf-8")
            self.assertEqual(audit_mod.audit(skills), [])
            me_ui.write_text(base_me + ("a" * (1501 - len(base_me))), encoding="utf-8")
            self.assertTrue(any("1501/1500 chars" in e for e in audit_mod.audit(skills)))
            me_ui.write_bytes(original_me)

            build_md = skills / "0-build" / "SKILL.md"
            original_build = build_md.read_bytes()
            base_build = "---\nname: 0-build\ndescription: build\ndisable-model-invocation: true\n---\n"
            build_md.write_text(base_build + ("b" * (2500 - len(base_build))), encoding="utf-8")
            self.assertEqual(audit_mod.audit(skills), [])
            build_md.write_text(base_build + ("b" * (2501 - len(base_build))), encoding="utf-8")
            self.assertTrue(any("2501/2500 chars" in e for e in audit_mod.audit(skills)))
            build_md.write_bytes(original_build)

            for rel in ("AGENTS.md", "global/AGENTS.md"):
                agents_md = repo / rel
                agents_md.write_text("c" * 1400, encoding="utf-8")
                self.assertEqual(audit_mod.audit(skills, repository=True), [])
                agents_md.write_text("c" * 1401, encoding="utf-8")
                self.assertIn(f"{rel} exceeds limit (1401/1400 chars)", audit_mod.audit(skills, repository=True))
                shutil.copyfile(WORKSPACE / rel, agents_md)


if __name__ == "__main__":
    unittest.main()
