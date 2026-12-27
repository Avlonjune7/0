"""Discovery reads only tracked inputs and never starts project commands."""
from hashlib import sha256
import json
import os
from pathlib import Path
import runpy
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


mod = runpy.run_path(Path(__file__).resolve().parents[1] / "skills/me-tools/scripts/delivery/discovery.py")
infer, resolve_tool = mod["infer"], mod["resolve_tool"]


class DiscoveryTest(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.root = self.home / "work"
        self.root.mkdir()

    def baseline(self, files):
        hashes = {}
        for name, text in files.items():
            path = self.root / name
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(text.encode())
            hashes[name] = sha256(text.encode()).hexdigest()
        return hashes

    def discover(self, files):
        return infer(self.root, self.baseline(files))

    def test_priority_and_optional_scripts_without_execution(self):
        code = 'open("ran", "w").close()'
        names = ["scripts/verify.py", "benchmark.py", "scripts/test_browser.py"]
        result = self.discover({**dict.fromkeys(names, code), "Makefile": "verify:\n\texit 1",
                                "README.md": "verify.py --other", "go.mod": "", "test_api.py": ""})
        for key, name in zip(("verify", "benchmark", "browser"), names, strict=True):
            self.assertEqual(result[key], [sys.executable, "-B", name])
        self.assertFalse((self.root / "ran").exists())
        self.assertEqual(set(result["protected"]), set(names))
        self.assertEqual(result["extra"], [])

    def test_mixed_language_and_locked_manager(self):
        for lock, manager in (("pnpm-lock.yaml", "pnpm"), ("yarn.lock", "yarn"),
                              ("package-lock.json", "npm"), ("bun.lock", "bun")):
            files = dict.fromkeys(("Cargo.toml", "Cargo.lock", "go.mod", lock), "")
            files["package.json"] = json.dumps({"scripts": {"check": "tsc", "test": "vitest",
                                                           "bench": "vitest bench", "test:e2e": "playwright test"}})
            result = self.discover(files)
            self.assertEqual(result["verify"], ["cargo", "test", "--locked", "--workspace"])
            self.assertEqual(result["extra"], [["go", "test", "-count=1", "./..."],
                                               [manager, "run", "check"], [manager, "run", "test"]])
            self.assertEqual(result["benchmark"], [manager, "run", "bench"])
            self.assertEqual(result["browser"], [manager, "run", "test:e2e"])
            self.assertEqual(set(result["protected"]), set(files))

    def test_python_suite_alongside_other_stacks(self):
        files = {"tests/api_test.py": "", "pyproject.toml": ""}
        pytest = [sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider"]
        for manifest in ({"package.json": '{"scripts":{"test":"vitest"}}'},
                         {"go.mod": ""}, {"Cargo.toml": ""}, {"Makefile": "check: ; echo pytest"},
                         {"package.json": '{"scripts":{"test":"pytest tests/unit"}}'}):
            with self.subTest(manifest=manifest):
                result = self.discover(files | manifest)
                self.assertEqual(result["extra"], [pytest])
                self.assertEqual(set(result["protected"]), {"pyproject.toml", *manifest})

    def test_no_duplicate_python_suite(self):
        for manifest in ({"package.json": '{"scripts":{"test":"vitest && python -m pytest -q"}}'},
                         {"Makefile": "test:\n\t@pytest"}, {"Makefile": "verify: ; run-all"}):
            with self.subTest(manifest=manifest):
                result = self.discover({"test_api.py": ""} | manifest)
                self.assertIsNotNone(result["verify"])
                self.assertEqual(result["extra"], [])

    def test_makefile_and_node_priority(self):
        files = {"Makefile": "verify:\n\tpytest\nbench: build\ne2e:\n\trun\n",
                 "package.json": '{"scripts":{"verify":"tsc","test":"vitest"}}'}
        result = self.discover(files)
        self.assertEqual(result["verify"], ["make", "-f", "Makefile", "verify"])
        self.assertEqual(result["benchmark"], ["make", "-f", "Makefile", "bench"])
        self.assertEqual(result["browser"], ["make", "-f", "Makefile", "e2e"])
        files["Makefile"] = "verify := value\ntest:\n\tpytest"
        result = self.discover(files)
        self.assertEqual(result["verify"], ["npm", "run", "verify"])
        self.assertEqual(result["extra"], [])

    def test_skip_placeholders_and_untracked_inputs(self):
        self.baseline({"verify.py": "raise Exception", "PRIVATE.md": "go test"})
        for command in ("", " true ", "exit 0", ":", 'echo "Error: no test specified" && exit 1'):
            result = self.discover({"package.json": json.dumps({"scripts": {"test": command}})})
            self.assertIsNone(result["verify"])
        result = self.discover({"tests/test_core.py": "", "pytest.ini": ""})
        self.assertEqual(result["verify"], [sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider"])
        self.assertEqual(set(result["protected"]), {"pytest.ini"})

    def test_invalid_or_changed_manifest(self):
        before = self.baseline({"package.json": "{}"})
        (self.root / "package.json").write_text('{"scripts":{"test":1}}')
        with self.assertRaisesRegex(ValueError, "变化"):
            infer(self.root, before)
        with self.assertRaisesRegex(ValueError, "scripts"):
            self.discover({"package.json": '{"scripts":{"test":1}}'})

    def test_fallback_make_and_ambiguous_lockfiles(self):
        result = self.discover({"Makefile": "verify: # todo\n\t@true\ncheck: ; exit 0\ntest: build"})
        self.assertEqual(result["verify"], ["make", "-f", "Makefile", "test"])
        files = {"yarn.lock": "", "pnpm-lock.yaml": "", "package.json": '{"scripts":{"test":"vitest"}}'}
        with self.assertRaisesRegex(ValueError, "锁文件"):
            self.discover(files)
        files["package.json"] = '{"packageManager":"pnpm@9","scripts":{"test":"vitest"}}'
        self.assertEqual(self.discover(files)["verify"], ["pnpm", "run", "test"])

    def test_tool_search_excludes_repository(self):
        name = "npm.cmd" if os.name == "nt" else "npm"
        for directory in (self.root, self.home):
            path = directory / name
            path.touch()
            path.chmod(0o755)
        with patch.object(os, "get_exec_path", return_value=[".", str(self.root), str(self.home)]):
            self.assertEqual(resolve_tool(self.root, "npm"), str(self.home / name))
            with self.assertRaisesRegex(ValueError, "make"):
                resolve_tool(self.root, "make")
