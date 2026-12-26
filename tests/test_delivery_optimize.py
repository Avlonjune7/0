import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


with patch.object(sys, "path", [str(Path(__file__).resolve().parents[1] / "skills/me-tools/scripts"), *sys.path]):
    from delivery.optimize import scan, compare


class OptimizationJudgeTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def snapshot(self, files):
        for name, content in files.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        return json.loads(json.dumps(scan(self.root, list(files))))

    def test_faster_path_does_not_clear_unrelated_duplicates(self):
        paragraph = "请先核实安装包的版本，然后备份已有的数据文件。"
        logic = "total = sum(item.price for item in items)\nfee = total * rate\nreturn total + fee"
        files = {"fast.py": "return sorted(values)[0]", "checkout/a.py": logic,
                 "billing/b.py": logic, "README.md": paragraph, "docs/deploy.md": "# 更新\n" + paragraph}
        before = self.snapshot(files)
        files["fast.py"] = "return min(values)"
        after = self.snapshot(files)
        self.assertNotIn(paragraph, json.dumps(after, ensure_ascii=False))
        self.assertEqual(after["duplicates"]["doc"], [["README.md:1", "docs/deploy.md:2"]])
        failures, review = compare(before, after)
        self.assertFalse(failures)
        self.assertTrue(any("源码" in reason for reason in review))
        self.assertTrue(any("文档" in reason for reason in review))
        files["billing/b.py"] = "return shared.total(items)"
        files["docs/deploy.md"] = "参见 README"
        self.assertEqual(compare(before, self.snapshot(files)), ([], []))

    def test_review_signals_do_not_impose_line_budget(self):
        base = self.snapshot({"main.go": "package main", "unit_test.go": "assert.Equal(t, got, want)"})
        for content in ("Skip()", "return"):
            changed = self.snapshot({"main.go": "package main", "unit_test.go": content})
            self.assertTrue(compare(base, changed)[1])
        for count in (2, 10):
            result = self.snapshot({"main.go": "\n".join(f"if code == {n}" for n in range(count)),
                                    "unit_test.go": "assert.Equal(t, got, want)"})
            self.assertEqual(bool(compare(base, result)[1]), count == 10)

    def test_missing_unreadable_and_empty_scans_fail_closed(self):
        good = self.snapshot({"main.py": "pass"})
        (self.root / "bad.md").write_bytes(b"\xff")
        for invalid in ({}, scan(self.root, []), scan(self.root, ["missing", "main.py"]),
                        scan(self.root, ["main.py", "bad.md"]), scan(self.root, ["../other"])):
            self.assertTrue(compare(invalid, good)[0])
            self.assertTrue(compare(good, invalid)[0])

    def test_more_assertions_elsewhere_do_not_mask_weaker_inline_tests(self):
        base = self.snapshot({"src/lib.rs": "#[test]\nfn test() { assert_eq!(n, 1); }"})
        changed = self.snapshot({"src/lib.rs": "#[test]\nfn test() {}",
                                 "tests/other.rs": "assert_eq!(n, 1); assert!(ok);"})
        self.assertTrue(any("src/lib.rs" in reason for reason in compare(base, changed)[1]))

    def test_parent_links_not_followed(self):
        self.snapshot({"dir/main.rs": "fn main() {}"})
        with patch.object(Path, "is_symlink", autospec=True, side_effect=lambda p: p.name == "dir"), \
                patch.object(Path, "read_bytes", side_effect=AssertionError):
            self.assertEqual(scan(self.root, ["dir/main.rs"])["unreadable"], ["dir/main.rs"])

    def test_new_and_existing_document_pairs_are_not_confused_by_line_moves(self):
        text = "请先核实安装包的版本，然后备份已有的数据文件。"
        before = self.snapshot({"a.md": text, "b.md": text, "c.md": "only"})
        after = self.snapshot({"a.md": "# title\n" + text, "b.md": text, "c.md": ""})
        findings = compare(before, after)[1]
        self.assertIn("原有文档疑似重复 a.md:2 ↔ b.md:1", findings)
        self.assertTrue(any("c.md" in message for message in findings))
        new = text.replace("安装包", "客户端")
        findings = compare(before, self.snapshot({"a.md": new, "b.md": new}))[1]
        self.assertIn("新增文档疑似重复 a.md:1 ↔ b.md:1", findings)

    def test_semantic_risk_and_fake_assertions(self):
        before = self.snapshot({"main.py": "def cost(xs, ys): return [sum(xs)*y for y in ys]",
                                "test_cost.py": "assert cost([1],[2]) == [2]"})
        after = self.snapshot({"main.py": "def cost(xs, ys):\n s = sum(xs)\n return [s*y for y in ys]",
                               "test_cost.py": "# assert cost()\nassert True"})
        errors, review = compare(before, after)
        self.assertFalse(errors)
        self.assertTrue(any("迭代器" in msg for msg in review))
        self.assertTrue(any("断言减少" in msg for msg in review))
