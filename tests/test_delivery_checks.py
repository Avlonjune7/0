import sys
from unittest.mock import patch
import stat
import tempfile
import unittest
from pathlib import Path
import zipfile

with patch.object(sys, "path", [str(Path(__file__).resolve().parents[1] / "skills/me-tools/scripts"), *sys.path]):
    from delivery.checks import check
    from delivery.privacy import private_path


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

    def test_scoped_links_never_open_unlisted_markdown(self):
        self.write("README.md", "[Guide](draft.md#ok)\n[File](draft.md)")
        self.write("draft.md", "# OK")
        original = Path.open

        def guard(path, *args, **kwargs):
            self.assertNotEqual(path.name, "draft.md")
            return original(path, *args, **kwargs)

        with patch.object(Path, "open", guard):
            for skill in ("me-docs", "0-optimize"):
                errors, review = check(self.root, ["README.md"], {skill}, [])
                self.assertEqual(errors, [])
                self.assertEqual(len(review), 1)
                self.assertIn("outside the scanned Markdown inputs", review[0])

    def test_private_editor_copies_and_public_examples(self):
        for name in ("nested/SSH.md.BAK", "PRIVATE.md~", "#private.md#", "client.pem.old", "key.p12.orig",
                     ".ssh.md.swp", ".npmrc.~3~", "keys/service.jks", "auth.json.save", "app/.netrc",
                     ".git-credentials", "app/.docker/config.json", r"app\.DOCKER\config.json.backup-123"):
            self.assertTrue(private_path(name), name)
        for name in (".env.example", ".env.sample", ".env.template", "config.json.old", "app/.docker/README.md",
                     "app/.docker/config.example.json", "auth.example.json", "server.key.example", "docs/ssh.md.txt",
                     "app/.readme.md.swp", "app/token.json.example", "app/config.json"):
            self.assertFalse(private_path(name), name)

    def test_scoped_links_do_not_follow_aliases_even_to_another_listed_document(self):
        self.write("docs/guide.md", "[ok](../index.md#ok)\n[alias](../link.md#ok)")
        self.write("index.md", "# OK")
        try:
            (self.root / "link.md").symlink_to(self.root / "index.md")
        except OSError:
            self.skipTest("requires symlinks")
        errors, review = check(self.root, ["docs/guide.md", "index.md"], {"me-docs"}, [])
        self.assertEqual(errors, [])
        self.assertEqual(len(review), 1)
        self.assertIn("docs/guide.md:2", review[0])

    def test_package(self):
        path = self.root / "build.zip"

        def inspect():
            return check(self.root, [], {"me-tools"}, [Path(path.name)])

        self.assertTrue(inspect()[0])
        link = zipfile.ZipInfo("app/link")
        link.external_attr = stat.S_IFLNK << 16
        for extra in ("../file", "/bin", "c:/bin", "app//bin", "app/./bin",
                      "app/SSH.md", "PRIVATE.md", "app/.env", "app/.git/config", "APP/BIN", link,
                      "app/.docker/config.json.old", "app/.ssh.md.swp", "app/tls.key.bak", "PRIVATE.md~"):
            with self.subTest(name=extra):
                with zipfile.ZipFile(path, "w") as package:
                    package.writestr("app/bin", b"data")
                    package.writestr(extra, b"file")
                self.assertTrue(inspect()[0])
        with zipfile.ZipFile(path, "w") as package:
            package.writestr("app/bin", b"data")
            package.writestr("app/.env.example", b"example")
            package.writestr("app/config.json.old", b"example")
        self.assertEqual(inspect(), ([], []))
        original = path.read_bytes()
        for unsafe in (original.replace(b"app/bin", b"app\\bin"), original.replace(b"data", b"oops")):
            path.write_bytes(unsafe)
            self.assertTrue(inspect()[0])
