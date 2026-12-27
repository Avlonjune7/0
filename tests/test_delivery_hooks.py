"""Real Git commits and isolated client configuration, without touching user hooks."""
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/delivery_hooks.py"


class DeliveryHooksTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory(prefix="hook home ")
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.global_file = self.home / ".gitconfig"
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(HOME=tmp.name, USERPROFILE=tmp.name, GIT_CONFIG_NOSYSTEM="1",
                        GIT_CONFIG_GLOBAL=str(self.global_file), PYTHONUTF8="1")
        self.clients = [self.home / ".codex", self.home / ".gemini/config"]
        for client in [*self.clients, self.home / ".agents"]:
            scripts = client / "skills/me-tools/scripts"
            scripts.mkdir(parents=True)
            (scripts / "judge.py").write_text(
                "import sys, pathlib  # check_private_index\n"
                "assert sys.flags.isolated and sys.dont_write_bytecode\n"
                "assert sys.argv[1] == 'auto-commit' and len(sys.argv) >= 3\n"
                "pathlib.Path('invoked').write_text('yes')\n"
                "sys.exit(int(pathlib.Path('deny').exists()))\n", encoding="utf-8")
        self.files = [client / "hooks.json" for client in self.clients]

    def legacy(self, index):
        client = self.clients[index]
        script = runpy.run_path(str(SCRIPT))
        cmd = script["command"](client / "skills/me-tools/scripts/judge.py", "hook")
        return script["legacy_config"](cmd, ("codex", "agy")[index])

    def invoke(self, *args, success=True):
        result = subprocess.run(args, cwd=self.home, env=self.env, capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        return result.stdout

    def hooks(self, *args, **kwargs):
        return self.invoke(sys.executable, "-B", SCRIPT, *args, **kwargs)

    def snapshot(self):
        return [p.read_bytes() if p.exists() else None for p in [*self.files, self.global_file]]

    def test_coexist_commit_and_remove(self):
        personal = [{"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "true"}]}]}},
                    {"personal": {"Stop": [{"type": "command", "command": "true"}]}}]
        for index, path in enumerate(self.files):
            config = self.legacy(index)
            if index == 0:
                config["hooks"]["Stop"].extend(personal[0]["hooks"]["Stop"])
            else:
                config.update(personal[index])
            path.write_text(json.dumps(config))
        self.invoke("git", "init", "-q")
        for name, value in [("core.hooksPath", ".personal"), ("hook.other.event", "prepare-commit-msg"),
                            ("hook.other.command", "touch other-ran")]:
            self.invoke("git", "config", "--global", name, value)
        before = self.snapshot()
        self.hooks()
        self.hooks("--check", success=False)
        self.assertEqual(before, self.snapshot())
        self.hooks("--install")
        self.hooks("--check")
        self.assertEqual([json.loads(p.read_bytes()) for p in self.files], personal)
        installed = self.snapshot()
        self.hooks("--install")
        self.assertEqual(installed, self.snapshot())
        commit = ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                  "commit", "--allow-empty", "-m", "sample"]
        self.invoke(*commit)
        for name in ("invoked", "other-ran"):
            self.assertTrue((self.home / name).is_file())
        (self.home / "deny").touch()
        self.invoke(*commit, "--no-verify", success=False)
        self.hooks("--remove")
        self.assertEqual([json.loads(p.read_bytes()) for p in self.files], personal)
        self.assertEqual(self.invoke("git", "config", "--global", "core.hooksPath").strip(), ".personal")
        self.assertIn("other", self.invoke("git", "hook", "list", "prepare-commit-msg"))
        self.invoke(*commit)
        removed = self.snapshot()
        self.hooks("--remove")
        self.assertEqual(removed, self.snapshot())

    def test_conflicts_rejected_before_changes(self):
        self.invoke("git", "config", "--global", "hook.delivery-judge.command", "personal")
        before = self.snapshot()
        self.hooks("--install", success=False)
        self.assertEqual(before, self.snapshot())
        self.global_file.unlink()
        self.hooks("--install")
        agy = self.files[1]
        agy.write_bytes(json.dumps(self.legacy(1)).encode().replace(b" -B ", b" -X dev -B "))
        before = self.snapshot()
        for action in ("--install", "--remove", "--check"):
            self.hooks(action, success=False)
            self.assertEqual(before, self.snapshot())

    def test_migrate_only_the_known_previous_command(self):
        module = runpy.run_path(str(SCRIPT))
        prefix = module["PREFIX"]
        def registered(suffix):
            return self.invoke("git", "config", "--global", "--get-all", prefix + suffix).strip()
        previous = module["command"](self.clients[0] / "skills/me-tools/scripts/judge.py", "auto-commit")
        current = module["command"](self.home / module["JUDGE"], "auto-commit")
        self.invoke("git", "config", "--global", prefix + "command", previous)
        self.invoke("git", "config", "--global", prefix + "event", module["EVENT"])
        self.hooks("--check", success=False)
        self.assertEqual(registered("command"), previous)
        judge = self.home / module["JUDGE"]
        saved = judge.read_bytes()
        judge.unlink()
        self.hooks("--install", success=False)
        self.assertEqual(registered("command"), previous)
        judge.write_bytes(saved)
        self.hooks("--install")
        self.assertEqual(registered("command"), current)
        self.assertEqual(registered("event"), module["EVENT"])
        self.hooks("--check")
        self.hooks("--install")
        self.assertEqual(registered("command"), current)
        self.invoke("git", "config", "--global", prefix + "command", previous)
        self.hooks("--remove")
        self.invoke("git", "config", "--global", "--get", prefix + "command", success=False)

    def test_failure_rolls_back_and_duplicate_registration_is_rejected(self):
        self.files[0].write_text(json.dumps(self.legacy(0)))
        before = self.snapshot()
        lock = self.global_file.with_suffix(".lock")
        lock.touch()
        self.hooks("--install", success=False)
        self.assertEqual(before, self.snapshot())
        lock.unlink()
        self.hooks("--install")
        path = self.files[0]
        self.assertFalse(path.exists())
        data = self.legacy(0)
        data["hooks"]["Stop"] *= 2
        path.write_text(json.dumps(data))
        before = self.snapshot()
        self.hooks("--install", success=False)
        self.hooks("--remove", success=False)
        self.assertEqual(before, self.snapshot())
