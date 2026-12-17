import io
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import maintain


class MaintainTest(unittest.TestCase):
    def test_preview_distinguishes_drift_from_errors_and_never_writes(self):
        with TemporaryDirectory() as tmp, patch.object(maintain.install, "run_install") as install, \
             patch.object(maintain, "remote_status") as remote, patch.object(maintain, "verify") as verify, \
             patch("sys.stdout", new_callable=io.StringIO) as output, patch("sys.stderr"):
            target = Path(tmp).resolve()
            args = ["--target", str(target), "--skill", "me-tools"]
            self.assertEqual(maintain.main(args), 0)
            self.assertIn("未同步", output.getvalue())
            self.assertEqual(list(target.iterdir()), [])
            self.assertEqual(maintain.main(["--target", str(target / "missing")]), 1)
            remote.assert_not_called()
            verify.assert_not_called()
            install.assert_not_called()
            verify.side_effect = subprocess.CalledProcessError(7, "verify")
            self.assertEqual(maintain.main([*args, "--verify"]), 1)
            verify.assert_called_once()

    def test_remote_comparison_does_not_publish_or_fetch(self):
        with TemporaryDirectory() as tmp, patch("sys.stdout", new_callable=io.StringIO) as output:
            repo = Path(tmp) / "checkout"
            remote = Path(tmp) / "remote.git"
            repo.mkdir()

            def git(*args):
                return subprocess.check_output(["git", "-C", str(repo), *args], stderr=subprocess.PIPE).decode().strip()

            git("init", "-b", "main")
            git("config", "user.name", "Fixture")
            git("config", "user.email", "fixture@example.invalid")
            git("commit", "--allow-empty", "-m", "base")
            base = git("rev-parse", "HEAD")
            git("clone", "--bare", str(repo), str(remote))
            git("remote", "add", "origin", str(remote))
            git("commit", "--allow-empty", "-m", "pending")
            with patch.object(maintain, "ROOT", repo):
                maintain.remote_status()
                self.assertIn(git("rev-parse", "HEAD"), output.getvalue())
                self.assertIn("1 个提交", output.getvalue())
                self.assertFalse((repo / ".git/FETCH_HEAD").exists())
                self.assertEqual(git("-C", str(remote), "rev-parse", "main"), base)
                git("remote", "set-url", "--push", "origin", str(Path(tmp) / "other.git"))
                with self.assertRaises(maintain.sync.SyncError):
                    maintain.remote_status()
