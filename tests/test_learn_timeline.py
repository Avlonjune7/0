"""Exercise the real read-only CLI against isolated, synthetic client logs."""
from compression import zstd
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


def activity(owner, call_id, child, kind="started"):
    return event("item_completed", thread_id=owner, item=dict(
        type="SubAgentActivity", kind=kind, id=call_id, agent_thread_id=child, agent_path="/root/private"))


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

    def test_missing_child_metrics_are_unknown(self):
        self.write(self.root, meta(self.root), event("user_message", message="request"),
                   event("task_complete", duration_ms=500), event("collab_agent_spawn_end", new_thread_id=self.child))
        self.write(self.child, meta(self.child, self.root), event("agent_message", message="reply"))
        summary = self.cli("--stats")["stats"]
        self.assertIsNone(summary["agent_sum_sec"])
        for key in ("in_k", "out_tok", "sec"):
            self.assertIsNone(summary["subagents_total"][key])

    def test_zstd_log_and_corruption(self):
        path = self.write(self.root, meta(self.root), event("user_message", message="task"))
        compressed = path.with_suffix(".jsonl.zst")
        compressed.write_bytes(zstd.compress(path.read_bytes()))
        path.unlink()
        self.assertEqual(self.cli()["status"], "indexed")
        compressed.write_bytes(b"corrupt")
        self.assertEqual(self.cli()["issues"], {"unreadable_log": 1})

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

    def test_activity_links_task_only_output_and_counts_each_child_once(self):
        started = activity(self.root, "s", self.child)
        self.write(self.root, meta(self.root), event("user_message", message="task"),
                   response("function_call", name="spawn_agent", call_id="s"),
                   started, response("function_call_output", call_id="s", output='{"task_name":"/root/private"}'),
                   started, activity(self.root, "done", self.child, "completed"))
        self.write(self.child, meta(self.child, self.root), command(1), command(0),
                   event("agent_message", message="fixed"))
        result = self.cli("--stats")
        self.assertEqual(result["status"], "indexed")
        root, child = result["sessions"]
        self.assertEqual([e for e in root["events"] if e[1] == "child"], [[4, "child", self.child]])
        self.assertEqual(child["parent"], self.root)
        stats = result["stats"]
        self.assertEqual(stats["main"]["agents"], 1)
        self.assertEqual(stats["subagents_total"]["count"], 1)
        self.assertEqual(stats["subagents_total"]["cmds"], 2)
        self.assertEqual(stats["subagents_total"]["fail"], 1)
        self.assertEqual(self.cli("--read", self.child, "4", "4")["sessions"][1]["events"],
                         [[4, "assistant", "fixed"]])

    def test_activity_requires_matching_spawn_and_verified_parent(self):
        prefix = (meta(self.root), event("user_message", message="task"),
                  response("function_call", name="spawn_agent", call_id="s"))
        self.write(self.child, meta(self.child, self.root), event("agent_message", message="private"))
        self.write(self.root, *prefix, activity(self.other, "s", self.child),
                   activity(self.root, "other", self.child), activity(self.root, "s", self.child, "completed"),
                   activity(self.root, "s", "bad-id"), activity(self.root, "s", self.root))
        result = self.cli()
        self.assertEqual(result["issues"], {"unlinked_subagent": 1})
        self.assertEqual(len(result["sessions"]), 1)
        self.write(self.root, *prefix, activity(self.root, "s", self.child))
        self.write(self.child, meta(self.child, self.other), event("agent_message", message="private"))
        self.assertEqual(self.cli()["issues"], {"unverified_identity": 1})

    def test_activity_and_legacy_events_share_one_link(self):
        self.write(self.root, meta(self.root), event("user_message", message="task"),
                   response("function_call", name="spawn_agent", call_id="s"),
                   activity(self.root, "s", self.child),
                   response("function_call_output", call_id="s", output=json.dumps({"agent_id": self.child})),
                   event("collab_agent_spawn_end", call_id="s", new_thread_id=self.child))
        self.write(self.child, meta(self.child, self.root), event("agent_message", message="ok"))
        result = self.cli()
        self.assertEqual(result["status"], "indexed")
        links = [e for e in result["sessions"][0]["events"] if e[1] == "child"]
        self.assertEqual(links, [[4, "child", self.child]])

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
        agy_stats = self.cli("--transcript", path, "--stats")["stats"]
        self.assertEqual(agy_stats["main"]["cmds"], 1)
        self.assertEqual(agy_stats["main"]["fail"], 1)

    def test_batch_multi_range_read_returns_all_ranges_in_one_pass(self):
        self.write(
            self.root,
            meta(self.root),
            event("user_message", message="首段需求"),
            response("function_call", name="spawn_agent", call_id="c1"),
            response("function_call_output", call_id="c1", output=json.dumps({"agent_id": self.child})),
            event("user_message", message="中途纠正"),
            event("agent_message", message="最终确认"),
        )
        self.write(
            self.child,
            meta(self.child, self.root),
            event("agent_message", message="子代理修复完成"),
            folder="archived_sessions",
        )
        self.write(self.other, meta(self.other), event("user_message", message="private unrelated"))

        batched = self.cli(
            "--read", self.root, "1", "2",
            "--read", self.root, "5", "6",
            "--read", self.child, "1", "2",
        )
        self.assertEqual(batched["status"], "indexed")
        root_events, child_events = (s["events"] for s in batched["sessions"])
        self.assertEqual(root_events, [[2, "user", "首段需求"], [5, "user", "中途纠正"], [6, "assistant", "最终确认"]])
        self.assertEqual(child_events, [[2, "assistant", "子代理修复完成"]])

    def test_batch_reports_each_unmatched_range_without_expanding_scope(self):
        self.write(self.root, meta(self.root), event("user_message", message="纠正"), command(0))
        self.write(self.other, meta(self.other), event("user_message", message="private unrelated"))
        missing = ["--read", self.root, "3", "3", "--read", self.other, "1", "2"]
        result = self.cli("--read", self.root, "1", "2", *missing, "--read", self.root, "2", "2")
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["issues"]["no_matching_messages"], 2)
        self.assertEqual(result["unmatched_reads"], [2, 3])
        self.assertEqual([r["events"] for r in result["sessions"]], [[[2, "user", "纠正"]]])
        self.assertEqual(self.cli(*missing)["status"], "unavailable")

    def test_wall_time_excludes_idle_gaps_between_turns(self):
        self.write(self.root, meta(self.root),
                   dict(event("user_message", message="first"), timestamp="2026-12-19T10:00:00Z"),
                   dict(event("task_complete", duration_ms=10000), timestamp="2026-12-19T10:00:10Z"),
                   dict(event("user_message", message="second"), timestamp="2026-12-19T11:00:00Z"),
                   dict(event("task_complete", duration_ms=10000), timestamp="2026-12-19T11:00:10Z"))
        stats = self.cli("--stats")["stats"]
        self.assertEqual(stats["wall_sec"], 20)
        self.assertEqual(stats["agent_sum_sec"], 20)
        self.assertNotIn("cpu_sum_sec", stats)
        self.assertEqual(stats["main"]["sec"], 20)

    def test_antigravity_excludes_idle_gaps_between_requests(self):
        path = self.write(self.root,
                          {"type": "USER_INPUT", "content": "one", "timestamp": "2026-12-19T10:00:00Z"},
                          {"type": "PLANNER_RESPONSE", "content": "ok", "timestamp": "2026-12-19T10:00:10Z"},
                          {"type": "USER_INPUT", "content": "two", "timestamp": "2026-12-19T11:00:00Z"},
                          {"type": "PLANNER_RESPONSE", "content": "ok", "timestamp": "2026-12-19T11:00:10Z"})
        stats = self.cli("--transcript", path, "--stats")["stats"]
        self.assertEqual(stats["wall_sec"], 20)
        self.assertEqual(stats["agent_sum_sec"], 20)
        self.assertNotIn("cpu_sum_sec", stats)
        self.assertEqual(stats["main"]["sec"], 20)

    def test_chain_stats_separates_main_subagents_and_merges_wall_clock(self):
        child2 = str(uuid4())

        def stamped(ts, rec):
            return {"timestamp": ts, **rec}

        def usage(inp, cached, out):
            return {
                "type": "token_usage_record",
                "payload": {
                    "usage": {"input_tokens": inp},
                    "thread_token_usage": {
                        "input_tokens": inp,
                        "cached_input_tokens": cached,
                        "output_tokens": out,
                    },
                },
            }

        self.write(
            self.root,
            stamped("2026-12-19T10:00:00Z", meta(self.root)),
            stamped("2026-12-19T10:00:01Z", event("user_message", message="主任务")),
            stamped("2026-12-19T10:00:05Z", response("function_call", name="spawn_agent", call_id="a")),
            stamped("2026-12-19T10:00:05Z", response("function_call_output", call_id="a", output=json.dumps({"agent_id": self.child}))),
            stamped("2026-12-19T10:00:10Z", response("function_call", name="spawn_agent", call_id="b")),
            stamped("2026-12-19T10:00:10Z", response("function_call_output", call_id="b", output=json.dumps({"agent_id": child2}))),
            stamped("2026-12-19T10:00:20Z", usage(20000, 15000, 500)),
            stamped("2026-12-19T10:00:30Z", event("task_complete", duration_ms=30000)),
        )
        self.write(
            self.child,
            stamped("2026-12-19T10:00:05Z", meta(self.child, self.root)),
            stamped("2026-12-19T10:00:05Z", meta(self.root)),
            # Inherited parent token record must not be counted in child metrics.
            stamped("2026-12-19T10:00:05Z", usage(999999, 0, 999999)),
            stamped("2026-12-19T10:00:05Z", event("thread_settings_applied", thread_id=self.child)),
            stamped("2026-12-19T10:00:15Z", usage(8000, 4000, 300)),
            stamped("2026-12-19T10:00:25Z", event("task_complete", duration_ms=20000)),
            stamped("2026-12-19T10:00:25Z", event("agent_message", message="A完成")),
        )
        self.write(
            child2,
            stamped("2026-12-19T10:00:10Z", meta(child2, self.root)),
            stamped("2026-12-19T10:00:20Z", usage(6000, 3000, 200)),
            stamped("2026-12-19T10:00:40Z", event("task_complete", duration_ms=30000)),
            stamped("2026-12-19T10:00:40Z", event("agent_message", message="B完成")),
        )

        result = self.cli("--stats")
        self.assertEqual(result["status"], "indexed")
        chain = result["stats"]
        self.assertEqual(chain["main"]["in_k"], 20.0)
        self.assertEqual(chain["main"]["uncached_in"], 5000)
        self.assertEqual(chain["main"]["out_tok"], 500)
        self.assertEqual(len(chain["subagents"]), 2)
        self.assertEqual(chain["subagents_total"]["in_k"], 14.0)
        self.assertEqual(chain["subagents_total"]["uncached_in"], 7000)
        self.assertEqual(chain["subagents_total"]["out_tok"], 500)
        self.assertEqual(chain["subagents_total"]["sec"], 50.0)
        # Merged wall clock: 10:00:00 -> 10:00:40 = 40s, NOT 30+20+30 = 80s.
        self.assertEqual(chain["wall_sec"], 40.0)
        self.assertEqual(chain["agent_sum_sec"], 80.0)
        self.assertNotIn("cpu_sum_sec", chain)
