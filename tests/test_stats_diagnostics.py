import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "0-learn" / "scripts" / "stats.py"
SPEC = importlib.util.spec_from_file_location("stats_diagnostics", SCRIPT)
stats = importlib.util.module_from_spec(SPEC)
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
    def test_project_filter_uses_first_nonempty_directory_or_placeholder(self):
        activity = command(["test"], 0, "")
        with TemporaryDirectory() as directory:
            log = write_log(directory, [activity])
            self.assertIsNone(stats.analyze_file(log, "app"))
            self.assertEqual(stats.analyze_file(log, "-")["project"], "-")
            contexts = [{"type": "turn_context", "payload": {"cwd": cwd}}
                        for cwd in ("", "/work/MyApp", "/work/other")]
            log = write_log(directory, [activity, *contexts, activity])
            self.assertIsNone(stats.analyze_file(log, "other"))
            self.assertEqual(stats.analyze_file(log, "app"), stats.analyze_file(log))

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
        self.assertIn("1 results > 8,000 chars", out)
        self.assertNotIn(command_marker, out)
        self.assertNotIn(output_marker, out)


if __name__ == "__main__":
    unittest.main()
