"""Offline behavior comparisons never start a client."""
import io
import json
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

from evals import compare, evidence


class CompareTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.base = self.record("base", {})
        self.new = self.record("new", {})

    def record(self, name, *data):
        rows = []
        for changes in data:
            row = {"case": "T-04", "model": None, "client": "codex 1", "effort": "low", "suite": "x",
                       "batch_id": name, "plan_count": len(data), "jobs": 1, "seconds": 2, "batch_seconds": 5,
                       "status": "PASS", "input_tokens": 30, "cached_input_tokens": 20, "output_tokens": 10}
            row.update(changes)
            rows.append(json.dumps(row))
        path = self.root / name
        path.write_text("\n".join(rows), encoding="utf-8")
        return str(path)

    def check_result(self, code, *args):
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(out):
            self.assertEqual(compare.main([self.base, self.new, *args]), code, out.getvalue())
        return out.getvalue()

    def test_real_cli_quiet_and_failure(self):
        command = [sys.executable, "-B", compare.__file__, self.base, self.new, "--quiet"]
        ok = subprocess.run(command, capture_output=True, check=False)
        self.assertEqual((ok.returncode, ok.stdout, ok.stderr), (0, b"", b""))
        error = subprocess.run(command + ["--max-tokens", "39"], capture_output=True, check=False)
        self.assertEqual(error.returncode, 1)
        self.assertTrue(error.stdout)

    def test_parallel_time_and_inclusive_cache(self):
        self.record("base", {}, {})
        self.record("new", {"jobs": 2, "batch_seconds": 4}, {"jobs": 2, "batch_seconds": 4})
        report = self.check_result(0, "--max-tokens", "80", "--max-seconds", "4")
        for expected in ("整批秒 5 → 4 (-20.0%)", "总 Token 80", "未缓存输入 20", "jobs 1 → 2"):
            self.assertIn(expected, report)

    def test_regression_limits_and_missing_values(self):
        self.record("new", {"batch_seconds": 6, "input_tokens": 34})
        self.check_result(0, "--max-slowdown-pct", "20", "--max-token-growth-pct", "10")
        self.check_result(1, "--max-slowdown-pct", "19")
        self.check_result(1, "--max-token-growth-pct", "9")
        self.record("new", {"input_tokens": None})
        self.assertIn("缺失", self.check_result(0))
        self.check_result(1, "--max-tokens", "100")
        self.check_result(2, "--max-seconds", "nan")

    def test_separate_result_evidence_boundaries_and_batch_conditions(self):
        meta = {"discovery": "local", "omit_skill_descriptions": False, "global_sha256": "a" * 64}
        self.record("base", {}, {}, {})
        self.record("new", {**meta, "status": "FAIL", "outcome": "PASS", "failed": ["project"],
                            "evidence": {"project": "failed_read"}},
                    {**meta, "status": "FAIL", "outcome": "UNKNOWN", "failed": ["workspace", "answer_format"],
                     "boundary": ["workspace"]}, {**meta, "status": "ERROR"})
        report = self.check_result(1)
        for part in ("结果正确 1", "不明 1", "边界异常 1", "证据不符 1", "读取失败 1", "执行异常 1", "local"):
            self.assertIn(part, report)
        for bad in ({"outcome": "FAIL"}, {"boundary": ["unexpected"]}, {"evidence": ["read"]},
                    {"global_sha256": "raw text"}, {"discovery": "all"}, {"omit_skill_descriptions": 0}):
            self.record("new", bad)
            self.check_result(2)
        self.record("new", meta, {**meta, "global_sha256": "b" * 64})
        self.check_result(2)

    def test_completion_without_role_or_history_cannot_certify_independence(self):
        for case in evidence.INDEPENDENT:
            proof = {"reviewer_role": "confirmed", "fork_none": "confirmed", "linked_completion": "confirmed",
                         "read_only": "confirmed"}
            row = {"case": case, "evidence": proof, "spawned": 1, "completed": 1}
            if case in ("T-10-skill", "T-10-named"):
                self.record("base", row)
                self.record("new", {**row, "evidence": {**proof, "review_skill": "missing"}})
                report = self.check_result(1)
                self.assertEqual(report.count("技能触发或独立性证据不完整"), 2)
                self.assertNotIn("整批秒", report)
                proof["review_skill"] = "expanded"
            self.record("base", row)
            self.record("new", row)
            self.check_result(0, "--quiet")
            for key in proof:
                self.record("new", {**row, "evidence": {**proof, key: "unknown"}})
                self.assertIn("独立性证据不完整", self.check_result(1, "--quiet"))
            self.record("new", {**row, "completed": 0})
            self.assertNotIn("整批秒", self.check_result(1))

    def test_subagent_totals_count_cached_input_once_and_do_not_estimate_missing_usage(self):
        extra = {"spawned": 2, "child_input_tokens": 100, "child_cached_input_tokens": 80, "child_output_tokens": 5}
        self.record("base", extra, {})
        self.record("new", extra, {})
        report = self.check_result(0, "--max-tokens", "185")
        for part in ("子代理输入 100", "子代理缓存命中 80", "子代理输出 5", "总 Token 185"):
            self.assertIn(part, report)
        self.check_result(1, "--max-tokens", "184")
        self.record("new", {"spawned": 2}, {})
        self.assertIn("总 Token 185 → 缺失", self.check_result(1, "--max-tokens", "999"))
        for bad in ({"child_cached_input_tokens": 101}, {"child_output_tokens": -1}, {"spawned": 0}):
            self.record("new", {**extra, **bad}, {})
            self.check_result(2)

    def test_retries_cannot_hide_a_failure(self):
        bad = {"status": "FAIL", "failed": ["workspace"]}
        self.record("base", {}, bad)
        self.record("new", bad, {})
        report = self.check_result(1, "--quiet")
        for part in ("首次 0/1", "通过 1/2", "波动 T-04", "workspace"):
            self.assertIn(part, report)
        self.record("new", {}, {})
        self.check_result(0)

    def test_incomparable_and_invalid(self):
        for changes in (({"case": "T-07"},), ({"status": "ERROR"},), ({"suite": "y"},),
                        ({"batch_id": "base"},), ({}, {})):
            self.record("new", *changes)
            self.assertNotIn("整批秒", self.check_result(1))
        for changes in ((), ({"batch_id": "a"}, {}), ({"plan_count": 2},),
                        ({"cached_input_tokens": 31},), ({"seconds": False},),
                        ({"output_tokens": -1},), ({"failed": ["workspace"]},)):
            self.record("new", *changes)
            self.check_result(2)
        Path(self.new).write_text("raw-secret", encoding="utf-8")
        self.assertNotIn("raw-secret", self.check_result(2))

    def test_native_cache_is_separate_and_clients_are_not_interchangeable(self):
        agy = {"client": "agy 1", "cache_read_tokens": 105, "cached_input_tokens": None}
        self.record("new", agy)
        self.assertIn("仅列质量", self.check_result(1))
        self.record("base", agy)
        summary = self.check_result(0)
        self.assertIn("原生缓存读取 105", summary)
        self.assertNotIn("未缓存输入", summary)
        self.record("new", {"seconds": 8, "batch_seconds": 7})
        self.check_result(2)
