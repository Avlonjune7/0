import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

WORKSPACE = Path(__file__).resolve().parents[1]


def load_snapshot_module():
    path = WORKSPACE / "skills" / "0-optimize" / "scripts" / "baseline_snapshot.py"
    spec = importlib.util.spec_from_file_location("baseline_snapshot_mod", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


snapshot_mod = load_snapshot_module()


class BaselineSnapshotTest(unittest.TestCase):
    def test_pyproject_counts_pep621_and_pep735_without_include_group_inflation(self):
        with TemporaryDirectory(prefix="snapshot-pyproject-") as tmp:
            root = Path(tmp)
            (root / "app.py").write_text("print('ok')\n", encoding="utf-8")
            (root / "pyproject.toml").write_text(
                """
[project]
name = "demo"
version = "0.1.0"
dependencies = ["httpx>=0.27"]

[project.optional-dependencies]
cli = ["rich>=13"]

[dependency-groups]
lint = ["ruff>=0.8"]
dev = [{ include-group = "lint" }, "pytest>=8"]
""".strip(),
                encoding="utf-8",
            )
            before = snapshot_mod.build_snapshot(root, top_n=5, max_files=100)
            self.assertIn("python", before["stacks"])
            self.assertEqual(before["dependencies"], {"pyproject_dependencies": 4})
            self.assertEqual(before["summary"]["total_dependencies"], 4)

            (root / "pyproject.toml").write_text(
                """
[project]
name = "demo"
version = "0.1.0"
dependencies = ["httpx>=0.27"]

[dependency-groups]
lint = ["ruff>=0.8"]
dev = [{ include-group = "lint" }, "pytest>=8"]
""".strip(),
                encoding="utf-8",
            )
            after = snapshot_mod.build_snapshot(root, top_n=5, max_files=100)
            delta = snapshot_mod.compute_delta(before, after)
            self.assertEqual(after["dependencies"], {"pyproject_dependencies": 3})
            self.assertEqual(delta["total_dependencies"], -1)

    def test_pyproject_tool_only_config_does_not_emit_zero_dependency_entry(self):
        with TemporaryDirectory(prefix="snapshot-tool-only-") as tmp:
            root = Path(tmp)
            (root / "app.py").write_text("x = 1\n", encoding="utf-8")
            (root / "pyproject.toml").write_text("[tool.ruff]\nline-length = 100\n", encoding="utf-8")
            snap = snapshot_mod.build_snapshot(root, top_n=5, max_files=100)
            self.assertEqual(snap["dependencies"], {})
            self.assertEqual(snap["summary"]["total_dependencies"], 0)

    def test_pyproject_counts_poetry_dependencies_and_groups_skipping_python(self):
        with TemporaryDirectory(prefix="snapshot-poetry-") as tmp:
            root = Path(tmp)
            (root / "app.py").write_text("print('ok')\n", encoding="utf-8")
            (root / "pyproject.toml").write_text(
                """
[tool.poetry]
name = "demo"
version = "0.1.0"

[tool.poetry.dependencies]
python = "^3.11"
httpx = "^0.27"
pydantic = "^2.9"
rich = "^13.0"

[tool.poetry.group.dev.dependencies]
pytest = "^8.0"
ruff = "^0.8"
""".strip(),
                encoding="utf-8",
            )
            snap = snapshot_mod.build_snapshot(root, top_n=5, max_files=100)
            self.assertEqual(snap["dependencies"], {"pyproject_dependencies": 5})
            self.assertEqual(snap["summary"]["total_dependencies"], 5)


if __name__ == "__main__":
    unittest.main()
