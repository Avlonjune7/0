import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from test_codex_worker import call, cw
from test_regressions import FakeAppServer


class WorkerReviewTests(unittest.TestCase):
    """Use real Git and the app-server event loop; replace only the model transport."""

    def setUp(self):
        self.enterContext(patch.dict(os.environ, {"GIT_CONFIG_COUNT": "0", "GIT_CONFIG_GLOBAL": os.devnull,
                                                  "GIT_CONFIG_NOSYSTEM": "1"}))
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.ws = Path(tmp.name).resolve()
        self.git("init", "-q")
        self.write("tracked.txt", "original\n")
        self.git("add", ".")
        self.git("-c", "user.name=test", "-c", "user.email=test@example.invalid",
                 "-c", "commit.gpgsign=false", "commit", "-qm", "base")
        self.events = []
        self.review_prompts = []
        self.worker_reply = "private worker recommendation"
        self.review_reply = "found a regression"
        self.review_sandbox = "read-only"
        self.worker_edit = lambda: []
        self.verify_result = ("verified", 0, "private verification output")
        server = FakeAppServer()
        original = server.request
        roles = {}

        def request(method, params, timeout=60):
            if method == "thread/resume":
                self.fail("expected fresh threads")
            res = original(method, params, timeout)
            if method == "thread/start":
                reviewing = params["sandbox"] == "read-only"
                roles[res["thread"]["id"]] = reviewing
                if reviewing:
                    res["sandbox"] = self.review_sandbox
            if method != "turn/start":
                return res
            tid, turn = params["threadId"], res["turn"]["id"]

            def item(data):
                server._dispatch_incoming(dict(method="item/completed", params=dict(threadId=tid, turnId=turn, item=data)))

            if roles[tid]:
                self.events.append("review")
                self.review_prompts.append(params["input"][0]["text"])
                reply = self.review_reply
            else:
                self.events.append("worker")
                for name in self.worker_edit():
                    item(dict(type="fileChange", status="completed", changes=[dict(path=str(self.ws / name), kind={"type": "update"})]))
                reply = self.worker_reply
            item(dict(type="agentMessage", text=reply))
            server._dispatch_incoming(dict(method="turn/completed", params=dict(threadId=tid, turn=dict(id=turn, status="completed"))))
            return res

        def verify(*args):
            self.events.append("verify")
            return self.verify_result

        for mock in (patch.object(server, "request", side_effect=request),
                     patch.object(cw, "find_codex_cli", return_value="fake"),
                     patch.object(cw, "get_app_server", return_value=server),
                     patch.object(cw, "load_agent_profile", side_effect=lambda a: {"sandbox_mode": "read-only" if a == "reviewer" else "workspace-write"}),
                     patch.object(cw, "load_settings", return_value={}),
                     patch.object(cw, "run_verify_cmd", side_effect=verify)):
            mock.start()
            self.addCleanup(mock.stop)

    def git(self, *args):
        p = subprocess.run(["git", *args], cwd=self.ws, capture_output=True)
        self.assertEqual(p.returncode, 0, p.stderr.decode(errors="replace"))

    def write(self, path, content):
        (self.ws / path).write_text(content, encoding="utf-8")
        return path

    def single(self, **kw):
        return call(cw.TOOL_SINGLE, workspace=str(self.ws), task="private implementation plan",
                    review_goal="original criterion", background=False, **kw)

    def test_single_clean_tracked_and_untracked_diff_fresh_review(self):
        self.write("unrelated.txt", "pre-existing secret")
        self.worker_edit = lambda: [self.write("tracked.txt", "modified\n"), self.write("新 file.txt", "brand-new text\n")]
        result = self.single(verify_cmd="shared")
        self.assertEqual(self.events, ["worker", "verify", "review"])
        self.assertEqual((result["implementation_status"], result["verification_status"], result["review"]),
                         ("completed", "verified", {"status": "completed", "summary": self.review_reply}))
        prompt, = self.review_prompts
        for expected in ("original criterion", "-original", "+modified", "+brand-new text"):
            self.assertIn(expected, prompt)
        for excluded in ("pre-existing secret", "unrelated.txt", "private"):
            self.assertNotIn(excluded, prompt)
        self.assertEqual(result["status"], "completed")

    def test_batch_one_shared_verify_one_review_with_background_retrieval(self):
        args = dict(workspace=str(self.ws), tasks=[dict(id=n, task=n, verify_cmd="shared") for n in ("A", "B")],
                    verify_cmd="shared", review_goal="original criterion")
        rid = call(cw.TOOL_BATCH, **args)["run_id"]
        result = call(cw.TOOL_GET_RESULT, run_id=rid, wait_seconds=10)
        self.assertEqual(self.events, ["worker", "worker", "verify", "review"])
        self.assertEqual(result["review"]["summary"], self.review_reply)
        self.assertEqual([r["implementation_status"] for r in result["results"]], ["completed"] * 2)
        self.assertNotIn("_review_paths", call(cw.TOOL_GET_RESULT, run_id=rid, task_id="A"))
        self.assertEqual(call(cw.TOOL_GET_RESULT, run_id=rid, task_id="@batch")["verify_exit_code"], 0)

    def test_mixed_dirty_and_unattributed_changes_are_excluded(self):
        self.write("tracked.txt", "staged secret\n")
        self.git("add", "tracked.txt")

        def edit():
            self.write("shell-only.txt", "unattributed secret")
            return [self.write("tracked.txt", "mixed secret"), self.write("clean.txt", "owned")]

        self.worker_edit = edit
        result = self.single()
        self.assertEqual((result["status"], result["review"]["status"]), ("failed", "partial"))
        self.assertEqual(set(result["review"]["scope_gaps"]), {"tracked.txt", "shell-only.txt"})
        self.assertIn("+owned", self.review_prompts[0])
        self.assertNotIn("secret", self.review_prompts[0])

    def test_later_writer_and_binary_do_not_pass_review(self):
        def edit():
            (self.ws / "binary").write_bytes(b"abc\0def")
            return [self.write("tracked.txt", "worker change"), "binary"]
        self.worker_edit = edit
        def verify(*args):
            self.write("tracked.txt", "someone else's change")
            return self.verify_result
        with patch.object(cw, "run_verify_cmd", side_effect=verify):
            result = self.single(verify_cmd="shared")
        self.assertEqual((result["status"], result["review"]["status"]), ("failed", "not_run"))
        self.assertEqual(set(result["review"]["scope_gaps"]), {"tracked.txt", "binary"})
        self.assertFalse(self.review_prompts)

    def test_failures_distinguish_each_stage(self):
        self.worker_reply = "[BLOCKED] cannot implement"
        result = self.single(verify_cmd="shared")
        self.assertEqual((result["implementation_status"], result["verification_status"], result["review"]["status"]),
                         ("blocked", "not_run", "not_run"))
        self.worker_reply = "done"
        self.verify_result = ("verify_failed", 7, "failed verification")
        result = self.single(verify_cmd="shared")
        self.assertEqual((result["implementation_status"], result["verification_status"], result["review"]["status"]),
                         ("completed", "verify_failed", "not_run"))
        self.review_reply = "[BLOCKED] missing evidence"
        result = self.single()
        self.assertEqual((result["status"], result["verification_status"], result["review"]["status"]),
                         ("failed", "not_requested", "blocked"))
        self.review_sandbox = "workspace-write"
        result = self.single()
        self.assertEqual(result["review"]["status"], "failed")
        self.assertEqual(len(self.review_prompts), 1)

    def test_evidence_limits_keep_implementation_and_verification_results(self):
        self.worker_edit = lambda: [self.write("large.txt", "x" * 70000)]
        result = self.single(verify_cmd="shared")
        self.assertEqual((result["status"], result["implementation_status"], result["verification_status"],
                          result["review"]["status"]), ("failed", "completed", "verified", "not_run"))
        self.assertIn("大小限制", result["review"]["error"])
        (self.ws / "nested").mkdir()
        result = call(cw.TOOL_SINGLE, workspace=str(self.ws / "nested"), task="work", review_goal="goal", background=False)
        self.assertEqual(result["implementation_status"], "not_run")
        self.assertEqual(self.events, ["worker", "verify"])

    def test_failed_shared_verification_blocks_batch_review(self):
        self.verify_result = ("verify_failed", 5, "shared failure")
        result = call(cw.TOOL_BATCH, workspace=str(self.ws), tasks=[{"task": "first"}, {"task": "second"}],
                      verify_cmd="shared", review_goal="goal", background=False)
        self.assertEqual((result["status"], result["implementation_status"], result["verification_status"],
                          result["verify_output"], result["review"]["status"]),
                         ("failed", "completed", "verify_failed", "shared failure", "not_run"))
        self.assertEqual(self.events, ["worker", "worker", "verify"])

    def test_default_and_invalid_requests_never_collect_review_evidence(self):
        with patch.object(cw, "review_snapshot", side_effect=AssertionError("unexpected scan")):
            for tool, args in [(cw.TOOL_SINGLE, {"task": "ordinary"}), (cw.TOOL_BATCH, {"tasks": [{"task": "ordinary"}]})]:
                result = call(tool, workspace=str(self.ws), background=False, **args)
                self.assertNotIn("review", result)
                self.assertNotIn("implementation_status", result)
                for goal in (" ", None, 1, "x" * 12001):
                    with self.assertRaises(ValueError):
                        call(tool, workspace=str(self.ws), review_goal=goal, **args)
        self.assertEqual(self.events, ["worker", "worker"])
