from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

with patch.object(sys, "path", [str(Path(__file__).resolve().parents[1] / "skills/me-tools/scripts"), *sys.path]):
    from delivery import optimize


class StrictTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.files = {"app.py": "def f(): return 1", "test_app.py": "assert f() == 1"}

    def scan(self, strict=True):
        for name, content in self.files.items():
            (self.root / name).write_text(content, encoding="utf-8")
        return optimize.scan(self.root, list(self.files), strict=strict)

    def test_unreachable_new_moved_and_conditional(self):
        before = self.scan()
        self.files["app.py"] = "def f(x):\n if x: return 1\n return 2"
        self.assertEqual(optimize.compare(before, self.scan(), strict=True), ([], []))
        self.files["app.py"] += "\n log(x)"
        after = self.scan()
        self.assertIn("不可达语句", str(optimize.compare(before, after, strict=True)[0]))
        self.files["app.py"] = "\n" + self.files["app.py"]
        errors, review = optimize.compare(after, self.scan(), strict=True)
        self.assertFalse(errors)
        self.assertIn("原有", str(review))

    def test_test_regressions_and_ambiguous_skip(self):
        before = self.scan()
        for change in ("assert True", "def broken(", "assert value\npytest.skip()"):
            with self.subTest(change=change):
                self.files["test_app.py"] = change
                self.assertTrue(optimize.compare(before, self.scan(), strict=True)[0])
        self.files["test_app.py"] = "assert value\ncursor.skip()"
        errors, review = optimize.compare(before, self.scan(), strict=True)
        self.assertFalse(errors)
        self.assertTrue(review)
        del self.files["test_app.py"]
        self.assertTrue(optimize.compare(before, self.scan(), strict=True)[0])

    def test_partial_reduction_migration_and_regex_are_review_only(self):
        self.files["test_app.py"] += "\nassert f()"
        self.files["app_test.go"] = "assert.Equal(t, got, want)"
        before = self.scan()
        self.files["test_app.py"] = "assert f()"
        self.files["app_test.go"] = "return"
        errors, review = optimize.compare(before, self.scan(), strict=True)
        self.assertFalse(errors)
        self.assertEqual(len(review), 2)
        self.files["test_other.py"] = self.files.pop("test_app.py")
        errors, review = optimize.compare(before, self.scan(), strict=True)
        self.assertFalse(errors)
        self.assertIn("test_app.py", str(review))

    def test_skip_decorator_and_source_loss(self):
        before = self.scan()
        self.files["test_app.py"] = "@pytest.mark.skip\ndef test_f(): assert f()"
        self.files["app.py"] = ""
        errors, _ = optimize.compare(before, self.scan(), strict=True)
        self.assertIn("测试跳过", str(errors))
        self.assertIn("源码内容全部消失", errors)

    def test_strict_report_required_and_duplicates_need_review(self):
        before = self.scan()
        self.assertTrue(optimize.compare(self.scan(False), before, strict=True)[0])
        self.files["a.md"] = self.files["b.md"] = "请先核实安装包的版本，然后备份已有的数据文件。"
        after = self.scan()
        for base in (before, after):
            errors, review = optimize.compare(base, after, strict=True)
            self.assertFalse(errors)
            self.assertIn("文档疑似重复", str(review))
