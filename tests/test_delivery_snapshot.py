import hashlib
import os
from pathlib import Path
import sys
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


with patch.object(sys, "path", [str(Path(__file__).resolve().parents[1] / "skills/me-tools/scripts"), *sys.path]):
    from delivery.snapshot import capture, head_files
    from delivery import checks


class SnapshotTest(unittest.TestCase):
    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo, env=self.env, stderr=subprocess.PIPE)

    def write(self, name, content="work"):
        (self.repo / name).write_bytes(content.encode())

    def setUp(self):
        self.repo = Path(self.enterContext(TemporaryDirectory())).resolve()
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        self.env = env
        self.git("init", "-b", "task")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "core.autocrlf", "false")
        self.git("config", "commit.gpgsign", "false")
        self.git("config", "core.hooksPath", ".empty-hooks")

    def baseline(self):
        self.write("a", "old")
        self.write("b", "old")
        self.git("add", "a", "b")
        self.git("commit", "-m", "base")
        return capture(self.repo)

    def test_index_and_same_size_untracked_edits_are_visible(self):
        self.baseline()
        inputs = ("verify.py", "说明.MD", "README", "ui.tsx", "Makefile")
        for name in inputs:
            self.write(name, "old")
        before = capture(self.repo)
        self.write("b", "new")
        self.git("add", "b")
        self.write("b", "old")
        tested = capture(self.repo)
        self.assertEqual(tested.files, before.files)
        self.assertNotEqual(tested.index, before.index)
        for name in inputs:
            path = self.repo / name
            info = path.stat()
            self.write(name, "new")
            os.utime(path, ns=(info.st_atime_ns, info.st_mtime_ns))
        current = capture(self.repo)
        for name in inputs:
            self.assertEqual(before.files[name], hashlib.sha256(b"old").digest())
            self.assertEqual(current.files[name], hashlib.sha256(b"new").digest())
        self.assertEqual(current.index, tested.index)

    def test_unborn_index_and_missing_head(self):
        self.write("first.py")
        self.git("add", "first.py")
        self.assertIn("first.py", capture(self.repo).files)
        with self.assertRaises(subprocess.CalledProcessError), head_files(self.repo):
            self.fail("unborn HEAD cannot be used as a baseline")

    def test_head_blobs_exclude_private_paths_and_preserve_bytes(self):
        self.write("PrIvAtE.md")
        self.write("src.py", "print(123)")
        self.write("中文 文档.md", "文档" * 50000)
        self.git("add", ".")
        self.git("commit", "-m", "base")
        self.write("src.py", "uncommitted")
        with head_files(self.repo) as (names, read):
            self.assertEqual(set(names), {"src.py", "中文 文档.md"})
            self.assertEqual(read("中文 文档.md"), ("文档" * 50000).encode())
            self.assertEqual(read("src.py"), b"print(123)")
            with self.assertRaises(KeyError):
                read("PrIvAtE.md")

    def test_large_untracked_input_uses_streaming_digest(self):
        with (self.repo / "large.md").open("wb") as stream:
            stream.truncate(17 * 1024 * 1024)
        with patch.object(Path, "read_bytes", side_effect=AssertionError):
            state = capture(self.repo)
        self.assertIn("large.md", state.files)

    def test_untracked_link_rejected_before_open(self):
        self.write("ssh.md")
        try:
            (self.repo / "note.md").symlink_to(self.repo / "ssh.md")
        except OSError:
            self.skipTest("requires symlinks")
        with patch.object(Path, "open", side_effect=AssertionError), self.assertRaisesRegex(ValueError, "note.md"):
            capture(self.repo)

    def test_private_and_unrelated_untracked_contents_are_not_read(self):
        before = self.baseline()
        self.write("PrIvAtE.md")
        self.write(".env.local")
        self.write("untracked")
        self.write("ssh.md")
        self.write("credentials.json")
        self.write("scratch.bin")
        self.write("ssh.md.bak")
        (self.repo / ".docker").mkdir()
        self.write(".docker/config.json")
        self.git("add", "-f", "PrIvAtE.md", ".env.local", "ssh.md.bak")
        original = Path.open

        def guard(path, *args, **kwargs):
            self.assertIn(path.name, ("a", "b"))
            return original(path, *args, **kwargs)

        with patch.object(Path, "open", guard):
            tested = capture(self.repo)
        self.assertEqual(set(tested.files), {"a", "b"})
        self.assertEqual(before.files, tested.files)
        self.assertNotEqual(before.index, tested.index)

    def test_plain_list_rechecks_contents_and_never_reads_unlisted_files(self):
        folder = Path(self.enterContext(TemporaryDirectory())).resolve()
        (folder / "one.py").write_text("x = 1")
        (folder / "unknown.py").write_text("other")
        original = Path.open

        def guard(path, *args, **kwargs):
            self.assertEqual(path.name, "one.py")
            return original(path, *args, **kwargs)

        def edit(*args):
            (folder / "one.py").write_text("x = 2")
            return [], []

        with patch.object(os, "environ", self.env), patch.object(Path, "open", guard), \
                patch.object(checks, "check", side_effect=edit):
            result = checks.inspect(folder, {"0-optimize"}, [], paths=[Path("one.py")])
        self.assertEqual(result["result"], "FAIL")
        self.assertIn("扫描期间文件发生变化", result["fail"])

    def test_plain_list_rejects_linked_parent(self):
        folder = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.write("public.py")
        try:
            (folder / "linked").symlink_to(self.repo, target_is_directory=True)
        except OSError:
            self.skipTest("requires symlinks")
        with patch.object(os, "environ", self.env), patch.object(Path, "open", side_effect=AssertionError), \
                self.assertRaisesRegex(ValueError, "链接"):
            capture(folder, paths=[Path("linked/public.py")])

    def test_deleted_files_disappear_from_scan(self):
        before = self.baseline()
        (self.repo / "a").unlink()
        self.assertIn("a", before.files)
        self.assertNotIn("a", capture(self.repo).files)

    def test_linked_parent_never_followed(self):
        self.baseline()
        nested = self.repo / "src"
        nested.mkdir()
        self.write("src/code.py")
        self.git("add", ".")
        nested.rename(self.repo / "real")
        try:
            nested.symlink_to(self.repo / "real", target_is_directory=True)
        except OSError:
            self.skipTest("requires symlinks")
        with self.assertRaises(ValueError):
            capture(self.repo)
