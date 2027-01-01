"""Exercise standalone executable scripts/guard.py against real Git commits and tar/zip archives."""

import io
import os
import stat
import subprocess
import tarfile
import unittest
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from scripts import guard

GUARD_SCRIPT = Path(__file__).resolve().parents[1] / "scripts/guard.py"


class GuardTest(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(
            HOME=str(self.home),
            GIT_CONFIG_NOSYSTEM="1",
            GIT_CONFIG_GLOBAL=str(self.home / ".gitconfig"),
        )
        self.root = self.home / "sample project"

    def init_repo(self):
        self.root.mkdir()
        self.git("init", "-q")
        with (self.root / ".git/config").open("a", encoding="utf-8", newline="\n") as cfg:
            cfg.write("[user]\n\tname = Example\n\temail = test@example.invalid\n")
        self.write("engine.py", "LIMIT = 1\n")
        self.write("README.md", "# Sample\n")
        self.git("add", ".")
        self.git("commit", "-qm", "initial")
        self.head = self.git("rev-parse", "HEAD")

    def write(self, name: str, content: str) -> None:
        target = self.root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    def invoke(self, *args, code: int = 0):
        proc = subprocess.run(
            args, env=self.env, cwd=self.root, capture_output=True, encoding="utf-8", errors="replace", check=False
        )
        self.assertEqual(proc.returncode, code, (args, proc.stdout, proc.stderr))
        return proc.stdout.strip()

    def git(self, *args, **kwargs):
        return self.invoke("git", *args, **kwargs)

    def install_hook(self):
        self.git("config", "--global", "hook.delivery-judge.command", f'"{GUARD_SCRIPT.as_posix()}" auto-commit')
        self.git("config", "--global", "hook.delivery-judge.event", "prepare-commit-msg")

    def test_private_path_matrix_including_backups_and_templates(self):
        for blocked in (
            "PRIVATE.md", "ssh.md", "ssh.md.bak", "#PRIVATE.md#", ".ssh.md.swp",
            ".env", ".env.local", ".docker/config.json", ".docker/config.json.old",
            ".npmrc.~1~", "keys/server.pem", "id_ed25519", "secrets.yaml", "auth.json",
        ):
            with self.subTest(blocked=blocked):
                self.assertTrue(guard.private_path(blocked))
        for allowed in (
            "README.md", ".env.example", ".env.sample", ".env.template",
            "config.json", "config.json.old", "src/auth_helper.py",
        ):
            with self.subTest(allowed=allowed):
                self.assertFalse(guard.private_path(allowed))

    def test_blocks_addition_modification_rename_and_allows_deletion_and_partial_commit(self):
        self.init_repo()
        self.write("ssh.md", "initial")
        self.git("add", "ssh.md")
        self.git("commit", "-qm", "tracked-before-guard")
        self.head = self.git("rev-parse", "HEAD")

        self.install_hook()
        self.write("ssh.md", "updated")
        self.git("add", "ssh.md")
        self.git("commit", "--no-verify", "-qm", "modify-private", code=1)
        self.assertEqual(self.git("rev-parse", "HEAD"), self.head)

        # Deleting tracked private file is allowed.
        self.git("rm", "-f", "ssh.md")
        self.git("commit", "-qm", "remove-private")
        self.head = self.git("rev-parse", "HEAD")

        # Renaming into a private path is blocked; renaming into .env.example is allowed.
        self.git("mv", "engine.py", ".env.production")
        self.git("commit", "-qm", "rename-private", code=1)
        self.git("mv", ".env.production", ".env.example")
        self.git("commit", "-qm", "rename-public-template")
        self.head = self.git("rev-parse", "HEAD")

        # Partial commit (--only) inspects Git's candidate temporary index.
        self.write("PRIVATE.md", "secret")
        self.write("README.md", "# Updated\n")
        self.git("add", ".")
        self.git("commit", "-qm", "all", code=1)
        self.git("--literal-pathspecs", "commit", "--only", "-qm", "public-only", "--", "README.md")
        self.assertEqual(self.git("diff", "--cached", "--name-only"), "PRIVATE.md")
        self.git("--literal-pathspecs", "commit", "--only", "-qm", "private-only", "--", "PRIVATE.md", code=1)

    def test_zip_link_targets_are_relative_to_the_containing_directory(self):
        self.root.mkdir()
        archive = self.root / "links.zip"
        for target, reason in (("app", None), ("../lib/app", None), ("../../other", "越出根目录"),
                               ("/etc/config", "非相对路径"), ("../.env", "私有资料"),
                               ("", "非相对路径"), ("app\0x", "非相对路径"), ("a" * 65537, "过长")):
            with self.subTest(target=target[:24]):
                with zipfile.ZipFile(archive, "w") as zf:
                    link = zipfile.ZipInfo("bin/current")
                    link.create_system = 3
                    link.external_attr = (stat.S_IFLNK | 0o777) << 16
                    zf.writestr(link, target)
                if reason:
                    with self.assertRaisesRegex(ValueError, reason):
                        guard.check_archive(archive)
                else:
                    guard.check_archive(archive)
                self.invoke(str(GUARD_SCRIPT), "--archive", str(archive), code=int(bool(reason)))

    def test_alternate_git_index_zip_and_posix_tar_archive_checks(self):
        self.init_repo()
        self.env["GIT_INDEX_FILE"] = str(self.root.parent / "alt-index")
        self.git("read-tree", "HEAD")
        self.write("token.json", "{}")
        self.git("add", "token.json")
        self.invoke(str(GUARD_SCRIPT), "auto-commit", code=1)
        del self.env["GIT_INDEX_FILE"]

        zip_path = self.root / "release.zip"
        for entry, expected_code in (
            ("bin/app", 0),
            (".env.example", 0),
            ("PRIVATE.md", 1),
            ("keys/id_rsa", 1),
            ("../escape.txt", 1),
        ):
            with zipfile.ZipFile(zip_path, "w") as zf:
                zf.writestr(entry, b"payload")
            self.invoke(str(GUARD_SCRIPT), "--archive", str(zip_path), code=expected_code)

        tar_path = self.root / "release.tar.gz"

        def build_tar(configure):
            with tarfile.open(tar_path, "w:gz") as tf:
                configure(tf)

        def add_bytes(tf: tarfile.TarFile, name: str, data: bytes = b"elf"):
            info = tarfile.TarInfo(name)
            info.size = len(data)
            info.mode = 0o755
            tf.addfile(info, io.BytesIO(data))

        # Valid tar with root '.' entry, './' prefix, and internal relative symlink
        def ok_tar(tf: tarfile.TarFile):
            root_dir = tarfile.TarInfo(".")
            root_dir.type = tarfile.DIRTYPE
            tf.addfile(root_dir)
            add_bytes(tf, "./bin/app")
            add_bytes(tf, ".env.example", b"PORT=8080\n")
            sym = tarfile.TarInfo("bin/current")
            sym.type = tarfile.SYMTYPE
            sym.linkname = "app"
            tf.addfile(sym)

        build_tar(ok_tar)
        self.invoke(str(GUARD_SCRIPT), "--archive", str(tar_path), code=0)

        # Blocked tar cases: private path, escaping symlink, symlink to private file, FIFO special node
        for bad_builder in (
            lambda tf: add_bytes(tf, "etc/id_ed25519"),
            lambda tf: add_bytes(tf, "../outside"),
            lambda tf: (
                add_bytes(tf, "bin/app"),
                tf.addfile(self._tar_link("bin/escape", "../../etc/passwd")),
            ),
            lambda tf: (
                add_bytes(tf, "bin/app"),
                tf.addfile(self._tar_link("bin/leak", "../.env.production")),
            ),
            lambda tf: tf.addfile(self._tar_fifo("run/pipe")),
        ):
            build_tar(bad_builder)
            self.invoke(str(GUARD_SCRIPT), "--archive", str(tar_path), code=1)

    def test_tar_stream_checks_late_duplicates_and_truncated_payloads(self):
        path = self.home / "release.tar.xz"
        with tarfile.open(path, "w:xz") as tf:
            for name in ("bin/app", "bin/other", "bin/APP"):
                tf.addfile(tarfile.TarInfo(name))
        with patch.object(tarfile, "open", wraps=tarfile.open) as opened:
            with self.assertRaisesRegex(ValueError, "大小写冲突"):
                guard.check_archive(path)
            self.assertTrue(opened.call_args.kwargs.get("stream"))

        path = self.home / "truncated.tar"
        entry = tarfile.TarInfo("bin/app")
        entry.size = 65537
        path.write_bytes(entry.tobuf() + bytes(entry.size - 1))
        with self.assertRaises(tarfile.ReadError):
            guard.check_archive(path)

    @staticmethod
    def _tar_link(name: str, target: str) -> tarfile.TarInfo:
        info = tarfile.TarInfo(name)
        info.type = tarfile.SYMTYPE
        info.linkname = target
        return info

    @staticmethod
    def _tar_fifo(name: str) -> tarfile.TarInfo:
        info = tarfile.TarInfo(name)
        info.type = tarfile.FIFOTYPE
        return info


if __name__ == "__main__":
    unittest.main()
