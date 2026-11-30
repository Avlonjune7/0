import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

WORKSPACE = Path(__file__).resolve().parents[1]
SCRIPT = WORKSPACE / "skills" / "0-build" / "scripts" / "context_map.py"

spec = importlib.util.spec_from_file_location("context_map_mod", SCRIPT)
context_map_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(context_map_mod)


class ContextMapTest(unittest.TestCase):
    def test_extracts_multi_language_signatures_imports_and_approx_note(self):
        with TemporaryDirectory(prefix="ctx-map-") as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            (root / "tests").mkdir()
            (root / "node_modules" / "pkg").mkdir(parents=True)

            (root / "src" / "auth.py").write_text(
                "import os\nfrom pathlib import Path\n\n"
                "class AuthService:\n"
                "    async def verify(self, token: str) -> bool:\n"
                "        return bool(token)\n\n"
                "def helper(x: int) -> int:\n"
                "    return x + 1\n",
                encoding="utf-8",
            )
            (root / "src" / "api.ts").write_text(
                "import './polyfill';\n"
                "import { AuthService } from './auth';\n"
                "export interface User { id: string }\n"
                "export async function fetchUser(id: string): Promise<User> { return { id }; }\n",
                encoding="utf-8",
            )
            (root / "src" / "server.go").write_text(
                'package main\n'
                'import "fmt"\n'
                'import (\n  "net/http"\n)\n'
                "type Server struct{}\n"
                'func (s *Server) Start(addr string) error {\n  msg := "not-an-import"\n  fmt.Println(msg)\n  return nil\n}\n',
                encoding="utf-8",
            )
            (root / "src" / "lib.rs").write_text(
                "use std::fmt;\n"
                "pub struct Engine;\n"
                "pub fn run(x: i32) -> i32 { x }\n",
                encoding="utf-8",
            )
            (root / "tests" / "test_auth.py").write_text("def test_ok(): pass\n", encoding="utf-8")
            (root / "node_modules" / "pkg" / "ignored.js").write_text("export function noise() {}\n", encoding="utf-8")

            data = context_map_mod.build_map(root, ["src"], max_files=20)
            paths = [f["path"] for f in data["files"]]
            self.assertEqual(paths, ["src/api.ts", "src/auth.py", "src/lib.rs", "src/server.go"])
            self.assertEqual(data["related_tests"], ["tests/test_auth.py"])
            self.assertTrue(data["approximate"])

            by_path = {f["path"]: f for f in data["files"]}
            py_sigs = [s for _, s in by_path["src/auth.py"]["symbols"]]
            self.assertIn("class AuthService", py_sigs)
            self.assertIn("  async def verify(self, token: str) -> bool", py_sigs)
            self.assertIn("def helper(x: int) -> int", py_sigs)
            self.assertIn("os", by_path["src/auth.py"]["imports"])

            self.assertIn("./polyfill", by_path["src/api.ts"]["imports"])
            self.assertIn("./auth", by_path["src/api.ts"]["imports"])

            go_imports = by_path["src/server.go"]["imports"]
            self.assertEqual(go_imports, ["fmt", "net/http"])
            self.assertNotIn("not-an-import", go_imports)

            self.assertEqual(by_path["src/lib.rs"]["imports"], ["std::fmt"])
            self.assertIn("approximate", context_map_mod.format_text(data, 120))

    def test_root_single_file_does_not_walk_entire_repo(self):
        with TemporaryDirectory(prefix="ctx-root-file-") as tmp:
            root = Path(tmp).resolve()
            (root / "app.py").write_text("def main():\n    return 1\n", encoding="utf-8")
            (root / "test_app.py").write_text("def test_sibling(): pass\n", encoding="utf-8")
            (root / "tests").mkdir()
            (root / "tests" / "test_app_extra.py").write_text("def test_dir(): pass\n", encoding="utf-8")
            (root / "unrelated" / "deep").mkdir(parents=True)
            (root / "unrelated" / "deep" / "test_app_deep.py").write_text("def test_deep(): pass\n", encoding="utf-8")
            (root / "unrelated" / "deep" / "other.py").write_text("def nope(): pass\n", encoding="utf-8")

            walked_roots: list[Path] = []
            real_walk = os.walk

            def spy_walk(top, *args, **kwargs):
                walked_roots.append(Path(top).resolve())
                return real_walk(top, *args, **kwargs)

            with patch.object(context_map_mod.os, "walk", side_effect=spy_walk):
                data = context_map_mod.build_map(root, ["app.py"], max_files=10)

            self.assertNotIn(root, walked_roots)
            self.assertEqual(walked_roots, [root / "tests"])
            self.assertFalse(data["approximate"])
            self.assertEqual(data["related_tests"], ["test_app.py", "tests/test_app_extra.py"])
            self.assertNotIn("unrelated/deep/test_app_deep.py", data["related_tests"])

    def test_conventional_test_dir_recognized_for_matching_stem(self):
        with TemporaryDirectory(prefix="ctx-test-dir-") as tmp:
            root = Path(tmp).resolve()
            (root / "auth.js").write_text("export function login() {}\n", encoding="utf-8")
            (root / "test").mkdir()
            (root / "test" / "auth.js").write_text("export function runTest() {}\n", encoding="utf-8")

            data = context_map_mod.build_map(root, ["auth.js"], max_files=10)
            self.assertEqual(data["related_tests"], ["test/auth.js"])

    def test_max_files_applies_to_explicit_files_dirs_and_deduplicates(self):
        with TemporaryDirectory(prefix="ctx-max-files-") as tmp:
            root = Path(tmp).resolve()
            (root / "src").mkdir()
            (root / "a.py").write_text("def a(): pass\n", encoding="utf-8")
            (root / "b.py").write_text("def b(): pass\n", encoding="utf-8")
            (root / "src" / "c.py").write_text("def c(): pass\n", encoding="utf-8")
            (root / "src" / "d.py").write_text("def d(): pass\n", encoding="utf-8")

            single = context_map_mod.build_map(root, ["a.py", "b.py"], max_files=1)
            self.assertEqual([f["path"] for f in single["files"]], ["a.py"])

            mixed = context_map_mod.build_map(root, ["a.py", "./a.py", "src"], max_files=2)
            self.assertEqual([f["path"] for f in mixed["files"]], ["a.py", "src/c.py"])

    def test_line_budget_and_compact_json_cli(self):
        with TemporaryDirectory(prefix="ctx-budget-") as tmp:
            root = Path(tmp)
            lines = "\n".join(f"def fn_{i}():\n    return {i}" for i in range(40))
            (root / "big.py").write_text(lines, encoding="utf-8")

            res_text = subprocess.run(
                [sys.executable, "-B", str(SCRIPT), "--root", str(root), "--max-lines", "12"],
                capture_output=True, text=True, encoding="utf-8", check=True,
            ).stdout
            self.assertLessEqual(len(res_text.splitlines()), 12)
            self.assertIn("more entries omitted", res_text)

            res_json = subprocess.run(
                [sys.executable, "-B", str(SCRIPT), "--root", str(root), "--json"],
                capture_output=True, text=True, encoding="utf-8", check=True,
            ).stdout
            self.assertEqual(len(res_json.splitlines()), 1)
            payload = json.loads(res_json)
            self.assertEqual(payload["file_count"], 1)
            self.assertEqual(len(payload["files"][0]["symbols"]), 40)


if __name__ == "__main__":
    unittest.main()
