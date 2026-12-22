"""Check the real-client case matrix, without a proxy model or API requests."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class TriggerEvalTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rows = (ROOT / "evals/triggers.md").read_text(encoding="utf-8").splitlines()
        cls.cases = {}
        cls.notes = {}
        for line in rows:
            if not line.startswith("| T-"):
                continue
            key, prompt, outcome, note = (s.strip() for s in line.strip("|").split("|"))
            invocation, target = outcome.split(" ")
            if key in cls.cases or not re.fullmatch(r"T-\d+", key) or not prompt or not note:
                raise ValueError(line)
            if invocation not in {"触发", "不触发", "显式触发", "不自动触发"}:
                raise ValueError(outcome)
            name = target.strip("`")
            if not (ROOT / "skills" / name / "SKILL.md").is_file():
                raise ValueError(target)
            cls.cases[key] = (invocation, name)
            cls.notes[key] = note

    def test_manual_invocations(self):
        self.assertEqual(self.cases["T-10"], ("不自动触发", "0-review"))
        self.assertEqual(self.cases["T-34"], ("显式触发", "0-review"))
        self.assertEqual(self.cases["T-36"], ("不自动触发", "0-review"))
        self.assertEqual(self.cases["T-58"], ("显式触发", "0-build"))
        for case in ("T-59", "T-60"):
            self.assertEqual(self.cases[case], ("显式触发", "0-optimize"))
        self.assertEqual(self.cases["T-61"], ("不自动触发", "0-build"))
        self.assertEqual(self.cases["T-62"], ("不自动触发", "0-optimize"))

    def test_sdd_routing(self):
        self.assertEqual(self.cases["T-54"], ("显式触发", "0-plan"))
        self.assertEqual(self.cases["T-55"], ("不自动触发", "0-review"))
        self.assertEqual(self.cases["T-56"], ("不自动触发", "0-plan"))
        self.assertEqual(self.cases["T-57"], ("不自动触发", "0-plan"))

    def test_docs_routing(self):
        desc = (ROOT / "skills/me-docs/SKILL.md").read_text(encoding="utf-8").split("\n---", 1)[0]
        self.assertIn("接口", desc)
        self.assertNotIn("源码改动必用", desc)
        for case in ("T-22", "T-30"):
            self.assertEqual(self.cases[case], ("触发", "me-tools"))
        for case in ("T-20", "T-21", "T-26", "T-28", "T-29", "T-33", "T-39", "T-41", "T-46", "T-47", "T-48"):
            self.assertEqual(self.cases[case], ("触发", "me-docs"))
        for case in ("T-27", "T-40", "T-42", "T-49"):
            self.assertEqual(self.cases[case], ("不触发", "me-docs"))

    def test_new_component_and_reuse_routing(self):
        for case in ("T-19", "T-43", "T-50", "T-52", "T-53"):
            self.assertEqual(self.cases[case], ("触发", "me-ui"))
        for case in ("T-08", "T-16", "T-44", "T-45"):
            self.assertEqual(self.cases[case], ("不触发", "me-docs"))
            self.assertIn("不触发 `me-ui`", self.notes[case])
