import io
import json
import unittest
from unittest.mock import patch

from evals import run_trigger_eval as router


class TriggerEvalTest(unittest.TestCase):
    def test_docs_routing(self):
        descs = router.load_skill_descriptions(router.ROOT / "skills")
        self.assertEqual(set(descs), {"me-docs", "me-ui", "me-tools"})
        prompt = router.build_router_prompt(descs, "整理整个项目的文档")
        self.assertIn("me-docs", prompt.splitlines()[-1])
        cases = {c["id"]: c["expected"] for c in router.load_cases(router.TRIGGERS_MD)}
        for case in ("T-20", "T-26", "T-33"):
            self.assertEqual(cases[case], "me-docs")
        for case in ("T-21", "T-27", "T-28", "T-29"):
            self.assertEqual(cases[case], "none")

    def test_grades_only_complete_labels_and_continues_after_invalid_responses(self):
        replies = [" ME-TOOLS\n", "me-ui", " NONE ", "not me-tools", "me-ui or me-tools", "", None, [], {}, "me-ui"]
        expected = ["me-tools", "me-ui", "none", "me-tools", "me-tools", "none", "none", "none", "none", "me-ui"]
        cases = [dict(id=str(i), prompt="test", expected=e) for i, e in enumerate(expected)]
        responses = [io.BytesIO(json.dumps({"choices": [{"message": {"content": r}}]}).encode()) for r in replies]
        with patch.object(router, "load_cases", return_value=cases), \
             patch.dict(router.os.environ, {"OPENAI_API_KEY": "fixture"}), \
             patch.object(router.urllib.request, "urlopen", side_effect=responses), \
             patch("sys.stdout", new_callable=io.StringIO) as output:
            self.assertEqual(router.main([]), 1)
        statuses = [line.split(" ", 1)[0] for line in output.getvalue().splitlines() if line.startswith(("PASS ", "FAIL "))]
        self.assertEqual(statuses, ["PASS"] * 3 + ["FAIL"] * 6 + ["PASS"])
