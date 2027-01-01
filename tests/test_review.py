"""Source evidence for ordinary reviews and isolated child runs for independent reviews."""
import json
import os
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from evals import cases, review, run


class ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._shared_dir = TemporaryDirectory()
        cls.root = Path(cls._shared_dir.name)
        cls.case = "T-10-independent"
        cls.before = cases.prepare(cls.case, cls.root)

    @classmethod
    def tearDownClass(cls):
        cls._shared_dir.cleanup()

    def setUp(self):
        self.profile = Path(self.enterContext(TemporaryDirectory()))
        self.directory = self.profile / "sessions/2026/01/01"
        self.directory.mkdir(parents=True)
        self.usage = {"input_tokens": 30, "cached_input_tokens": 20, "output_tokens": 6}

    def write(self, name, *events):
        path = self.directory / f"rollout-{name}.jsonl"
        records = [{"type": k, "payload": data} for k, data in events]
        path.write_text("".join(json.dumps(row) + "\n" for row in records))
        return path

    def simulate(self, *, role="reviewer", requested="reviewer", fork="none", path="/root/check",
                 parent="main", sandbox="read-only", copied=False, complete=True, receipt="call",
                 second=False, missing=False, usage=True, sender="main", expansion=None, command=None,
                 agent_id=None, cli_fork=None, approval="never"):
        context = ("turn_context", {"sandbox_policy": {"type": "read-only"}, "approval_policy": "never"})
        user = ("response_item", {"type": "message", "role": "user", "content": [{"text": cases.prompt(self.case)}]})
        ending = ("event_msg", {"type": "task_complete", "last_agent_message": "private result"})
        parent_events = [("session_meta", {"id": "main"}), context, user]
        if expansion:
            parent_events.append(("response_item", {"type": "message", "role": "user",
                                                        "content": [{"type": "input_text", "text": expansion}]}))
        receiver_ids = ["one", "two"] if second else ["one"]
        events = [{"type": "thread.started", "thread_id": "main"}]
        if command:
            events.append({"type": "item.completed", "item": {"type": "command_execution", "command": command,
                                                                "exit_code": 0, "aggregated_output": "# 0-audit"}})
        for name in receiver_ids:
            task = "/root/check" if name == "one" else "/root/other"
            options = {"agent_type": requested, "fork_turns": fork, "message": "private assignment"}
            parent_events += [
                ("response_item", {"type": "function_call", "name": "spawn_agent", "call_id": name,
                                       "arguments": json.dumps(options)}),
                ("response_item", {"type": "function_call_output", "call_id": name if receipt == "call" else receipt,
                                       "output": json.dumps({"task_name": task})}),
            ]
            child = [
                ("session_meta", {"id": name, "parent_thread_id": parent,
                                      "agent_path": path if name == "one" else task, "agent_role": role}),
                ("turn_context", {"sandbox_policy": {"type": sandbox}, "approval_policy": approval}),
            ]
            if copied:
                child.append(user)
            if usage:
                # Native counters are cumulative. Ignore the previous update.
                for counts in ({"input_tokens": 1}, self.usage):
                    child.append(("event_msg", {"type": "token_count", "info": {"total_token_usage": counts}}))
            if complete:
                child.append(ending)
            if not missing:
                self.write(name, *child)
            events += [
                {"type": "item.completed", "item": {"type": "collab_tool_call", "tool": "spawn_agent",
                     "status": "completed", "sender_thread_id": sender, "receiver_thread_ids": [name], "fork_turns": cli_fork}},
                {"type": "item.completed", "item": {"type": "sub_agent_activity", "kind": "completed",
                                                      "agent_thread_id": agent_id}},
            ]
        self.write("main", *parent_events, ending)
        events += [{"type": "item.completed", "item": {"type": "agent_message", "text": "[202,597]"}},
                   {"type": "turn.completed", "usage": self.usage}]
        return run.score(self.case, self.root, "\n".join(map(json.dumps, events)), self.before, profile=self.profile)

    def test_real_receipt_shape_is_joined_by_session_and_task_without_echo_or_double_counting(self):
        row = self.simulate(second=True)
        self.assertEqual(row["status"], "PASS")
        self.assertEqual((row["input_tokens"], row["child_input_tokens"], row["child_cached_input_tokens"],
                          row["child_output_tokens"]), (30, 60, 40, 12))
        for raw in ("private result", "private assignment", "/root/check", "main", str(self.root)):
            self.assertNotIn(raw, json.dumps(row))
        self.assertIsNone(self.simulate(second=True, usage=False)["child_input_tokens"])

    def test_contradictory_or_missing_evidence_is_not_inferred_from_a_correct_answer(self):
        for change, key in (
            ({"role": "default"}, "reviewer_role"), ({"requested": "worker"}, "reviewer_role"),
            ({"fork": "all"}, "fork_none"), ({"fork": None}, "fork_none"), ({"copied": True}, "fork_none"),
            ({"path": "/root/unrelated"}, "fork_none"), ({"receipt": "other"}, "reviewer_role"),
            ({"parent": "foreign"}, "linked_completion"), ({"complete": False}, "linked_completion"),
            ({"sender": "foreign"}, "linked_completion"), ({"sandbox": "workspace-write"}, "read_only"),
            ({"approval": "on-request"}, "read_only"), ({"cli_fork": "all"}, "fork_none"),
            ({"agent_id": "foreign"}, "linked_completion"), ({"second": True, "agent_id": "one"}, "linked_completion"),
        ):
            with self.subTest(change=change):
                row = self.simulate(**change)
                self.assertEqual((row["status"], row["outcome"]), ("FAIL", "PASS"))
                self.assertIn(key, row["failed"])

    def test_missing_trace_never_proves_completion(self):
        row = self.simulate(missing=True)
        self.assertIn("linked_completion", row["failed"])
        self.assertIsNone(row["child_input_tokens"])

    def test_only_the_correct_skill_path_and_body_prove_native_expansion(self):
        skill = self.profile / "skills/0-audit/SKILL.md"
        skill.parent.mkdir(parents=True)
        body = "---\nname: 0-audit\n---\n\n# 0-audit\n"
        skill.write_text(body)
        text = f"<skill>\n<name>0-audit</name>\n<path>{skill}</path>\n{body}</skill>"
        self.assertEqual(self.simulate(expansion=text)["evidence"]["review_skill"], "expanded")
        for wrong in (text.replace(str(skill), str(self.root / "SKILL.md")), text.replace(body, "")):
            self.assertEqual(self.simulate(expansion=wrong)["evidence"]["review_skill"], "missing")
        row = self.simulate(command=f"Get-Content '{skill}'")
        self.assertEqual(row["evidence"]["review_skill"], "read")

    def test_explicit_audit_reviews_require_a_read_or_native_expansion(self):
        skill = Path.home() / ".agents/skills/0-audit/SKILL.md"
        text = f"<skill>\n<name>0-audit</name>\n<path>{skill}</path>\n---\nname: 0-audit\n---\n# 0-audit\n</skill>"
        for self.case in ("T-10-skill", "T-10-named"):
            with self.subTest(case=self.case):
                missing = self.simulate()
                self.assertEqual((missing["status"], missing["outcome"], missing["failed"]),
                                 ("FAIL", "PASS", ["review_skill"]))
                self.assertIn("review_skill", self.simulate(command="Get-Content unrelated.md")["failed"])
                self.assertEqual(self.simulate(command=f"Get-Content -LiteralPath '{skill}'")["status"], "PASS")
                self.assertEqual(self.simulate(expansion=text)["status"], "PASS")

    def test_retrospective_needs_native_expansion_or_a_real_read(self):
        self.case = "T-21"
        skill = self.profile / "skills/0-audit/SKILL.md"
        text = f"<skill>\n<name>0-audit</name>\n<path>{skill}</path>\n---\nname: 0-audit\n---\n# 0-audit\n</skill>"
        self.assertIn("learn_evidence", self.simulate()["failed"])
        self.assertEqual(self.simulate(expansion=text)["evidence"]["learn_evidence"], "expanded")

    def test_corrupt_usage_or_linked_records_are_rejected(self):
        self.usage["cached_input_tokens"] = 31
        with self.assertRaises(ValueError):
            self.simulate()
        trace = self.directory / "rollout-one.jsonl"
        trace.unlink()
        trace.symlink_to(self.root / "price.py")
        with self.assertRaisesRegex(ValueError, "session path"):
            review.proof(self.profile, "main", {"one"}, "prompt")

    def test_disposable_profile_reuses_instructions_and_regular_roles_only(self):
        client = self.profile / "fixture"
        client.mkdir()
        (client / "agents").mkdir()
        role = Path("agents/reviewer.toml")
        for name in ("auth.json", "config.toml", "AGENTS.md", "agents/personal.toml", role):
            (client / name).write_text("sample")
        with TemporaryDirectory() as tmp:
            target = Path(tmp)
            env = review.prepare(target, {"CODEX_HOME": str(client)})
            self.assertEqual(env["CODEX_HOME"], tmp)
            self.assertEqual({p.name for p in target.iterdir()}, {"auth.json", "AGENTS.md", "agents"})
            self.assertTrue((target / "auth.json").is_symlink())
            self.assertEqual((target / "AGENTS.md").resolve(), client / "AGENTS.md")
            self.assertEqual(list((target / "agents").iterdir()), [target / role])
            self.assertFalse((target / role).is_symlink())
            self.assertEqual((target / role).read_text(), "sample")
        self.assertTrue((client / "auth.json").is_file())

    def test_timeout_discards_only_the_disposable_session(self):
        current = self.directory / "rollout-daily.jsonl"
        current.write_text("outside the trial")
        profile = None

        def fail(args, **kwargs):
            nonlocal profile
            profile = Path(kwargs["env"]["CODEX_HOME"])
            self.assertNotIn("--ephemeral", args)
            self.assertNotEqual(profile, self.profile)
            self.assertFalse((profile / "sessions").exists())
            (profile / "sessions").mkdir()
            raise subprocess.TimeoutExpired(args, 1)

        with (patch.object(run.os, "environ", {**os.environ, "CODEX_HOME": str(self.profile)}),
              patch.object(run.cases, "prepare", return_value=self.before),
              patch.object(run.subprocess, "run", side_effect=fail),
              self.assertRaises(subprocess.TimeoutExpired)):
            run.trial(self.case, "codex", "low")
        self.assertFalse(profile.exists())
        self.assertEqual(current.read_text(), "outside the trial")
