from compression import zstd
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

_SPEC = importlib.util.spec_from_file_location(
    "project_sessions_mod",
    Path(__file__).resolve().parents[1] / "skills/0-learn/scripts/project_sessions.py",
)
mod = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(mod)
collect = mod.collect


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

    def test_normalize_mirrored_and_event_only_user_messages_before_deduplication(self):
        context = ("# AGENTS.md instructions for /p\n<INSTRUCTIONS>rules</INSTRUCTIONS>"
                   "<environment_context>env</environment_context>\n")

        def event(text):
            return {"type": "event_msg", "payload": {"type": "user_message", "message": context + text}}

        self.log("a.jsonl", meta("a", "/p"), event(""), event("again"), message(context + "again"),
                 event("again"), message("again"), event("event only"))
        result = collect("/p", [self.root])
        self.assertEqual([m["text"] for m in result["sessions"][0]["messages"]], ["again", "again", "event only"])
        summary = collect("/p", [self.root], summary_only=True)
        self.assertEqual(summary["total_messages"], 3)
        self.assertEqual(summary["total_chars"], len("againagainevent only"))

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

    def test_cli_window_filters_messages_before_summary(self):
        start, end = "2026-12-11T08:00:00+08:00", "2026-12-18T08:00:00+08:00"
        rows = [meta("a", "/p"), message("undated"), dict(message("naive"), timestamp="2026-12-14T20:00"),
                dict(message("before"), timestamp="2026-12-10T23:59:59.999Z"),
                dict(message("start"), timestamp="2026-12-11T00:00:00Z"),
                dict(message("end"), timestamp=end)]
        self.log("a.jsonl", *rows)
        self.log("archive/a.jsonl", *rows)
        self.log("old.jsonl", meta("old", "/p"), dict(message("old"), timestamp="2025-01-01T00:00:00Z"))
        self.log("other.jsonl", meta("other", "/p2"), dict(message("neighbor"), timestamp=start))
        self.log("transcript.jsonl", {"conversationId": "b", "cwd": "/p", "type": "USER_INPUT",
                                     "content": "inside", "created_at": "2026-12-17T23:59:59.999Z"})
        cmd = [sys.executable, "-B", mod.__file__, "/p", "--logs", self.root, "--since", start, "--until", end]
        report = json.loads(subprocess.check_output(cmd))
        self.assertEqual(report["found"], 2)
        self.assertEqual(report["issues"], {"undated_messages": 2})
        self.assertEqual({s["id"]: [m["text"] for m in s["messages"]] for s in report["sessions"]},
                         {"a": ["start"], "b": ["inside"]})
        summary = json.loads(subprocess.check_output([*cmd, "--summary-only"]))
        self.assertEqual((summary["total_messages"], summary["total_chars"]), (2, 11))
        self.assertNotIn("inside", str(summary))
        self.assertEqual(summary["window"], report["window"])

    def test_cli_rejects_ambiguous_or_empty_window(self):
        cmd = [sys.executable, "-B", mod.__file__, "/p", "--logs", self.root]
        end = "2026-12-18T00:00:00Z"
        for start in ("bad", "2026-12-17T00:00", end, "2026-12-19T00:00:00Z"):
            result = subprocess.run([*cmd, "--since", start, "--until", end], capture_output=True)
            self.assertEqual(result.returncode, 2)
            self.assertFalse(result.stdout)

    def test_windows_scan_avoids_spawn_for_small_plain_batches(self):
        self.log("small.jsonl", meta("test", "/p"), message("text"))
        small = self.root / "small.jsonl"
        self.assertFalse(mod.use_parallel_scan([small] * 63))
        self.assertFalse(mod.use_parallel_scan([small] * 512))
        self.assertTrue(mod.use_parallel_scan([small] * 513))
        self.assertTrue(mod.use_parallel_scan([small] * 63 + [self.root / "missing.jsonl"]))
        self.assertTrue(mod.use_parallel_scan([small] * 63 + [self.log_zst("archive.jsonl.zst")]))
        with patch.object(Path, "stat") as stat:
            stat.return_value.st_size = 128 * 1024 - 1
            self.assertFalse(mod.use_parallel_scan([small] * 64))
            stat.return_value.st_size += 1
            self.assertTrue(mod.use_parallel_scan([small] * 64))

    def test_wide_directory_preserves_root_order_dedup_and_errors(self):
        self.log("root.jsonl")
        for n in reversed(range(63)):
            self.log(f"{n:02}/nested/log.jsonl")
        with patch.object(mod, "ThreadPoolExecutor") as pool:
            list(mod.log_paths(self.root, set(), mod.Counter(), workers=8))
            pool.assert_not_called()

        self.log("63/transcript.jsonl")
        self.log("63/transcript_full.jsonl")
        self.log_zst("63/extra.jsonl.zst")
        self.log("00/first.jsonl")
        expected = [self.root / "root.jsonl", self.root / "00/first.jsonl",
                    *(self.root / f"{n:02}/nested/log.jsonl" for n in range(63)),
                    self.root / "63/extra.jsonl.zst", self.root / "63/transcript_full.jsonl"]
        with patch.object(mod, "ThreadPoolExecutor", wraps=mod.ThreadPoolExecutor) as pool:
            for workers in (1, 8):
                seen, issues = set(), mod.Counter()
                self.assertEqual(list(mod.log_paths(self.root, seen, issues, workers)), expected)
                self.assertEqual(list(mod.log_paths(self.root / "00", seen, issues, workers)), [])
                self.assertEqual(issues, {})
            pool.assert_called_once_with(max_workers=8)

    def test_subtree_skips_directory_symlink_and_reports_walk_error(self):
        with patch.object(mod.os.path, "islink", return_value=True):
            self.log("ignored.jsonl")
            self.assertEqual(mod.subtree_logs(self.root), ([], {}))
        self.assertEqual(mod.subtree_logs(self.root / "missing"), ([], {"unreadable_directories": 1}))

    def test_parallel_cli_matches_serial_order_and_deduplication(self):
        for n in range(64):
            self.log(f"{n:02}.jsonl", meta("thread", "/p"), message(str(n)), message("repeat"))
        self.log("archived.jsonl", meta("thread", "/p"), message("repeat"), message("repeat"))
        self.log("guardian.jsonl", meta("g", "/p", source={"subagent": {"other": "guardian"}}))
        self.log("empty.jsonl", meta("empty", "/p"))
        self.log("invalid.jsonl", [])
        # Keep this CLI test on the real process-pool path even on Windows.
        with (self.root / "00.jsonl").open("ab") as log:
            log.write(b"\n")
            for _ in range(128):
                log.write(b" " * 65535 + b"\n")
        self.assertTrue(mod.use_parallel_scan(list(self.root.glob("*.jsonl"))))
        for sid in ("first", "second"):
            self.log(f"{sid}.jsonl", meta(sid, "/p"), message("shared"))
        expected = collect("/p", [self.root])
        output = subprocess.check_output([sys.executable, "-B", mod.__file__, "/p", "--logs", str(self.root)])
        self.assertEqual(json.loads(output), expected)
        messages = {e["id"]: [m["text"] for m in e["messages"]] for e in expected["sessions"]}
        self.assertEqual(messages["first"], ["shared"])
        self.assertEqual(messages["second"], ["shared"])
        self.assertEqual(messages["thread"], ["0", "repeat", *map(str, range(1, 64)), "repeat"])
        self.assertEqual(expected["issues"], {"invalid_lines": 1, "unattributed_files": 1})

    def test_codex_filters_and_corrupt_line(self):
        path = self.log("p.jsonl", meta("p", "/p"), message("question"),
                        {"type": "response_item", "payload": {"type": "message", "role": "assistant",
                         "content": [{"type": "thinking", "text": "private"}, {"type": "output_text", "text": "answer"}]}},
                        {"type": "response_item", "payload": {"type": "function_call_output", "output": "private"}})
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
        self.log(name + "chunks/transcript_full/00000000.jsonl", dict(row, content="duplicate chunk"))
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

    def test_guardians_excluded_by_source_once_per_project_session(self):
        guardian = {"subagent": {"other": "guardian"}}
        approval = (meta("g", "/app", source=guardian), message("approval history"),
                    {"type": "event_msg", "payload": {"type": "agent_message", "message": "allow"}})
        self.log("active/g.jsonl", *approval)
        self.log_zst("archive/g.jsonl.zst", *approval)
        self.log("empty.jsonl", meta("empty", "/app", source=guardian))
        self.log("outside.jsonl", meta("foreign", "/app-old", source=guardian), message("/app"))
        self.log("switch.jsonl", meta("switch", "/other", source=guardian),
                 {"type": "turn_context", "payload": {"cwd": "/app/sub"}}, message("hidden"))
        self.log("user.jsonl", meta("user", "/app", source="vscode"), message("guardian"))
        self.log("agent.jsonl", meta("agent", "/app", source={"subagent": {"other": "reviewer"}}),
                 message("review"))
        self.log("worker.jsonl", meta("worker", "/app", source={"subagent": {"thread_spawn": {}}}),
                 meta("inherited", "/app", source=guardian), message("inherited approval"),
                 {"type": "event_msg", "payload": {"type": "thread_settings_applied", "thread_id": "worker"}},
                 message("implementation"))
        r = collect("/app", [self.root])
        self.assertEqual(r["excluded_guardians"], 3)
        self.assertEqual((r["found"], r["with_text"]), (3, 3))
        self.assertEqual({e["id"]: [m["text"] for m in e["messages"]] for e in r["sessions"]},
                         {"user": ["guardian"], "agent": ["review"], "worker": ["implementation"]})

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

    def log_zst(self, name, *rows):
        p = self.root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        payload = "\n".join(json.dumps(r) for r in rows).encode("utf-8")
        p.write_bytes(zstd.compress(payload))
        return p

    def test_codex_zstd_plain_priority_and_corruption(self):
        self.log("a.jsonl", meta("a", "/app"), message("plain-only"))
        self.log_zst("b.jsonl.zst", meta("b", "/app"), message("zst-only"))
        self.log("c.jsonl", meta("c", "/app"), message("plain"))
        self.log_zst("c.jsonl.zst", meta("c", "/app"), message("stale"))

        r = collect("/app", [self.root])
        self.assertEqual(r["issues"], {})
        self.assertEqual({e["id"]: [m["text"] for m in e["messages"]] for e in r["sessions"]},
                         {"a": ["plain-only"], "b": ["zst-only"], "c": ["plain"]})

        (self.root / "b.jsonl.zst").write_bytes(b"corrupt")
        r = collect("/app", [self.root])
        self.assertEqual(r["issues"], {"unreadable_files": 1})
        self.assertEqual({e["id"]: [m["text"] for m in e["messages"]] for e in r["sessions"]},
                         {"a": ["plain-only"], "c": ["plain"]})

    def test_summary_only_omits_message_text_and_aggregates_stats(self):
        secret_body = "SYNTHETIC_LARGE_CONVERSATION_BODY_MUST_NOT_APPEAR"
        self.log("codex.jsonl",
                 meta("c1", "/app"),
                 {"type": "response_item", "timestamp": "2026-12-01T10:00:00Z",
                  "payload": {"type": "message", "role": "user", "content": [{"type": "input_text", "text": secret_body}]}},
                 {"type": "response_item", "timestamp": "2026-12-01T10:05:00Z",
                  "payload": {"type": "message", "role": "assistant", "content": [{"type": "output_text", "text": "done"}]}})
        self.log("empty.jsonl", meta("c2", "/app"))
        self.log("brain/a/.system_generated/logs/transcript.jsonl",
                 {"type": "USER_INPUT", "workspacePaths": ["/app"], "timestamp": "invalid-private-time", "content": "hi"})

        out = subprocess.check_output(
            [sys.executable, "-B", mod.__file__, "/app", "--logs", str(self.root), "--summary-only"],
            text=True, encoding="utf-8",
        )
        self.assertNotIn(secret_body, out)
        self.assertNotIn("invalid-private-time", out)
        full = collect("/app", [self.root])
        self.assertIn(secret_body, json.dumps(full))
        self.assertNotIn("summary_only", full)
        data = json.loads(out)
        self.assertTrue(data["summary_only"])
        self.assertEqual((data["found"], data["with_text"]), (3, 2))
        self.assertEqual(data["by_client"], {"antigravity": 1, "codex": 2})
        self.assertEqual(data["total_messages"], 3)
        self.assertEqual(data["total_chars"], len(secret_body) + len("done") + len("hi"))
        by_id = {e["id"]: e for e in data["sessions"]}
        for entry in data["sessions"]:
            self.assertNotIn("messages", entry)
        self.assertEqual(by_id["c1"]["message_count"], 2)
        self.assertEqual((by_id["c1"]["user_messages"], by_id["c1"]["assistant_messages"]), (1, 1))
        self.assertEqual(by_id["c1"]["first_time"], "2026-12-01T10:00:00+00:00")
        self.assertEqual(by_id["c1"]["last_time"], "2026-12-01T10:05:00+00:00")
        self.assertEqual((by_id["c2"]["message_count"], by_id["c2"]["chars"], by_id["c2"]["first_time"]), (0, 0, ""))
