import importlib.util
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

WORKSPACE = Path(__file__).resolve().parents[1]
SCRIPT = WORKSPACE / "skills" / "0-build" / "scripts" / "context_map.py"

spec = importlib.util.spec_from_file_location("context_map_mod", SCRIPT)
context_map_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(context_map_mod)


class ContextMapTest(unittest.TestCase):
    def test_extracts_multi_language_signatures_and_related_tests(self):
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
                "import { AuthService } from './auth';\n"
                "export interface User { id: string }\n"
                "export async function fetchUser(id: string): Promise<User> { return { id }; }\n",
                encoding="utf-8",
            )
            (root / "src" / "server.go").write_text(
                'package main\nimport (\n  "net/http"\n)\n'
                "type Server struct{}\n"
                "func (s *Server) Start(addr string) error { return nil }\n",
                encoding="utf-8",
            )
            (root / "tests" / "test_auth.py").write_text("def test_ok(): pass\n", encoding="utf-8")
            (root / "node_modules" / "pkg" / "ignored.js").write_text("export function noise() {}\n", encoding="utf-8")

            data = context_map_mod.build_map(root, ["src"], max_files=20)
            paths = [f["path"] for f in data["files"]]
            self.assertEqual(paths, ["src/api.ts", "src/auth.py", "src/server.go"])
            self.assertEqual(data["related_tests"], ["tests/test_auth.py"])

            by_path = {f["path"]: f for f in data["files"]}
            py_sigs = [s for _, s in by_path["src/auth.py"]["symbols"]]
            self.assertIn("class AuthService", py_sigs)
            self.assertIn("  async def verify(self, token: str) -> bool", py_sigs)
            self.assertIn("def helper(x: int) -> int", py_sigs)
            self.assertIn("os", by_path["src/auth.py"]["imports"])

            ts_sigs = [s for _, s in by_path["src/api.ts"]["symbols"]]
            self.assertTrue(any("export interface User" in s for s in ts_sigs))
            self.assertTrue(any("fetchUser" in s for s in ts_sigs))

            go_sigs = [s for _, s in by_path["src/server.go"]["symbols"]]
            self.assertTrue(any("type Server struct" in s for s in go_sigs))
            self.assertTrue(any("Start(addr string)" in s for s in go_sigs))

    def test_line_budget_and_json_cli(self):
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
            payload = json.loads(res_json)
            self.assertEqual(payload["file_count"], 1)
            self.assertEqual(len(payload["files"][0]["symbols"]), 40)


if __name__ == "__main__":
    unittest.main()
