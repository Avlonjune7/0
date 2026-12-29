"""All destructive probes use a new, disposable worktree, never the repository under test."""
from contextlib import chdir
import ctypes
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import zipfile

SCRIPT = Path(__file__).resolve().parents[1] / "skills/me-tools/scripts/space.py"
with patch.object(sys, "path", [str(SCRIPT.parent), *sys.path]):
    import space


class SpaceTest(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.root = self.home / "当前 project"
        self.root.mkdir()
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(HOME=str(self.home), USERPROFILE=str(self.home), PYTHONUTF8="1",
                   GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        self.enterContext(patch.dict(os.environ, env, clear=True))
        self.enterContext(chdir(self.root))
        self.git("init", "-qb", "main")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.write(".gitignore", b".local/\n.artifacts/\ndist/\nbackup/\ntarget/\n")
        self.write("notes", b"before")
        self.git("add", ".")
        self.git("commit", "-qm", "initial")
        self.source = self.package("web")

    def git(self, *args):
        return subprocess.check_output(["git", *args], stderr=subprocess.PIPE)

    def write(self, name, data=b"keep"):
        path = Path(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def package(self, base):
        path = Path(base) / ".artifacts/site.zip"
        path.parent.mkdir(parents=True)
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("index.html", b"x" * 19000)
        return path

    def cli(self, *args, code=0, cwd=None):
        p = subprocess.run([sys.executable, "-I", "-B", SCRIPT, *args], cwd=cwd, capture_output=True,
                           encoding="utf-8", errors="replace", timeout=15)
        self.assertEqual(p.returncode, code, (args, p.stdout, p.stderr))
        if code == 1:
            self.assertTrue(p.stderr.strip())
            return p.stderr
        return json.loads(p.stdout)

    def leftover(self, source=None):
        # A real reader outlives a successful rehearsal and blocks its immediate cleanup.
        with self.assertRaises(PermissionError) as exc:
            with space.rehearsal(source or self.source) as target:
                stream = target.open("rb")
        stream.close()
        self.assertEqual(exc.exception.winerror, 32)
        self.assertTrue((target.parent / space.DONE).is_file())
        return target

    def ticket(self, scope="."):
        return space.inventory(Path(scope))["probes"][0]["id"]

    def fingerprint(self):
        return {p: (p.stat().st_ino, p.stat().st_mtime_ns, hashlib.sha256(p.read_bytes()).digest())
                for p in self.root.rglob("*") if p.is_file() and ".git" not in p.parts}

    def test_default_is_metadata_only_and_counts_ignored_once(self):
        self.write("web/dist/index.html", b"x" * 65536)
        self.write("web/target/first", b"z" * 4096)
        os.link("web/target/first", "web/dist/second")
        self.write("web/PRIVATE.md", b"p" * 10000)
        self.write("web/.ssh/key")
        self.write("web/归档/all.zip")
        self.write("web/untracked.py")
        self.write("api/other")
        target = self.leftover()
        before = self.fingerprint()
        with (patch.object(Path, "open", side_effect=AssertionError),
              patch.object(space.winfiles, "digest", side_effect=AssertionError)):
            report = space.inventory(Path("web"))
        self.assertEqual(report, self.cli("--scope", "web"))
        self.assertEqual(report["files"], 6)
        self.assertEqual(report["skipped"]["duplicate"], 1)
        self.assertIn("dist", [item["path"] for item in report["directories"]])
        self.assertGreaterEqual(report["allocated_bytes"], 65536 + 2 * 19000)
        self.assertNotIn("PRIVATE", str(report))
        self.assertEqual(self.fingerprint(), before)
        self.assertTrue(target.exists())

    def test_rehearsal_recovers_and_stays_flat_after_repeated_runs(self):
        self.write("notes", b"staged")
        self.git("add", "notes")
        self.write("notes", b"working")
        self.write("web/.artifacts/verification.json")
        self.write("web/dist/index.html")
        self.write("web/backup/site.zip")
        self.write("web/.local/notes.txt")
        self.write("web/target/reusable")
        self.write("untracked.py")
        index = self.git("ls-files", "--stage")
        outside = self.leftover(self.package("api"))
        before = self.fingerprint()
        target = self.leftover()
        first = self.cli("--scope", "web")
        self.assertEqual(len(first["probes"]), 1)
        token = first["probes"][0]["id"]
        for scope in (".", "api"):
            self.cli("--reclaim", token, "--scope", scope, code=1)
        self.assertTrue(target.exists())
        args = ("--scope", "web", "--reclaim", token)
        result = self.cli(*args)
        self.assertFalse(target.parent.exists())
        self.assertTrue(outside.exists())
        self.assertEqual(result["rebuild_copy_bytes"], self.source.stat().st_size)
        after = self.cli("--scope", "web")
        self.assertEqual(first["allocated_bytes"] - after["allocated_bytes"], result["removed_allocated_bytes"])
        self.assertGreater(result["removed_allocated_bytes"], 0)
        self.assertEqual(after["probes"], [])
        self.cli(*args, code=1)
        for _ in range(2):
            with space.rehearsal(self.source) as fresh:
                with zipfile.ZipFile(fresh) as package:
                    self.assertIsNone(package.testzip())
            self.assertEqual(space.inventory(Path("web")), after)
        self.assertEqual(self.git("ls-files", "--stage"), index)
        self.assertEqual(self.fingerprint(), before)

    def test_no_arbitrary_paths_or_trust_in_file_names(self):
        for name in ("web/.artifacts/verification.json", "web/dist/index.html", "web/backup/out.zip",
                     "web/target/debug", "web/ssh.md", "web/a.py", "web/.local/ordinary.tmp"):
            self.write(name)
        fake = Path("web/.local") / ("zip-drill-" + "a" * 32)
        self.write(fake / "site.zip", self.source.read_bytes())
        self.write(fake / space.DONE, b"0" * 64)
        before = self.fingerprint()
        for path in (self.source, "web/.artifacts/verification.json", "web/dist/index.html", "../outside",
                     "web/.local/ordinary.tmp", fake, Path.cwd()):
            self.assertIn("ID", self.cli("--reclaim", path, code=1))
        self.assertIn("凭据", self.cli("--reclaim", self.ticket(), code=1))
        self.assertEqual(self.fingerprint(), before)

    def test_failed_rehearsal_is_never_marked_complete(self):
        with self.assertRaisesRegex(RuntimeError, "failed"):
            with space.rehearsal(self.source) as target:
                raise RuntimeError("failed")
        report = self.cli()
        self.assertEqual(report["probes"], [])
        self.assertEqual(report["skipped"]["unfinished"], 1)
        self.assertEqual(target.read_bytes(), self.source.read_bytes())

    def test_producer_only_removes_its_own_new_empty_directory(self):
        local = Path("web/.local")
        with self.assertRaises(FileNotFoundError):
            with space.rehearsal(self.source.with_name("missing.zip")):
                self.fail("missing source")
        self.assertFalse(local.exists())
        with space.rehearsal(self.source) as copy:
            self.assertEqual(copy.read_bytes(), self.source.read_bytes())
        self.assertFalse(local.exists())
        local.mkdir()
        with space.rehearsal(self.source):
            pass
        self.assertEqual(list(local.iterdir()), [])

    def test_boundaries_and_redirection(self):
        self.write("archive/.local/file")
        self.write("web/nested/.git", b"gitdir: ../outside")
        self.write("web/nested/x/file")
        self.write("web/secrets/key")
        self.git("init", "-q", "other")
        self.git("init", "--bare", "-q", "bare")
        self.git("worktree", "add", "-q", "--detach", "linked", "HEAD")
        self.assertEqual(self.cli()["skipped"]["repository"], 4)
        for path in ("", "..", ".", "../sibling", "web/../web", self.root, "web/nested/x", "other", "linked",
                     "archive", "bare", "web/secrets", ".git", "web:stream", "web.", "/web", "C:web"):
            with self.subTest(path=path):
                if path == ".":
                    self.cli(cwd="web", code=1)
                else:
                    self.cli("--scope", path, code=1)
        for key in ("GIT_DIR", "GIT_INDEX_FILE", "GIT_WORK_TREE", "GIT_COMMON_DIR"):
            with patch.dict(os.environ, {key: str(self.home)}):
                self.assertIn("Git", self.cli(code=1))

    def test_file_in_use_or_hardlinked(self):
        target = self.leftover()
        proof = target.parent / space.DONE
        before = self.fingerprint()
        for p in (target, proof):
            with p.open("rb"):
                self.assertIn("32", self.cli("--reclaim", self.ticket(), code=1))
        for p in (target, proof, self.source):
            alias = self.home / "elsewhere"
            os.link(p, alias)
            self.assertIn("硬链接", self.cli("--reclaim", self.ticket(), code=1))
            self.assertEqual(alias.read_bytes(), p.read_bytes())
            alias.unlink()
        self.assertEqual(self.fingerprint(), before)

    def test_git_staged_and_head_deleted_are_protected(self):
        target = self.leftover()
        ticket = self.ticket()
        before = self.fingerprint()
        self.git("add", "-f", str(target))
        self.assertIn("暂存", self.cli("--reclaim", ticket, code=1))
        self.git("commit", "-qm", "tracked by mistake")
        self.git("rm", "-q", "--cached", str(target))
        index = self.git("ls-files", "--stage")
        self.assertIn("HEAD", self.cli("--reclaim", ticket, code=1))
        with patch.dict(os.environ, {"GIT_LITERAL_PATHSPECS": "1"}):
            self.assertIn("HEAD", self.cli("--reclaim", ticket, code=1))
        self.assertEqual(self.git("ls-files", "--stage"), index)
        self.assertEqual(self.fingerprint(), before)

    def test_ignore_and_membership_checked_again(self):
        target = self.leftover()
        ticket = self.ticket()
        ignore = Path(".gitignore")
        original = ignore.read_bytes()
        ignore.write_bytes(b".artifacts/\n")
        self.cli("--reclaim", ticket, code=1)
        ignore.write_bytes(original)
        self.write(target.parent / "keep.txt")
        self.cli("--reclaim", ticket, code=1)
        self.assertIn("其他文件", self.cli("--reclaim", self.ticket(), code=1))
        self.assertTrue(target.exists())
        self.assertTrue((target.parent / "keep.txt").exists())

    def test_ordinary_replacement_even_with_same_size_time_and_contents(self):
        target = self.leftover()
        token = self.ticket()
        info = target.stat()
        old = self.home / "original"
        target.rename(old)
        self.write(target, old.read_bytes())
        os.utime(target, ns=(info.st_atime_ns, info.st_mtime_ns))
        self.assertIn("变化", self.cli("--reclaim", token, code=1))
        self.assertIn("身份", self.cli("--reclaim", self.ticket(), code=1))
        self.assertEqual(target.read_bytes(), old.read_bytes())

    def test_package_missing_changed_or_linked(self):
        target = self.leftover()
        token = self.ticket()
        old = self.home / "retained"
        self.source.rename(old)
        self.cli("--reclaim", token, code=1)
        self.source.symlink_to(old)
        self.cli("--reclaim", token, code=1)
        self.source.unlink()
        self.write(self.source, b"other" * 99)
        self.cli("--reclaim", token, code=1)
        self.assertEqual(target.read_bytes(), old.read_bytes())

    def test_copied_receipt_and_payload_edit_are_not_adopted(self):
        target = self.leftover()
        receipt = target.parent / space.DONE
        saved = self.home / "saved"
        receipt.rename(saved)
        self.write(receipt, saved.read_bytes())
        self.assertIn("凭据", self.cli("--reclaim", self.ticket(), code=1))
        self.assertTrue(target.is_file())
        receipt.unlink()
        saved.rename(receipt)
        stat = target.stat()
        target.write_bytes(b"X" * stat.st_size)
        os.utime(target, ns=(stat.st_atime_ns, stat.st_mtime_ns))
        self.cli("--reclaim", self.ticket(), code=1)
        self.assertEqual(target.read_bytes(), b"X" * stat.st_size)

    def test_parent_replaced_with_junction_after_inventory(self):
        target = self.leftover()
        token = self.ticket()
        real = self.home / "private copy"
        target.parent.rename(real)
        subprocess.run(["pwsh", "-NoProfile", "-Command",
                        "New-Item -ItemType Junction -Path $env:LINK -Target $env:DEST | Out-Null"],
                       env={**os.environ, "LINK": str(target.parent), "DEST": str(real)}, check=True)
        self.assertEqual(self.cli()["skipped"]["link"], 1)
        self.cli("--scope", target.parent, code=1)
        self.cli("--reclaim", token, code=1)
        self.assertEqual((real / target.name).read_bytes(), self.source.read_bytes())
        self.assertTrue(target.parent.is_junction())

    def test_reparse_point_inside_candidate_and_nested_repository(self):
        target = self.leftover()
        token = self.ticket()
        real = self.home / "keep"
        target.rename(real)
        target.symlink_to(real)
        self.cli("--reclaim", token, code=1)
        self.cli("--reclaim", self.ticket(), code=1)
        self.assertTrue(target.is_symlink())
        self.write(target.parent.parent / ".git")
        self.assertEqual(self.cli()["probes"], [])
        self.cli("--reclaim", token, code=1)
        self.assertEqual(real.read_bytes(), self.source.read_bytes())

    def test_alternate_streams_rejected(self):
        target = self.leftover()
        stream = self.write(str(target) + ":keep", b"private")
        self.assertIn("数据流", self.cli("--reclaim", self.ticket(), code=1))
        self.assertEqual(stream.read_bytes(), b"private")
        self.assertTrue(target.exists())

    def test_access_failure_is_visible_and_does_not_open_contents(self):
        target = self.leftover()
        token = self.ticket()
        with space.winfiles.opened(target.parent, directory=True, delete=True):
            report = self.cli(code=2)
            self.assertTrue(report["errors"])
            self.assertFalse(report["probes"])
            self.cli("--reclaim", token, code=1)
        self.assertTrue(target.exists())

    def test_replaced_ancestor_invalidates_old_and_reissued_tickets(self):
        target = self.leftover()
        token = self.ticket()
        local = target.parent.parent
        renamed = local.with_name("old-local")
        local.rename(renamed)
        local.mkdir()
        (renamed / target.parent.name).rename(target.parent)
        self.assertIn("变化", self.cli("--reclaim", token, code=1))
        self.assertIn("身份", self.cli("--reclaim", self.ticket(), code=1))
        self.assertEqual(target.read_bytes(), self.source.read_bytes())

    def test_repository_added_immediately_before_disposal(self):
        target = self.leftover()
        token = self.ticket()
        check = space._untracked_ignored
        calls = 0

        def check_and_change(*args):
            nonlocal calls
            check(*args)
            calls += 1
            if calls == 2:
                self.write("web/.git", b"gitdir: external")

        with patch.object(space, "_untracked_ignored", check_and_change), self.assertRaisesRegex(ValueError, "仓库"):
            space.reclaim(Path("."), token)
        self.assertEqual(target.read_bytes(), self.source.read_bytes())
        self.assertTrue((target.parent / space.DONE).is_file())

    def test_second_disposition_failure_unmarks_the_first_file(self):
        self.leftover()
        token = self.ticket()
        before = self.fingerprint()
        update = space.winfiles.update
        calls = 0

        def fail_second(*args):
            nonlocal calls
            calls += 1
            if calls == 2:
                ctypes.set_last_error(5)
                return 0
            return update(*args)

        with patch.object(space.winfiles, "update", fail_second), self.assertRaises(PermissionError):
            space.reclaim(Path("."), token)
        self.assertEqual(calls, 3)
        self.assertEqual(self.fingerprint(), before)

    def refuse_during_disposal(self, change, reason):
        before = self.fingerprint()
        update = space.winfiles.update
        calls = 0

        def change_before_second_mark(*args):
            nonlocal calls
            calls += 1
            if calls == 2:
                change()
            return update(*args)

        with patch.object(space.winfiles, "update", change_before_second_mark), self.assertRaisesRegex(ValueError, reason):
            space.reclaim(Path("."), self.ticket())
        self.assertEqual(calls, 4)
        self.assertLessEqual(before.items(), self.fingerprint().items())

    def test_hardlink_created_during_disposal_is_preserved(self):
        target = self.leftover()
        alias = self.home / "external"
        self.refuse_during_disposal(lambda: os.link(target.parent / space.DONE, alias), "硬链接")
        self.assertTrue(alias.samefile(target.parent / space.DONE))

    def test_new_file_during_disposal_preserves_all_three_files(self):
        path = self.leftover().parent / "personal.txt"
        self.refuse_during_disposal(lambda: self.write(path), "变化")
        self.assertEqual(path.read_bytes(), b"keep")

    def test_retained_package_linked_during_disposal(self):
        self.leftover()
        alias = self.home / "external"
        self.refuse_during_disposal(lambda: os.link(self.source, alias), "硬链接")
        self.assertTrue(alias.samefile(self.source))
