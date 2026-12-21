from functools import partial
import io
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import maintain


class MaintainTest(unittest.TestCase):
    def test_preview_pins_the_same_revision_for_skills_and_global_config(self):
        with patch.object(maintain.deploy, "resolve_revision", return_value="a" * 40) as resolve, \
             patch.object(maintain.deploy, "deploy", return_value=0) as skills, \
             patch.object(maintain.install, "run_install", return_value=0) as config, \
             patch.object(maintain, "git_status"):
            self.assertEqual(maintain.main([]), 0)
            resolve.assert_called_once_with()
            self.assertTrue(skills.call_args.kwargs["check"])
            self.assertEqual(skills.call_args.kwargs["revision"], "a" * 40)
            config.assert_called_once_with(check=True, revision="a" * 40)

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
                with self.assertRaises(maintain.GitError):
                    maintain.remote_status()

    def test_error_messages_identify_stage_and_help_explains_usage(self):
        with TemporaryDirectory() as tmp, patch.object(maintain, "git_status"), \
             patch.object(maintain, "preview") as preview, patch.object(maintain, "verify") as verify, \
             patch.object(maintain, "remote_status") as remote, \
             patch("sys.stderr", new_callable=io.StringIO) as err:
            preview.side_effect = RuntimeError("技能预览失败：请检查目标路径")
            verify.side_effect = subprocess.CalledProcessError(2, ["verify.py"])
            remote.side_effect = maintain.GitError("missing origin")
            self.assertEqual(maintain.main(["--target", tmp, "--verify", "--remote"]), 1)
            text = err.getvalue()
            self.assertIn("ERROR [preview]:", text)
            self.assertIn("ERROR [verify]:", text)
            self.assertIn("python -B scripts/verify.py", text)
            self.assertIn("ERROR [remote]:", text)

        with patch("sys.stdout", new_callable=io.StringIO) as help_out:
            with self.assertRaises(SystemExit) as ctx:
                maintain.main(["--help"])
            self.assertEqual(ctx.exception.code, 0)
            self.assertIn("退出码", help_out.getvalue())
            self.assertIn("scripts/maintain.py --verify --remote", help_out.getvalue())

    def test_malformed_hooks_are_reported_without_writing(self):
        with TemporaryDirectory() as tmp, patch.object(maintain.deploy, "deploy", return_value=0), \
             patch.object(maintain, "git_status"), patch("sys.stdout"), \
             patch("sys.stderr", new_callable=io.StringIO) as err:
            root = Path(tmp)
            hooks = root / "hooks.json"
            hooks.write_text('{"hooks": null}', encoding="utf-8")
            preview = partial(maintain.install.run_install, root, root / "agy", None)
            with patch.object(maintain.install, "run_install", preview):
                self.assertEqual(maintain.main([]), 1)
            self.assertIn("ERROR [preview]", err.getvalue())
            self.assertIn("钩子", err.getvalue())
            self.assertEqual(hooks.read_text(encoding="utf-8"), '{"hooks": null}')
            self.assertEqual(list(root.iterdir()), [hooks])
