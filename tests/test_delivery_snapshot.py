import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


mod = runpy.run_path(Path(__file__).resolve().parents[1] / "skills/me-tools/scripts/delivery/snapshot.py")
root, capture, errors, committed = (mod[k] for k in ("root", "capture", "commit_errors", "is_committed"))
normalize_scope, scope_errors = mod["normalize_scope"], mod["scope_errors"]


class SnapshotTest(unittest.TestCase):
    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo, stderr=subprocess.PIPE)

    def write(self, name, content="work"):
        (self.repo / name).write_bytes(content.encode())

    def setUp(self):
        self.repo = Path(self.enterContext(TemporaryDirectory())).resolve()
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

    def test_scope_paths(self):
        self.assertEqual(normalize_scope([r".\src\子 目录", "src/子 目录/", "./a"]), ["a", "src/子 目录"])
        for path in ("", " ", ".", "../a", r"src\..\a", "/a", r"\a", r"C:\a", "C:a",
                     r"\\server\share", ".Git/config", "a/*", "a\x00b", None):
            with self.subTest(path=path), self.assertRaises(ValueError):
                normalize_scope([path])
        with self.assertRaises(ValueError):
            normalize_scope("src")

    def test_scope_only_counts_new_changes_and_matches_whole_components(self):
        self.baseline()
        self.write("a", "existing")
        self.write("notes")
        before = capture(self.repo)
        (self.repo / "src").mkdir()
        self.write("src/new")
        self.write("b")
        tested = capture(self.repo)
        self.assertFalse(scope_errors(before, tested, ["src", "b"]))
        self.assertFalse(scope_errors(before, tested, []))
        self.assertIn("b", scope_errors(before, tested, ["src"])[0])
        self.write("src-other")
        self.write("notes", "longer")
        (self.repo / "a").unlink()
        self.assertEqual(scope_errors(before, capture(self.repo), ["src", "b"]),
                         ["超出写入范围：a、notes、src-other"])
        tested["modes"]["a"] ^= 0o100
        self.assertEqual(scope_errors(before, tested, ["src", "b"]), ["超出写入范围：a"])

    def test_scope_detects_index_only_changes_even_when_already_staged(self):
        self.baseline()
        self.write("a", "staged")
        self.git("add", "a")
        self.write("a", "newer")
        before = json.loads(json.dumps(capture(self.repo)))
        self.assertFalse(scope_errors(before, capture(self.repo), ["b"]))
        self.git("add", "a")
        tested = capture(self.repo)
        self.assertEqual(before["files"], tested["files"])
        self.assertEqual(before["staged"], tested["staged"])
        self.assertEqual(scope_errors(before, tested, ["b"]), ["超出写入范围：a"])
        self.git("restore", "--staged", "a")
        self.assertTrue(scope_errors(tested, capture(self.repo), ["b"]))

    def test_unborn_head_and_single_commit_only(self):
        (self.repo / "sub").mkdir()
        self.assertEqual(root(self.repo / "sub"), self.repo)
        before = capture(self.repo)
        self.assertEqual(before["head"], "")
        self.assertEqual(before["branch"], "task")
        self.assertTrue(errors(before, before))
        self.write("说明 文档.md")
        self.git("add", ".")
        tested = json.loads(json.dumps(capture(self.repo)))
        self.assertFalse(errors(before, tested))
        self.git("commit", "-m", "first")
        self.assertTrue(committed(self.repo, tested, capture(self.repo)))
        self.git("commit", "--allow-empty", "-m", "second")
        self.assertFalse(committed(self.repo, tested, capture(self.repo)))

    def test_stale_worktree_untracked_and_unrelated_original_edits(self):
        self.baseline()
        self.write("a", "user work")
        self.write("notes.txt", "personal")
        self.write("ssh.md", "personal")
        before = capture(self.repo)
        self.assertEqual(before["dirty"], ["a"])
        self.assertEqual(list(before["untracked"]), ["notes.txt"])
        self.write("b")
        self.git("add", "b")
        tested = capture(self.repo)
        self.assertFalse(errors(before, tested))
        self.write("forgotten.py")
        self.assertTrue(errors(before, capture(self.repo)))
        (self.repo / "forgotten.py").unlink()
        self.write("b", "more")
        self.assertTrue(errors(before, capture(self.repo)))
        self.write("b")
        self.git("commit", "-m", "fix")
        self.assertTrue(committed(self.repo, tested, capture(self.repo)))
        self.write("a", "changed")
        self.assertFalse(committed(self.repo, tested, capture(self.repo)))

    def test_preexisting_staging_preserved_and_not_included(self):
        self.baseline()
        self.write("a", "user work")
        self.git("add", "a")
        before = capture(self.repo)
        self.write("b")
        self.git("add", "b")
        self.assertTrue(errors(before, capture(self.repo)))
        self.git("restore", "--staged", "a")
        self.assertTrue(errors(before, capture(self.repo)))
        self.git("restore", "a")
        self.assertTrue(errors(before, capture(self.repo)))

    def test_partial_commit_binds_original_index_even_with_an_alternate_index(self):
        self.baseline()
        self.write("a", "staged")
        self.git("add", "a")
        self.write("a", "newer")
        before = capture(self.repo)
        self.write("b")
        self.git("add", "b")
        tested = capture(self.repo)
        self.assertFalse(errors(before, tested, isolate=True))
        alternate = dict(os.environ, GIT_INDEX_FILE=str(self.repo / ".git" / "alternate"))
        for argv in (["read-tree", "HEAD"], ["add", "b"]):
            subprocess.run(["git", *argv], cwd=self.repo, env=alternate, check=True)
        # Simulate the hook environment without rewriting the worker's native environment.
        with patch.object(os, "environ", alternate):
            self.assertEqual(capture(self.repo), tested)
            with self.assertRaisesRegex(ValueError, "保留原有暂存"):
                mod["check_commit_index"](self.repo, tested, {"a"})
        self.git("add", "a")
        self.assertTrue(errors(before, capture(self.repo), isolate=True))
        self.git("restore", "--staged", "a")
        self.assertTrue(errors(before, capture(self.repo), isolate=True))

    def test_partial_commit_rejects_wrong_committed_tree_with_same_remaining_paths(self):
        self.baseline()
        self.write("a", "staged")
        self.git("add", "a")
        self.write("a", "other")
        self.write("b")
        self.git("add", "b")
        tested = capture(self.repo)
        self.git("commit", "--only", "-m", "wrong", "--", "a", "b")
        self.write("a", "staged")
        self.git("add", "a")
        self.write("a", "other")
        current = capture(self.repo)
        self.assertEqual(current["staged"], ["a"])
        self.assertEqual(current["index"], tested["index"])
        self.assertFalse(committed(self.repo, tested, current, {"a"}))

    def test_untracked_inputs_bind_content_without_becoming_tracked(self):
        self.baseline()
        inputs = ("verify.py", "说明.MD", "README", "ui.tsx", "Makefile")
        for name in inputs:
            self.write(name, "old")
        before = capture(self.repo)
        self.write("b")
        self.git("add", "b")
        tested = capture(self.repo)
        self.assertFalse(errors(before, tested))
        self.git("commit", "-m", "fix")
        self.assertTrue(committed(self.repo, tested, capture(self.repo)))
        for name in inputs:
            path = self.repo / name
            info = path.stat()
            self.write(name, "new")
            os.utime(path, ns=(info.st_atime_ns, info.st_mtime_ns))
        current = capture(self.repo)
        self.assertFalse(committed(self.repo, tested, current))
        for name in inputs:
            self.assertEqual(before["files"][name], hashlib.sha256(b"old").hexdigest())
            self.assertEqual(current["files"][name], hashlib.sha256(b"new").hexdigest())
            self.assertEqual(current["untracked"][name][:4], tested["untracked"][name][:4])
            self.assertIn(current["files"][name], current["untracked"][name])
            self.assertIn(name, scope_errors(tested, current, ["b"])[0])
        self.git("add", "verify.py")
        self.assertIn("待提交范围含已有改动：verify.py", errors(tested, capture(self.repo)))

    def test_large_untracked_input_uses_streaming_digest(self):
        with (self.repo / "large.md").open("wb") as stream:
            stream.truncate(17 * 1024 * 1024)
        with patch.object(Path, "read_bytes", side_effect=AssertionError):
            state = capture(self.repo)
        self.assertEqual(state["untracked"]["large.md"][-1], state["files"]["large.md"])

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
        self.git("add", "-f", "PrIvAtE.md", ".env.local")
        original = Path.open

        def guard(path, *args, **kwargs):
            self.assertIn(path.name, ("a", "b"))
            return original(path, *args, **kwargs)

        with patch.object(Path, "open", guard):
            tested = capture(self.repo)
        self.assertEqual(set(tested["untracked"]), {"scratch.bin", "untracked"})
        self.assertEqual(tested["excluded"], [".env.local", "PrIvAtE.md"])
        self.assertTrue(errors(before, tested))

    def test_deleted_file_and_changed_branch(self):
        before = self.baseline()
        self.git("rm", "a")
        tested = capture(self.repo)
        self.assertFalse(errors(before, tested))
        self.git("branch", "-m", "renamed")
        self.assertTrue(errors(before, capture(self.repo)))

    def test_ignored_copy_of_deleted_file_is_still_visible_to_tests(self):
        self.write(".gitignore", "/a\n")
        self.write("a")
        self.git("add", "-f", ".gitignore", "a")
        self.git("commit", "-m", "base")
        before = capture(self.repo)
        self.git("rm", "--cached", "a")
        tested = capture(self.repo)
        self.assertNotIn("a", tested["untracked"])
        self.assertTrue(errors(before, tested))

    def test_text_normalization_respects_attributes(self):
        self.write(".gitattributes", "*.py text eol=lf\n*.dat -text\n")
        self.write("code.py", "line\r\n")
        self.write("raw.dat", "line\n")
        self.git("add", ".")
        self.assertFalse(capture(self.repo)["unstaged"])
        self.write("raw.dat", "line\r\n")
        self.assertEqual(capture(self.repo)["unstaged"], ["raw.dat"])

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
