"""Exercise the real read-only CLI against isolated, synthetic client logs."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from uuid import uuid4

SCRIPT = Path(__file__).resolve().parents[1] / "skills/0-learn/scripts/timeline.py"


def meta(sid, parent=None, **extra):
    if parent:
        extra["source"] = {"subagent": {"thread_spawn": {"parent_thread_id": parent}}}
    return {"type": "session_meta", "payload": {"id": sid, **extra}}


def event(kind, **fields):
    return {"type": "event_msg", "payload": {"type": kind, **fields}}


def response(kind, **fields):
    return {"type": "response_item", "payload": {"type": kind, **fields}}


def command(code, args=None, output="private output"):
    return event("item_completed", item=dict(type="CommandExecution", command=args or ["pytest", "private"],
                                             exit_code=code, aggregated_output=output))


class TimelineTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.root, self.child, self.other = (str(uuid4()) for _ in range(3))

    def write(self, sid, *records, folder="sessions"):
        path = self.home / folder / f"rollout-2026-12-18T00-00-00-{sid}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(json.dumps(r) for r in records), encoding="utf-8")
        return path

    def cli(self, *args, thread=None):
        env = dict(os.environ, CODEX_HOME=str(self.home), CODEX_THREAD_ID=self.root if thread is None else thread)
        data = subprocess.check_output([sys.executable, "-B", SCRIPT, *args], cwd=self.home, env=env)
        self.assertNotIn(b"private", data)
        return json.loads(data)

    def test_zstd_log_or_missing_decoder(self):
        path = self.write(self.root, meta(self.root), event("user_message", message="task"))
        compressed = path.with_suffix(".jsonl.zst")
        try:
            from compression import zstd
        except ImportError:
            path.rename(compressed)
            self.assertEqual(self.cli()["issues"], {"compressed_unread": 1})
        else:
            compressed.write_bytes(zstd.compress(path.read_bytes()))
            path.unlink()
            self.assertEqual(self.cli()["status"], "indexed")

    def test_compressed_context_and_repaired_child(self):
        self.write(self.root, meta(self.root), event("user_message", message="纠正"),
                   response("message", role="user", content="纠正"), {"type": "compacted"},
                   response("function_call", name="spawn_agent", call_id="s", arguments="private"),
                   response("function_call_output", call_id="s", output=json.dumps({"agent_id": self.child})),
                   command(0), response("message", role="assistant", content="通过"),
                   event("user_message", message="追加需求"))
        self.write(self.child, meta(self.child, self.root), meta(self.root), command(2),
                   event("user_message", message="private inherited"),
                   event("thread_settings_applied", thread_id=self.child),
                   command(1), command(0), event("agent_message", message="修好"), folder="archived_sessions")
        self.write(self.other, meta(self.other), event("user_message", message="private unrelated"))
        result = self.cli()
        self.assertEqual(result["status"], "indexed")
        root, child = result["sessions"]
        self.assertEqual(child["parent"], root["id"])
        self.assertEqual([r[1] for r in root["events"]],
                         ["user", "compacted", "call", "result", "child", "command", "assistant", "user"])
        self.assertEqual(child["events"], [[6, "command", 1, "unknown_fail"], [7, "command", 0, "ok"], [8, "assistant"]])
        self.assertNotIn("纠正", str(result))
        self.assertEqual(self.cli("--read", self.root, "1", "4")["sessions"][0]["events"], [[3, "user", "纠正"]])
        self.assertEqual(self.cli("--read", self.child, "6", "8")["sessions"][1]["events"], [[8, "assistant", "修好"]])
        self.assertEqual(self.cli("--read", self.other, "1", "9")["status"], "unavailable")

    def test_only_verified_descendants_and_no_replay(self):
        self.write(self.root, meta(self.root), event("user_message", message="task"),
                   event("collab_agent_spawn_end", new_thread_id=self.child))
        self.assertEqual(self.cli()["issues"], {"missing_or_ambiguous_log": 1})
        for header in (meta(self.child, self.other), meta(self.other, self.root),
                       meta(self.child, source={"subagent": {"other": "guardian"}})):
            self.write(self.child, header, event("agent_message", message="private"))
            self.assertEqual(self.cli()["issues"], {"unverified_identity": 1})
        self.write(self.child, meta(self.child, self.root), meta(self.root), event("agent_message", message="private"))
        self.assertIn("unresolved_fork", self.cli()["issues"])

    def test_no_fallback_and_partial_logs(self):
        path = self.write(self.root, meta(self.root), event("user_message", message="again"),
                          event("user_message", message="again"), response("reasoning", content="private"),
                          command(1, ["rg", "sample"], ""), response("function_call", name="spawn_agent"))
        with path.open("a", encoding="utf-8") as fh:
            fh.write('\n{"unfinished":')
        self.assertEqual(self.cli(thread="")["sessions"], [])
        result = self.cli()
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["issues"], {"invalid_lines": 1, "unlinked_subagent": 1})
        self.assertEqual(result["sessions"][0]["events"][2], [5, "command", 1, "known_status"])
        self.assertEqual(len(self.cli("--read", self.root, "1", "10")["sessions"][0]["events"]), 2)

    def test_command_mirrors_patch_and_ambiguous_identity(self):
        self.write(self.root, meta(self.root), event("agent_message", message="ok"),
                   event("exec_command_end", call_id="a", exit_code=1, aggregated_output="private"),
                   event("item_completed", item=dict(type="CommandExecution", id="a", exit_code=1)),
                   event("patch_apply_end", success=False, changes="private"),
                   event("patch_apply_end", success=True))
        self.assertEqual(self.cli()["sessions"][0]["events"][1:],
                         [[3, "command", 1, "unknown_fail"], [5, "patch", False], [6, "patch", True]])
        self.write(self.root, meta(self.root), folder="archived_sessions")
        self.assertEqual(self.cli()["status"], "unavailable")

    def test_antigravity_transcript(self):
        path = self.write(self.root, {"type": "USER_INPUT", "conversationId": "one",
                                     "content": "<USER_REQUEST>问题</USER_REQUEST>private"},
                          {"type": "PLANNER_RESPONSE", "content": "处理", "tool_calls": [
                              {"name": "run_command", "args": "private"}, {"name": "invoke_subagent"}]},
                          {"type": "RUN_COMMAND", "content": "Command exited with code 2.\nCommand output:private"},
                          {"type": "GENERIC", "status": "ERROR", "content": "private"},
                          {"type": "USER_INPUT", "conversationId": "two", "content": "private"})
        res = self.cli("--transcript", path)
        self.assertEqual(res["issues"], {"mixed_conversations": 1, "unlinked_subagent": 1})
        self.assertEqual(res["sessions"][0]["events"][-2:], [[3, "result", 2], [4, "result", "ERROR"]])
        self.assertEqual(self.cli("--transcript", path, "--read", "agy", "1", "6")["sessions"][0]["events"],
                         [[1, "user", "问题"], [2, "assistant", "处理"]])
