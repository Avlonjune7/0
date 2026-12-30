import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from evals import agy, cases, run


class AntigravityTest(unittest.TestCase):
    def setUp(self):
        self.init = {"event": "init", "conversation_id": "one"}
        self.step = {"event": "step_update", "step_update": {
            "conversation_id": "one", "step_index": 2, "tool_name": "read_file", "state": "DONE",
            "tool_info": {"parameters": {"Path": "demo.md"}, "output": "5 lines"}}}
        self.result = {"event": "result", "result": {"conversation_id": "one", "status": "SUCCESS",
                                                       "response": "ok", "usage": {"input_tokens": 10, "cache_read_tokens": 90}}}

    def stream(self, *events):
        return "\n".join(json.dumps(e) for e in events).encode()

    def test_real_event_shape_only_completed_tools_keep_native_usage(self):
        thinking = {"event": "step_update", "step_update": {"conversation_id": "one", "text_delta": "ignored"}}
        focus = {"event": "step_update", "step_update": {
            "conversation_id": "one", "step_index": 1, "tool_name": "update_focus", "state": "DONE",
            "tool_info": {"parameters": {"focus": "Checking docs"}, "output": None}}}
        data = self.stream(self.init, thinking, focus, self.step, self.step, self.result)
        with patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], 0, data)) as app:
            commands, answer, usage = agy.execute(Path.cwd(), "agy", "test", "low", "sample")
        args = app.call_args.args[0]
        self.assertIn("--sandbox", args)
        self.assertIn("--no-server", args)
        self.assertEqual(args[args.index("--mode") + 1], "plan")
        self.assertTrue(app.call_args.kwargs["check"])
        self.assertEqual(commands, [{"command": "read_file demo.md", "tool": "read_file", "aggregated_output": "5 lines",
                                         "exit_code": 0}])
        self.assertEqual(answer, "ok")
        self.assertEqual(usage, {"input_tokens": 10, "cached_input_tokens": None, "cache_read_tokens": 90, "output_tokens": None})

    def test_truncated_mixed_failed_and_invalid_usage(self):
        for events in ([], [self.init, self.step], [self.result], [self.init, self.result, self.step]):
            with self.assertRaises(ValueError):
                agy.parse(self.stream(*events))
        for changes in ({"conversation_id": "two"}, {"status": "FAILED"}, {"response": " "},
                        {"usage": {"input_tokens": True}}, {"usage": {"output_tokens": -1}}):
            event = {"event": "result", "result": {**self.result["result"], **changes}}
            with self.assertRaises(ValueError):
                agy.parse(self.stream(self.init, event))

    def test_success_after_a_denied_action_is_incomplete(self):
        result = {**self.result["result"], "denied_actions": [{"action": "command"}]}
        with self.assertRaises(PermissionError):
            agy.parse(self.stream(self.init, {"event": "result", "result": result}))

    def test_optional_read_rules_are_per_process_and_limited_to_managed_skills(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(Path, "home", return_value=Path(tmp).resolve()):
            root = Path.home() / ".agents/skills"
            for name in (*agy.SKILLS, "personal"):
                (root / name).mkdir(parents=True)
            data = self.stream(self.init, self.result)
            with patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], 0, data)) as app:
                agy.execute(Path(tmp), "agy", "test", "low", "question", local=True)
                args = app.call_args.args[0]
                settings = json.loads(args[args.index("--settings") + 1])
                expected = [f"read_file({root / name})" for name in agy.SKILLS]
                self.assertEqual(settings, {"permissions": {"allow": expected}})
                self.assertNotIn("--add-dir", args)
                self.assertNotIn("--dangerously-skip-permissions", args)
                (root / agy.SKILLS[0]).rmdir()
                with self.assertRaises(ValueError):
                    agy.execute(Path(tmp), "agy", "test", "low", "question", local=True)

    def test_manual_cases_keep_the_native_command_first(self):
        for case, name in (("T-21", "0-audit"), ("T-25", "0-ops"), ("T-46", "0-ui")):
            with self.subTest(case=case):
                self.assertTrue(cases.prompt(case).startswith(f"${name} "))
                init = {**self.init, "init": {"expanded_commands": [{"type": "skill", "name": name}]}}
                data = self.stream(init, self.result)
                with patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], 0, data)) as app:
                    _, _, usage = agy.execute(Path.cwd(), "agy", "test", "low", cases.prompt(case, "agy"))
                self.assertTrue(app.call_args.args[0][-1].startswith(f"/{name} 只读环境"))
                self.assertEqual(usage["expanded_skill"], name)

    def test_native_skill_expansion_needs_the_matching_init_event(self):
        self.assertFalse(cases.prompt("T-68", "agy").startswith("/"))
        self.step["step_update"]["tool_info"]["parameters"]["Path"] = "cases.md"
        for kind, name, expected in (("skill", "0-audit", "PASS"), ("skill", "other", "FAIL"),
                                     ("command", "0-audit", "FAIL")):
            init = {**self.init, "init": {"expanded_commands": [{"type": kind, "name": name}]}}
            for case, reads in (("T-21", ()), ("T-68", (self.step,))):
                result = {**self.result["result"], "response": json.dumps(cases.CASES[case].answer)}
                data = self.stream(init, *reads, {"event": "result", "result": result})
                with patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], 0, data)) as app:
                    row = run.trial(case, "agy", "low", "sample", "agy")
                self.assertEqual(app.call_args.args[0][-1].startswith("/0-audit 只读环境"), case == "T-21")
                self.assertEqual((row["status"], row["commands"]), (expected, len(reads)))
                self.assertEqual(row.get("expanded_skill"), "0-audit" if expected == "PASS" else None)
        with self.assertRaises(ValueError):
            agy.parse(self.stream({**self.init, "init": {"expanded_commands": ["0-audit"]}}, self.result))
