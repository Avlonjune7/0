"""Exercise standalone scripts/guard.py against real Git commits and ZIP archives."""

import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import zipfile

from scripts import guard

GUARD_SCRIPT = Path(__file__).resolve().parents[1] / "scripts/guard.py"


class GuardTest(unittest.TestCase):
    def setUp(self):
        home = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(
            USERPROFILE=str(home),
            HOME=str(home),
            PYTHONUTF8="1",
            GIT_CONFIG_NOSYSTEM="1",
            GIT_CONFIG_GLOBAL=str(home / ".gitconfig"),
        )
        self.root = home / "sample project"
        self.root.mkdir()
        self.git("init", "-q")
        self.git("config", "user.name", "Example")
        self.git("config", "user.email", "test@example.invalid")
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
            args, env=self.env, cwd=self.root, capture_output=True, encoding="utf-8", errors="replace"
        )
        self.assertEqual(proc.returncode, code, (args, proc.stdout, proc.stderr))
        return proc.stdout.strip()

    def git(self, *args, **kwargs):
        return self.invoke("git", *args, **kwargs)

    def install_hook(self):
        self.git(
            "config", "--global", "hook.delivery-judge.command",
            f'"{Path(sys.executable).as_posix()}" -I -B "{GUARD_SCRIPT.as_posix()}" auto-commit',
        )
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

    def test_legacy_client_hook_call_is_inert(self):
        proc = subprocess.run(
            [sys.executable, "-I", "-B", str(GUARD_SCRIPT), "hook"],
            env=self.env, cwd=self.root, input=json.dumps({"hookEventName": "Stop"}),
            capture_output=True, encoding="utf-8", timeout=10,
        )
        self.assertEqual((proc.returncode, proc.stdout.strip(), proc.stderr), (0, "{}", ""))

    def test_blocks_addition_modification_rename_and_allows_deletion_and_partial_commit(self):
        # Commit ssh.md before installing hook so we can test modification vs deletion.
        self.write("ssh.md", "legacy")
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

    def test_alternate_git_index_and_zip_archive_checks(self):
        self.env["GIT_INDEX_FILE"] = str(self.root.parent / "alt-index")
        self.git("read-tree", "HEAD")
        self.write("token.json", "{}")
        self.git("add", "token.json")
        self.invoke(sys.executable, "-I", "-B", str(GUARD_SCRIPT), "auto-commit", code=1)
        del self.env["GIT_INDEX_FILE"]

        archive = self.root / "release.zip"
        for entry, expected_code in (
            ("bin/app", 0),
            (".env.example", 0),
            ("PRIVATE.md", 1),
            ("keys/id_rsa", 1),
            ("../escape.txt", 1),
        ):
            with zipfile.ZipFile(archive, "w") as zf:
                zf.writestr(entry, b"payload")
            self.invoke(sys.executable, "-I", "-B", str(GUARD_SCRIPT), "--archive", str(archive), code=expected_code)


if __name__ == "__main__":
    unittest.main()
