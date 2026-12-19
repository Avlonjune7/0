"""Exercise the installed skill's Git check, including the order query regression."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

CHECK = Path(__file__).resolve().parents[1] / "skills/me-docs/scripts/check_sync.py"


class DocsSyncTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.git("init", "-q")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True)

    def write(self, path, text):
        file = self.root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")

    def run_check(self, *args, ok=False):
        result = subprocess.run([sys.executable, "-B", str(CHECK), *args], cwd=self.root,
                                capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0 if ok else 1, result.stderr)
        return result.stderr

    def test_orders_omissions_and_stale_content(self):
        facts = {"README.md": "limit=10", "orders/README.md": "未传时取 50",
                 "docs/API.md": "|limit|50|", "docs/operations.md": "默认只给五十条",
                 "examples/query.sh": "?limit=25"}
        args = ["--forbid", "examples/query.sh", "pageSize"]
        for path, value in facts.items():
            self.write(path, "pageSize=20")
            args.extend(["--expect", path, value])
        self.write("api.py", "DEFAULT = 20")
        self.git("add", "--", "api.py", *facts)
        self.git("-c", "user.name=Fixture", "-c", "user.email=test@example.invalid", "commit", "-qm", "v1")

        self.write("api.py", "DEFAULT = 50")
        self.assertIn("documentation update", self.run_check())
        self.assertEqual(self.run_check(*args).count("missing or unchanged"), 5)
        for path in list(facts)[:3]:
            self.write(path, facts[path])
        errors = self.run_check(*args)
        self.assertIn("docs/operations.md", errors)
        self.assertIn("examples/query.sh", errors)
        self.write("docs/operations.md", "默认只给二十条")
        self.write("examples/query.sh", "?limit=25&pageSize=20")
        errors = self.run_check(*args)
        self.assertIn("missing expected text", errors)
        self.assertIn("obsolete text", errors)
        for path in list(facts)[3:]:
            self.write(path, facts[path])
        self.run_check(*args, ok=True)
        self.git("add", "--", "api.py")
        self.assertIn("documentation update", self.run_check("--staged"))
        self.git("add", "--", *facts)
        self.write("docs/operations.md", "工作区另有改动")
        self.run_check("--staged", *args, ok=True)
        self.assertIn("docs/operations.md", self.run_check(*args))

    def test_new_source_requires_nonempty_public_documentation(self):
        self.run_check(ok=True)
        self.write("app.py", "x = 1")
        self.write("PRIVATE.md", "local")
        self.write("README.md", "  \n")
        self.assertIn("documentation update", self.run_check())
        self.write("README.md", "启动方式")
        self.run_check("--expect", "README.md", "启动方式", ok=True)

    def test_contract_and_config_changes_require_documentation(self):
        self.write("package-lock.json", '{"lockfileVersion": 3}')
        self.run_check(ok=True)
        for name, content in (
            ("openapi.yaml", "openapi: 3.1.0\n"),
            ("schema.json", '{"type": "object"}'),
            ("Dockerfile", "FROM python:3.12-slim\n"),
        ):
            with self.subTest(file=name):
                self.write(name, content)
                self.assertIn("documentation update", self.run_check())
                (self.root / name).unlink()
        self.write("openapi.yaml", "openapi: 3.1.0\n")
        self.write("docs/API.md", "OpenAPI 3.1")
        self.run_check("--expect", "docs/API.md", "OpenAPI 3.1", ok=True)
