import sys
from unittest.mock import patch
import stat
import tempfile
import unittest
from pathlib import Path
import zipfile

with patch.object(sys, "path", [str(Path(__file__).resolve().parents[1] / "skills/me-tools/scripts"), *sys.path]):
    from delivery.checks import check


class DeliveryChecksTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return name

    def test_links(self):
        docs = [self.write("doc.md", "[test](guide.md#ok)"), self.write("guide.md", "# OK")]
        self.assertEqual(check(self.root, docs, {"me-docs"}, []), ([], []))
        self.write("guide.md", "# Changed")
        for skill in ("me-docs", "0-optimize"):
            errors, _ = check(self.root, docs, {skill}, [])
            self.assertIn("doc.md:1", errors[0])
        self.write("doc.md", "[test](../outside.md)")
        errors, review = check(self.root, docs, {"me-docs"}, [])
        self.assertFalse(errors)
        self.assertTrue(review)
        self.assertTrue(check(self.root, [], {"me-docs"}, [])[1])
        self.assertEqual(check(self.root, [], {"0-optimize"}, []), ([], []))

    def test_controls(self):
        primitive = self.write("src/components/ui/select.tsx", "const Select = () => <select />")
        page = self.write("src/pages/账户 设置.tsx", "const page = <Select />")
        files = [primitive, page]
        self.assertEqual(check(self.root, files, {"me-ui"}, []), ([], []))
        self.write(page, "const page = <select />")
        errors, review = check(self.root, files, {"me-ui"}, [])
        self.assertIn(page + ":1", errors[0])
        self.assertFalse(review)
        self.assertTrue(check(self.root, [page], {"me-ui"}, [])[1])
        self.assertTrue(check(self.root, [primitive], {"me-ui"}, [])[1])
        self.assertTrue(check(self.root, [], {"me-ui"}, [])[1])
        self.assertTrue(check(self.root, ["src/pages/missing.tsx"], {"me-ui"}, [])[0])

    def test_package(self):
        path = self.root / "build.zip"

        def inspect():
            return check(self.root, [], {"me-tools"}, [Path(path.name)])

        self.assertTrue(inspect()[0])
        link = zipfile.ZipInfo("app/link")
        link.external_attr = stat.S_IFLNK << 16
        for extra in ("../file", "/bin", "c:/bin", "app//bin", "app/./bin",
                      "app/SSH.md", "PRIVATE.md", "app/.env", "app/.git/config", "APP/BIN", link):
            with self.subTest(name=extra):
                with zipfile.ZipFile(path, "w") as package:
                    package.writestr("app/bin", b"data")
                    package.writestr(extra, b"file")
                self.assertTrue(inspect()[0])
        with zipfile.ZipFile(path, "w") as package:
            package.writestr("app/bin", b"data")
        self.assertEqual(inspect(), ([], []))
        original = path.read_bytes()
        for unsafe in (original.replace(b"app/bin", b"app\\bin"), original.replace(b"data", b"oops")):
            path.write_bytes(unsafe)
            self.assertTrue(inspect()[0])
