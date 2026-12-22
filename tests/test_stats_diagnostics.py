from compression import zstd
import importlib.util
import os
from unittest.mock import patch
import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "0-learn" / "scripts" / "stats.py"
SPEC = importlib.util.spec_from_file_location("stats_diagnostics", SCRIPT)
stats = importlib.util.module_from_spec(SPEC)
with patch.object(sys, "path", [str(SCRIPT.parent), *sys.path]):
    SPEC.loader.exec_module(stats)


def command(args, code, output, cwd="D:/sample", **fields):
    return {
        "type": "event_msg",
        "payload": {"type": "item_completed", "item": {
            "type": "CommandExecution",
            "command": args,
            "cwd": cwd,
            "exit_code": code,
            "aggregated_output": output,
            **fields,
        }},
    }


def write_log(directory, events):
    path = Path(directory) / "rollout-2026-12-12T20-30-00-test.jsonl"
    path.write_text("\n".join(map(json.dumps, events)), encoding="utf-8")
    return path


class TestStatsDiagnostics(unittest.TestCase):
    def test_child_project_and_command_mirrors(self):
        reported = {"type": "event_msg", "payload": {
            "type": "exec_command_end", "call_id": "shared", "exit_code": 7}}
        events = [
            {"type": "session_meta", "payload": {"id": "child"}},
            {"type": "session_meta", "payload": {"id": "parent"}},
            {"type": "turn_context", "payload": {"cwd": "/work/A"}},
            reported,
            {"type": "event_msg", "payload": {"type": "thread_settings_applied", "thread_id": "child"}},
            {"type": "turn_context", "payload": {"cwd": "D:/work/B"}},
            reported,
        ]
        with TemporaryDirectory() as directory:
            for mirror in ([], [command(["test"], 7, "", id="shared")]):
                log = write_log(directory, events + mirror)
                row = stats.analyze_file(log, "b")
                self.assertEqual((row["project"], row["cmds"], row["fail"]), ("B", 1, 1))
                self.assertIsNone(stats.analyze_file(log, "a"))

    def test_incomplete_fork_excluded_from_trend(self):
        with TemporaryDirectory() as directory:
            cli = [sys.executable, "-B", str(SCRIPT), "--sessions-dir", directory, "-n", "2", "--json"]
            write_log(directory, [
                {"type": "session_meta", "payload": {"id": "child"}},
                {"type": "session_meta", "payload": {"id": "parent"}},
                command(["test"], 1, ""),
                {"type": "event_msg", "payload": {"type": "task_complete", "duration_ms": 9000}},
            ])
            data = json.loads(subprocess.check_output(cli))
            self.assertEqual((data["status"], data["sessions"]), ("incomplete", []))
            (Path(directory) / "rollout-valid.jsonl").write_text(json.dumps(command(["ok"], 0, "")))
            data = json.loads(subprocess.check_output(cli))
            self.assertEqual(data["issues"], {"unresolved_fork": 1})
            self.assertEqual((data["status"], data["average"]["sec"]), ("incomplete", None))
            self.assertEqual(data["command_diagnostics"]["fail"], 0)

    def test_project_filter_uses_exact_name_or_absolute_root_and_excludes_guardian(self):
        with TemporaryDirectory() as directory:
            def log(cwd, source=None):
                return write_log(directory, [
                    {"type": "session_meta", "payload": {"id": "s", "cwd": cwd, "source": source}},
                    command(["test"], 0, ""),
                ])

            for cwd in ("D:/project/10", "D:/project/0-export", None):
                self.assertIsNone(stats.analyze_file(log(cwd), "0"))
            self.assertEqual(stats.analyze_file(log("D:/project/MyApp"), "myapp")["project"], "MyApp")
            self.assertIsNone(stats.analyze_file(log("D:/project/MyApp"), "app"))
            self.assertIsNone(stats.analyze_file(log("D:/other/0"), "D:/project/0"))
            self.assertIsNone(stats.analyze_file(log("D:/project/0/../10"), "D:/project/0"))
            self.assertIsNotNone(stats.analyze_file(log("D:/project/0/sub"), r"d:\project\0"))
            self.assertIsNone(stats.analyze_file(log("D:/project/0", {"subagent": {"other": "guardian"}})))
            contexts = [{"type": "turn_context", "payload": {"cwd": cwd}}
                        for cwd in ("", "/work/MyApp", "/work/other")]
            mixed = write_log(directory, [*contexts, command(["test"], 0, "")])
            self.assertIsNone(stats.analyze_file(mixed, "other"))
            self.assertIsNone(stats.analyze_file(mixed, "MyApp"))

    def test_default_roots_compression_and_missing_vs_measured_zero(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            archive = root / "archived_sessions"
            archive.mkdir()
            sid = "11111111-1111-4111-8111-111111111111"
            env = dict(os.environ, CODEX_HOME=directory, CODEX_THREAD_ID=sid)
            cli = [sys.executable, "-B", str(SCRIPT), "--json"]

            def metrics(*args):
                return json.loads(subprocess.check_output([*cli, *args], env=env))

            path = archive / f"rollout-2026-12-21T00-00-00-{sid}.jsonl"
            events = [{"type": "session_meta", "payload": {"id": sid, "cwd": "D:/project/0"}},
                      command(["test"], 0, "")]
            compressed = path.with_suffix(".jsonl.zst")
            compressed.write_bytes(zstd.compress("\n".join(map(json.dumps, events)).encode()))
            data = metrics()
            self.assertEqual(data["sessions"][0]["cmds"], 1)
            for key in ("in_k", "peak_k", "out_tok", "uncached_in", "sec"):
                self.assertIsNone(data["average"][key])
            self.assertNotIn("efficiency_hints", data)
            events += [{"type": "event_msg", "payload": {"type": "task_complete", "duration_ms": 0}},
                       {"type": "token_usage_record", "payload": {"usage": {"input_tokens": 0},
                        "thread_token_usage": {"input_tokens": 0, "cached_input_tokens": 0, "output_tokens": 0}}}]
            path.write_text("\n".join(map(json.dumps, events)))
            data = metrics("-n", "3", "--project", "0")
            self.assertEqual(len(data["sessions"]), 1)
            for key in ("in_k", "peak_k", "out_tok", "uncached_in", "sec"):
                self.assertEqual(data["average"][key], 0)
            self.assertEqual(metrics("-n", "2", "--sessions-dir", str(root / "sessions"))["status"], "empty")
            with path.open("a") as stream:
                stream.write('\n{"type":"turn_context",')
            self.assertEqual(metrics()["issues"], {"invalid_json": 1})
            path.unlink()
            compressed.write_bytes(b"bad archive")
            self.assertEqual(metrics()["issues"], {"unreadable_log": 1})

    def test_nonzero_classes_and_repeat_scope(self):
        missing = ["pwsh.exe", "-NoProfile", "-Command", "missing-sample-cli --version"]
        missing_output = "missing-sample-cli: The term 'missing-sample-cli' is not recognized as a name of a cmdlet."
        events = [
            command(missing, 1, missing_output),
            command(missing, 1, missing_output),
            command(missing, 1, missing_output, cwd="D:/another-sample"),
            command(["/bin/bash", "-lc", "missing-linux-cli"], 127, "bash: line 1: missing-linux-cli: command not found"),
            command(["pwsh", "-Command", "rg sample src"], 1, ""),
            command(["pwsh", "-Command", "rg sample src"], 1, ""),
            command(["git", "diff", "--exit-code"], 1, "diff --git a/sample b/sample"),
            command(["git", "diff", "--", "--exit-code"], 1, ""),
            command(["npm", "test"], 1, "FAIL unit test\nExpected 200, got 503"),
            command(["pwsh", "-Command", "rg sample src; exit 1"], 1, ""),
            command(["rg", "sample", "missing-path"], 2, "rg: missing-path: No such file or directory"),
            command(["rg", "sample", "src"], None, ""),
        ]
        with TemporaryDirectory() as directory:
            row = stats.analyze_file(write_log(directory, events))
        self.assertEqual(row["cmds"], 12)
        self.assertEqual(row["fail"], 11)
        self.assertEqual(row["env_fail"], 4)
        self.assertEqual(row["known_status"], 3)
        self.assertEqual(row["unknown_fail"], 4)
        self.assertEqual(row["repeat_fail"], 1)

    def test_localized_powershell_command_not_found(self):
        for output in ("demo : 无法将“demo”项识别为 cmdlet、函数、脚本文件或可运行程序的名称。",
                       "    + FullyQualifiedErrorId : CommandNotFoundException"):
            self.assertEqual(stats.nonzero_status(["powershell", "-Command", "demo"], 1, output), "env_fail")

    def test_colored_powershell_parser_diagnostic(self):
        self.assertEqual(stats.nonzero_status(
            ["powershell", "-Command", "test && test"], 1,
            "\x1b[31;1mParserError: \x1b[0mUnexpected token in this version.",
        ), "env_fail")

    def test_repeat_reads_require_same_command_directory_and_recorded_output(self):
        args = ["cat", "sample.txt"]
        parsed = [{"type": "read", "cmd": "cat sample.txt", "name": "sample.txt", "path": "D:/sample/sample.txt"}]
        read = command(args, 0, "original", parsed_cmd=parsed)
        events = [
            read,
            command(args, 0, "updated", parsed_cmd=parsed),
            command(args, 0, "original", cwd="D:/other", parsed_cmd=parsed),
            command(args, 0, "original"),
            command(args, 0, None, parsed_cmd=parsed),
            command(args, 0, "original", parsed_cmd=parsed, source="unified_exec_interaction"),
            read,
        ]
        with TemporaryDirectory() as directory:
            row = stats.analyze_file(write_log(directory, events))
        self.assertEqual(row["repeat_read"], 1)

    def test_fork_drops_parent_diagnostics_before_counting_repeats(self):
        events = [
            {"type": "session_meta", "payload": {"id": "child", "forked_from_id": "parent"}},
            {"type": "session_meta", "payload": {"id": "parent"}},
            command(["test"], 1, "failed"),
            {"type": "event_msg", "payload": {"type": "thread_settings_applied", "thread_id": "child"}},
            command(["test"], 1, "failed"),
        ]
        with TemporaryDirectory() as directory:
            row = stats.analyze_file(write_log(directory, events))
        self.assertEqual((row["fail"], row["unknown_fail"], row["repeat_fail"]), (1, 1, 0))

    def test_cli_aggregates_without_revealing_command_or_output(self):
        command_marker = "sample-private-command-expected-redacted"
        output_marker = "sample-private-output-expected-redacted"
        events = [
            command([command_marker], 1, output_marker),
            command([command_marker], 1, output_marker),
            {"type": "response_item", "payload": {
                "type": "function_call_output",
                "output": output_marker.ljust(stats.LARGE_RESULT_CHARS + 1),
            }},
        ]
        with TemporaryDirectory() as directory:
            write_log(directory, events)
            out = subprocess.run(
                [sys.executable, "-B", str(SCRIPT), "--sessions-dir", directory, "-n", "1"],
                check=True, capture_output=True, text=True,
            ).stdout
        self.assertIn("nonzero=2 (environment=0, known status=0, unknown=2)", out)
        self.assertIn("repeat nonzero=1", out)
        self.assertNotIn("[Tool result text]", out)
        self.assertNotIn(" chars", out)
        self.assertNotIn(command_marker, out)
        self.assertNotIn(output_marker, out)

    def test_cli_json_codex_and_antigravity_and_empty(self):
        command_marker = "sample-private-command-json"
        output_marker = "sample-private-output-json"
        events = [
            {"type": "turn_context", "payload": {"cwd": None}},
            {"type": "response_item", "payload": ["bad"]},
            {"type": "token_usage_record", "payload": {"usage": {"input_tokens": None}}},
            {"type": "turn_context", "payload": {"cwd": "/work/DemoApp"}},
            command([command_marker], 1, output_marker),
            command([command_marker], 1, output_marker),
            {"type": "token_usage_record", "payload": {
                "usage": {"input_tokens": 25000},
                "thread_token_usage": {"input_tokens": 25000, "cached_input_tokens": 20000, "output_tokens": 500},
            }},
            {"type": "response_item", "payload": {
                "type": "function_call_output",
                "output": output_marker.ljust(stats.LARGE_RESULT_CHARS + 1),
            }},
        ]
        with TemporaryDirectory() as directory:
            write_log(directory, events)
            out = subprocess.run(
                [sys.executable, "-B", str(SCRIPT), "--sessions-dir", directory, "-n", "1", "--json"],
                check=True, capture_output=True, text=True, encoding="utf-8",
            ).stdout
            data = json.loads(out)
            self.assertEqual(data["mode"], "codex")
            self.assertEqual(data["status"], "ok")
            self.assertEqual(len(data["sessions"]), 1)
            self.assertEqual(data["sessions"][0]["project"], "DemoApp")
            self.assertEqual(data["average"]["uncached_in"], 5000)
            self.assertAlmostEqual(data["average"]["cache_pct"], 80.0)
            self.assertEqual(data["command_diagnostics"]["fail"], 2)
            self.assertEqual(data["command_diagnostics"]["repeat_fail"], 1)
            self.assertEqual(data["tool_result_text"]["large_results"], 1)
            self.assertNotIn(command_marker, out)
            self.assertNotIn(output_marker, out)

            empty_out = subprocess.run(
                [sys.executable, "-B", str(SCRIPT), "--sessions-dir", directory, "-n", "1", "--project", "nope", "--json"],
                check=True, capture_output=True, text=True, encoding="utf-8",
            ).stdout
            self.assertEqual(json.loads(empty_out)["status"], "empty")

            transcript = Path(directory) / "transcript.jsonl"
            transcript.write_text("\n".join(map(json.dumps, [
                {"type": "PLANNER_RESPONSE", "input_tokens": 5000, "cache_read_tokens": 15000, "output_tokens": 400,
                 "tool_calls": [{"name": "run_command", "args": {"CommandLine": "echo ok"}}]},
                {"type": "RUN_COMMAND", "status": "ERROR", "content": "Command exited with code 1\nCommand output:\nfail"},
            ])), encoding="utf-8")
            agy_out = subprocess.run(
                [sys.executable, "-B", str(SCRIPT), "--transcript", str(transcript), "--json"],
                check=True, capture_output=True, text=True, encoding="utf-8",
            ).stdout
            agy = json.loads(agy_out)
            self.assertEqual(agy["mode"], "antigravity")
            self.assertEqual(agy["status"], "ok")
            self.assertEqual(agy["metrics"]["cmds"], 1)
            self.assertEqual(agy["metrics"]["fail"], 1)
            self.assertAlmostEqual(agy["metrics"]["cache_pct"], 75.0)

            missing_out = subprocess.run(
                [sys.executable, "-B", str(SCRIPT), "--transcript", str(Path(directory) / "missing.jsonl"), "--json"],
                check=True, capture_output=True, text=True, encoding="utf-8",
            ).stdout
            self.assertEqual(json.loads(missing_out)["status"], "error")
            self.assertNotIn("missing.jsonl", missing_out)
            self.assertNotIn(Path(directory).name, missing_out)

            for field in ("input_tokens", "cache_read_tokens"):
                transcript.write_text(json.dumps({"type": "PLANNER_RESPONSE", field: 25000}), encoding="utf-8")
                partial = json.loads(subprocess.check_output(
                    [sys.executable, "-B", str(SCRIPT), "--transcript", str(transcript), "--json"]))
                for key in ("cache_pct", "out_tok", "peak_k", "in_k", "uncached_in"):
                    self.assertIsNone(partial["metrics"][key])
                self.assertNotIn("efficiency_hints", partial)

            transcript.write_text(json.dumps({"type": "PLANNER_RESPONSE", "input_tokens": 25000,
                                              "cache_read_tokens": 0, "output_tokens": 0}), encoding="utf-8")
            zero = stats.analyze_antigravity_transcript(transcript)
            self.assertEqual((zero["cache_pct"], zero["out_tok"]), (0, 0))
            self.assertEqual(zero["uncached_in"], 25000)
            with transcript.open("a") as stream:
                stream.write('\n{"type":"PLANNER_RESPONSE",')
            broken = json.loads(subprocess.check_output(
                [sys.executable, "-B", str(SCRIPT), "--transcript", str(transcript), "--json"]))
            self.assertEqual(broken["status"], "error")

    def test_references_are_limited_to_the_managed_catalog(self):
        hits = {}
        stats.extract_skill_hits("skills/me-personal/SKILL.md skills/ME-UI/SKILL.md", hits)
        self.assertEqual(hits, {"me-ui/SKILL.md": 1})
        with TemporaryDirectory() as folder:
            for name in ("me-ui", "me-personal"):
                refs = Path(folder, name, "references")
                refs.mkdir(parents=True)
                (refs / "sample.md").touch()
            with patch.object(stats, "__file__", str(Path(folder, "0-learn/scripts/stats.py"))):
                self.assertEqual(stats.all_skill_references(), ["me-ui/references/sample.md"])


if __name__ == "__main__":
    unittest.main()
