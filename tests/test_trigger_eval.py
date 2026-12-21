import io
import json
import threading
import unittest
from unittest.mock import patch

from evals import run_trigger_eval as router


class TriggerEvalTest(unittest.TestCase):
    def test_parallel_requests_keep_order_and_bound_failures(self):
        cases = [dict(id=str(i), prompt=str(i), expected="none") for i in range(6)]
        rendezvous = threading.Barrier(3, timeout=5)

        def reply(*args):
            rendezvous.wait()
            return "none"

        with patch.object(router, "call_llm", side_effect=reply) as call, \
             patch("sys.stdout", new_callable=io.StringIO) as output:
            self.assertEqual(router.evaluate(cases, {}, "", "", "mock", 3), 0)
            self.assertEqual(call.call_count, 6)
            self.assertEqual([s.split(":")[0] for s in output.getvalue().splitlines()[:-1]],
                             [f"PASS {i}" for i in range(6)])
        with patch.object(router, "call_llm", side_effect=OSError("offline")) as call, \
             patch("sys.stderr", new_callable=io.StringIO) as errors:
            self.assertEqual(router.evaluate(cases, {}, "", "", "mock", 2), 1)
            self.assertEqual(call.call_count, 2)
            self.assertIn("FAIL 0", errors.getvalue())

    def test_concurrent_dry_run_never_calls_model(self):
        with patch.object(router, "call_llm") as call, patch("sys.stdout"), patch("sys.stderr"):
            self.assertEqual(router.main(["--jobs", "8", "--dry-run"]), 0)
            for n in ("0", "17"):
                with self.assertRaises(SystemExit):
                    router.main(["--jobs", n])
            call.assert_not_called()

    def test_docs_routing(self):
        descs = router.load_skill_descriptions(router.ROOT / "skills")
        self.assertEqual(set(descs), {"me-docs", "me-ui", "me-tools"})
        prompt = router.build_router_prompt(descs, "整理整个项目的文档")
        self.assertIn("me-docs", prompt.splitlines()[-1])
        cases = {c["id"]: c["expected"] for c in router.load_cases(router.TRIGGERS_MD)}
        self.assertIn("接口", descs["me-docs"])
        self.assertNotIn("源码改动必用", descs["me-docs"])
        for case in ("T-22", "T-30"):
            self.assertEqual(cases[case], "me-tools")
        for case in ("T-20", "T-21", "T-26", "T-28", "T-29", "T-33", "T-39", "T-41", "T-46", "T-47", "T-48"):
            self.assertEqual(cases[case], "me-docs")
        for case in ("T-27", "T-40", "T-42", "T-49"):
            self.assertEqual(cases[case], "none")

    def test_new_component_and_reuse_routing(self):
        cases = {c["id"]: c["expected"] for c in router.load_cases(router.TRIGGERS_MD)}
        for case in ("T-19", "T-43"):
            self.assertEqual(cases[case], "me-ui")
        for case in ("T-08", "T-16", "T-44", "T-45"):
            self.assertEqual(cases[case], "none")

    def test_grades_only_complete_labels_and_continues_after_invalid_responses(self):
        replies = [" ME-TOOLS\n", "me-ui", " NONE ", "not me-tools", "me-ui or me-tools", "", None, [], {}, "me-ui"]
        expected = ["me-tools", "me-ui", "none", "me-tools", "me-tools", "none", "none", "none", "none", "me-ui"]
        cases = [dict(id=str(i), prompt="test", expected=e) for i, e in enumerate(expected)]
        responses = [io.BytesIO(json.dumps({"choices": [{"message": {"content": r}}]}).encode()) for r in replies]
        with patch.object(router, "load_cases", return_value=cases), \
             patch.dict(router.os.environ, {"OPENAI_API_KEY": "fixture", "EVAL_MODEL": "fixture-model"}), \
             patch.object(router.urllib.request, "urlopen", side_effect=responses), \
             patch("sys.stdout", new_callable=io.StringIO) as output:
            self.assertEqual(router.main([]), 1)
        statuses = [line.split(" ", 1)[0] for line in output.getvalue().splitlines() if line.startswith(("PASS ", "FAIL "))]
        self.assertEqual(statuses, ["PASS"] * 3 + ["FAIL"] * 6 + ["PASS"])

    def test_requires_explicit_eval_model(self):
        with patch.dict(router.os.environ, {"OPENAI_API_KEY": "fixture"}, clear=True), \
             patch.object(router, "call_llm") as call, \
             patch("sys.stderr", new_callable=io.StringIO) as errors:
            self.assertEqual(router.main([]), 2)
            self.assertIn("EVAL_MODEL", errors.getvalue())
            call.assert_not_called()
