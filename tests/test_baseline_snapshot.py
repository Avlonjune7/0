import importlib.util
import json
from pathlib import Path
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

WORKSPACE = Path(__file__).resolve().parents[1]


def load_snapshot_module():
    path = WORKSPACE / "skills" / "0-optimize" / "scripts" / "baseline_snapshot.py"
    spec = importlib.util.spec_from_file_location("baseline_snapshot_mod", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


snapshot_mod = load_snapshot_module()


class CommandMeasurementTest(unittest.TestCase):
    def measure(self, *args):
        script = WORKSPACE / "skills/0-optimize/scripts/measure.py"
        return subprocess.run([sys.executable, "-B", str(script), "--", *args],
                              capture_output=True, text=True, timeout=15)

    def test_real_cpu_and_peak_with_child_output(self):
        result = self.measure(sys.executable, "-B", "-c", """
import sys, time
data = b'x' * (24 * 1024 * 1024)
start = time.process_time()
while time.process_time() - start < 0.05:
    pass
print(sys.argv[1])
""", "literal argument & spaces")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "literal argument & spaces\n")
        metrics = json.loads(result.stderr)
        self.assertEqual(metrics["scope"], "process")
        self.assertGreater(metrics["wall_sec"], 0)
        self.assertGreaterEqual(metrics["cpu_sec"], 0.04)
        self.assertGreaterEqual(metrics["peak_rss_bytes"], 24 * 1024 * 1024)

    def test_failure_and_launch_error_stay_distinct(self):
        result = self.measure(sys.executable, "-B", "-c", "import sys; print('detail', file=sys.stderr); sys.exit(7)")
        self.assertEqual(result.returncode, 7)
        self.assertEqual(result.stderr.splitlines()[0], "detail")
        self.assertEqual(json.loads(result.stderr.splitlines()[-1])["exit_code"], 7)
        raw = self.measure(sys.executable, "-B", "-c", "import sys; sys.stderr.write('detail'); sys.exit(9)")
        self.assertEqual(raw.returncode, 9)
        self.assertEqual(raw.stderr.splitlines()[0], "detail")
        self.assertEqual(json.loads(raw.stderr.splitlines()[-1])["exit_code"], 9)
        with TemporaryDirectory() as tmp:
            missing = self.measure(str(Path(tmp) / "missing-executable"))
        self.assertEqual(missing.returncode, 127)
        self.assertIn("launch_error", json.loads(missing.stderr))


class WorkspaceInventoryTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory(prefix="workspace inventory ")))

    def write(self, name):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("fixture", encoding="utf-8")

    def test_private_notes_are_not_project_documents(self):
        for name in ("PRIVATE.md", "ssh.md", "docs/ssh.md", "README.md"):
            self.write(name)
        result = snapshot_mod.workspace_inventory(self.root, 10, 100)
        self.assertEqual(result["structure"]["documents"]["paths"], ["README.md", "docs/ssh.md"])
        self.assertEqual(result["cleanup_candidates"], {})
        self.assertEqual(result["entries_scanned"], 2)
        self.assertEqual(snapshot_mod.build_snapshot(self.root, 10, 100)["files_scanned"], 2)

    def test_names_only_and_no_changes(self):
        for name in (
            "README.md", "src/app.py", "scripts/verify.py", "package.json", "docs/verify.md",
            "docs/report-2026-01-01.md", "docs/notes.txt", "dist/generated.js", ".cache/tool/shadow.py",
            "tmp_oneoff.ps1", "old.tar.gz", "logs/app.log", "screenshot-2.png", ".gitignore",
            "private/.git", "private/sub.py", "node_modules/lib/index.js", ".git/config",
            "repo/.hg/store", "repo/app.log", "wc/.svn/entries", "wc/debug.log", "build/.git/config",
            ".env.local", "secrets/token.log", ".ssh/config.toml", "assets/verify.py",
        ):
            self.write(name)
        (self.root / ".gitignore").write_text("dist/\n.cache/\n", encoding="utf-8")
        before = {p: p.stat().st_mtime_ns for p in self.root.rglob("*")}
        with patch.object(Path, "open", side_effect=AssertionError("read contents")), \
             patch.object(subprocess, "run", side_effect=AssertionError("executed tools")):
            result = snapshot_mod.workspace_inventory(self.root, 10, 100)
        self.assertEqual(before, {p: p.stat().st_mtime_ns for p in self.root.rglob("*")})
        self.assertFalse(result["truncated"])
        structure = result["structure"]
        self.assertEqual(structure["source_dirs"]["paths"], [".", "assets", "scripts", "src"])
        self.assertEqual(structure["configurations"]["paths"], ["package.json"])
        self.assertEqual(structure["verify_candidates"]["paths"], ["scripts/verify.py"])
        self.assertIn("README.md", structure["documents"]["paths"])
        self.assertEqual({k: v["paths"] for k, v in result["cleanup_candidates"].items()}, {
            "archives": ["old.tar.gz"], "artifact_dirs": [".cache", "dist"],
            "historical_docs": ["docs/notes.txt", "docs/report-2026-01-01.md"],
            "root_misc": ["tmp_oneoff.ps1"], "temporary_files": ["logs/app.log", "screenshot-2.png"],
        })

    def test_skips_reparse_points_and_rejects_link_root(self):
        self.write("linked/subdir/external.log")
        link = self.root / "linked"
        original = Path.lstat

        def lstat(path):
            if path == link:
                return Mock(st_mode=stat.S_IFDIR, st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT)
            return original(path)

        with patch.object(Path, "lstat", lstat):
            self.assertEqual(snapshot_mod.workspace_inventory(self.root, 10, 100)["entries_scanned"], 0)
            for root in (link, link / "subdir"):
                with self.assertRaises(ValueError):
                    snapshot_mod.workspace_inventory(root, 10, 100)

    def test_limits_and_default_mode(self):
        for name in ("a.log", "b.log", "c.log"):
            self.write(name)
        result = snapshot_mod.workspace_inventory(self.root, top_n=1, max_files=2)
        self.assertTrue(result["truncated"])
        self.assertEqual(result["cleanup_candidates"]["temporary_files"], {"count": 2, "paths": ["a.log"]})
        with patch.object(snapshot_mod, "workspace_inventory", side_effect=AssertionError("extra scan")):
            baseline = snapshot_mod.build_snapshot(self.root, 10, 3)
        self.assertNotIn("cleanup_candidates", baseline)
        self.assertEqual(baseline["files_scanned"], 3)

    def test_read_only_cli_does_not_overwrite_a_report(self):
        self.write("keep.json")
        cmd = [sys.executable, "-B", snapshot_mod.__file__, "--workspace", "--root", str(self.root)]
        report = self.root / "keep.json"
        for option in ("--out", "--compare"):
            result = subprocess.run([*cmd, option, str(report)], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(report.read_text(encoding="utf-8"), "fixture")
        result = subprocess.run(cmd, capture_output=True, check=True)
        self.assertEqual(json.loads(result.stdout)["entries_scanned"], 1)


class BaselineSnapshotTest(unittest.TestCase):
    def test_snapshot_compares_old_reports_without_classifying_files_by_length(self):
        with TemporaryDirectory(prefix="snapshot-length-") as tmp:
            root = Path(tmp)
            (root / "app.py").write_text("pass\n" * 501, encoding="utf-8")
            current = snapshot_mod.build_snapshot(root, top_n=1, max_files=10)
            previous = {"summary": {**current["summary"], "large_files_gt_500": 1}}
            current["delta"] = snapshot_mod.compute_delta(previous, current)
            compact = snapshot_mod.compact_view(current)
            self.assertEqual(compact["summary"]["total_lines"], 501)
            self.assertEqual(compact["delta"]["total_lines"], 0)
            for report in (current, compact):
                self.assertNotIn("large_files_gt_500", report["summary"])
                self.assertNotIn("large_files_gt_500", report["delta"])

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
