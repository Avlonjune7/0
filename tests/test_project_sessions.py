import json
from pathlib import Path
import runpy
import tempfile
import unittest

collect = runpy.run_path(str(Path(__file__).resolve().parents[1] /
                            "skills/0-retro/scripts/project_sessions.py"))["collect"]


def meta(sid, cwd, **extra):
    return {"type": "session_meta", "payload": {"id": sid, "cwd": cwd, **extra}}


def message(text):
    return {"type": "response_item", "payload": {"type": "message", "role": "user",
            "content": [{"type": "input_text", "text": text}]}}


class ProjectSessionsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def log(self, name, *rows):
        p = self.root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
        return p

    def test_project_boundary_and_cwd_change(self):
        self.log("a.jsonl", meta("a", r"D:\Project\APP\src"), message("mine"),
                 {"type": "turn_context", "payload": {"cwd": r"D:\project\app-old"}},
                 message("other"))
        self.log("b.jsonl", meta("b", r"D:\project\app2"), message(r"D:\project\app"))
        self.log("c.jsonl", meta("c", r"D:\project\app\..\other"), message("other"))
        self.log("no-path.jsonl", meta("unknown", ""), message("mine?"))
        self.log("empty.jsonl", meta("empty", r"D:\project\app"))
        r = collect(r"d:\PROJECT\app", [self.root])
        self.assertEqual((r["found"], r["with_text"]), (2, 1))
        self.assertEqual(r["issues"], {"unattributed_files": 1, "unattributed_messages": 1})
        self.assertEqual([m["text"] for e in r["sessions"] for m in e["messages"]], ["mine"])

    def test_fork_archive_and_repeated_user_turns(self):
        rows = [meta("root", "/p"), message("again"), message("again")]
        self.log("active/a.jsonl", *rows)
        self.log("archive/a.jsonl", *rows)
        self.log("child.jsonl", meta("child", "/p", forked_from_id="root"),
                 meta("root", "/q"), message("must skip"), {"type": "event_msg",
                 "payload": {"type": "thread_settings_applied", "thread_id": "child"}},
                 message("local"))
        r = collect("/p", [self.root])
        self.assertEqual({e["id"]: [m["text"] for m in e["messages"]] for e in r["sessions"]},
                         {"root": ["again", "again"], "child": ["local"]})

    def test_claude_filters_and_corrupt_line(self):
        rows = [{"type": "user", "cwd": "/p", "sessionId": "p", "uuid": "prompt",
                 "message": {"role": "user", "content": "question"}},
                {"type": "user", "sessionId": "p", "isCompactSummary": True,
                 "message": {"content": "summary"}},
                {"type": "assistant", "sessionId": "p", "message": {"content": [
                    {"type": "thinking", "thinking": "private"}, {"type": "text", "text": "answer"}]}},
                {"type": "user", "sessionId": "p", "message": {"content": [
                    {"type": "tool_result", "content": "output"}]}}]
        path = self.log("p.jsonl", *rows, rows[0])
        with path.open("a") as f:
            f.write("\n{incomplete")
        r = collect("/p", [self.root])
        self.assertEqual(r["issues"], {"invalid_lines": 1})
        self.assertEqual([m["text"] for m in r["sessions"][0]["messages"]], ["question", "answer"])

    def test_antigravity_single_workspace_and_missing_binding(self):
        name = "brain/agy/.system_generated/logs/"
        row = {"type": "USER_INPUT", "content": "<USER_REQUEST>hey</USER_REQUEST>metadata"}
        self.log(name + "transcript_full.jsonl", dict(row, workspacePaths=["/p"]),
                 {"type": "PLANNER_RESPONSE", "content": "answer"})
        self.log(name + "transcript.jsonl", dict(row, workspacePaths=["/p"], content="truncated"))
        self.log("brain/unknown/.system_generated/logs/transcript.jsonl", row)
        self.log("brain/mixed/.system_generated/logs/transcript.jsonl",
                 dict(row, workspacePaths=["/p", "/other"]))
        r = collect("/p", [self.root / "brain"])
        self.assertEqual(r["issues"], {"unattributed_files": 2, "unattributed_messages": 2})
        self.assertEqual(r["found"], 1)
        self.assertEqual([m["text"] for m in r["sessions"][0]["messages"]], ["hey", "answer"])

    def test_antigravity_switch_and_index_only(self):
        brain = self.root / "brain"
        cache = self.root / "cache"
        cache.mkdir()
        (cache / "last_conversations.json").write_text(json.dumps(
            {"/app": "a", "/app/sub": "missing", "/app-old": "b"}))
        self.log("brain/a/.system_generated/logs/transcript.jsonl",
                 {"type": "USER_INPUT", "conversationId": "a", "content": "owned"},
                 {"type": "USER_INPUT", "conversationId": "b", "content": "foreign"})
        r = collect("/app", [brain])
        self.assertEqual((r["found"], r["with_text"]), (2, 1))
        self.assertEqual([e["id"] for e in r["sessions"]], ["a", "missing"])
        self.assertEqual(r["sessions"][0]["messages"][0]["text"], "owned")
        self.assertEqual(len(r["sessions"][0]["messages"]), 1)

    def test_spawned_child_and_plain_event_fallback(self):
        self.log("child.jsonl", meta("c", "/app", source={"subagent": {"thread_spawn":
                 {"parent_thread_id": "p"}}}), meta("p", "/other"), message("foreign"),
                 {"type": "event_msg", "payload": {"type": "thread_settings_applied", "thread_id": "c"}},
                 message("<environment_context>x</environment_context>\nplease test"),
                 {"type": "event_msg", "payload": {"type": "user_message", "message": "please test"}},
                 {"type": "event_msg", "payload": {"type": "user_message", "message": "one more"}},
                 {"type": "event_msg", "payload": {"type": "agent_message", "message": "passed"}})
        self.assertEqual([m["text"] for m in collect("/app", [self.root])["sessions"][0]["messages"]],
                         ["please test", "one more", "passed"])

    def test_claude_history_retains_missing_ids_and_excludes_sibling(self):
        folder = self.root / "projects"
        self.log("history.jsonl", {"project": "/app", "sessionId": "a"},
                 {"project": "/app/sub", "sessionId": "missing"}, {"project": "/app-old", "sessionId": "b"})
        self.log("projects/p/a.jsonl", {"type": "user", "sessionId": "a", "message": {"content": "hello"}})
        r = collect("/app", [folder])
        self.assertEqual((r["found"], r["with_text"]), (2, 1))
        self.assertEqual([e["id"] for e in r["sessions"]], ["a", "missing"])
