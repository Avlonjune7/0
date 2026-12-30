"""Exercise real Git hooks and standalone inspection, without touching the operator's settings."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import zipfile


JUDGE = Path(__file__).resolve().parents[1] / "skills/me-tools/scripts/judge.py"


class DeliveryGateTest(unittest.TestCase):
    def setUp(self):
        home = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(USERPROFILE=str(home), HOME=str(home), PYTHONUTF8="1",
                        GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
        self.state = home / ".local/state/0-delivery"
        self.root = home / "my project"
        self.root.mkdir()
        self.git("init", "-q")
        self.git("config", "user.name", "Example")
        self.git("config", "user.email", "test@example.invalid")
        self.write("engine.py", "LIMIT = 1")
        self.write("README.md", "# Example")
        self.write("verify.py", "from engine import LIMIT\nassert LIMIT > 0")
        self.write(".gitignore", "*.zip\n")
        self.git("add", ".")
        self.git("commit", "-qm", "initial")
        self.head = self.git("rev-parse", "HEAD")

    def write(self, name, content):
        (self.root / name).write_text(content, encoding="utf-8")

    def invoke(self, *args, code=0, data=None):
        result = subprocess.run(args, env=self.env, cwd=self.root, capture_output=True,
                                encoding="utf-8", errors="replace", input=data)
        self.assertEqual(result.returncode, code, (args, result.stdout, result.stderr))
        return result.stdout.strip()

    def git(self, *args, **kwargs):
        return self.invoke("git", *args, **kwargs)

    def cli(self, *args, **kwargs):
        return self.invoke(sys.executable, "-B", JUDGE, *args, **kwargs)

    def commit(self, code=1):
        self.git("commit", "--no-verify", "-qm", "test", code=code)
        if code:
            self.assertEqual(self.git("rev-parse", "HEAD"), self.head)

    def auto(self):
        self.env["GIT_CONFIG_GLOBAL"] = str(self.root.parent / "config")
        self.git("config", "--global", "hook.delivery-judge.command",
                 f'"{Path(sys.executable).as_posix()}" -I -B "{JUDGE.as_posix()}" auto-commit')
        self.git("config", "--global", "hook.delivery-judge.event", "prepare-commit-msg")

    def test_cached_client_hooks_are_inert(self):
        def send(payload):
            result = subprocess.run([sys.executable, "-I", "-B", JUDGE, "hook"], env=self.env,
                                    cwd=self.root.parent, input=json.dumps(payload), capture_output=True,
                                    encoding="utf-8", timeout=10)
            self.assertEqual((result.returncode, result.stdout.strip(), result.stderr), (0, "{}", ""))

        send(dict(hook_event_name="UserPromptSubmit", prompt="$0-review", cwd=str(self.root), session_id="test"))
        self.assertFalse((self.root.parent / ".local/state/0-delivery").exists())
        send(dict(hook_event_name="PreToolUse", tool_name="exec_command", cwd=str(self.root), session_id="test"))
        send(dict(hook_event_name="Stop", cwd=str(self.root), session_id="test"))
        send(dict(hookEventName="Stop", cwd=str(self.root), conversationId="test"))
        self.cli("hook", "unexpected", code=2)
        self.assertFalse(self.state.exists())

    def test_removed_task_commands_have_no_side_effects(self):
        self.auto()
        for command in ("begin", "check", "finish", "enable", "keep", "baseline", "status", "cancel", "disable"):
            self.cli(command, code=2)
        self.cli("scan", code=1)
        self.cli("scan", "me-ui", "--against-head", code=1)
        self.assertFalse((self.root / ".git/hooks/prepare-commit-msg").exists())
        self.assertFalse(self.state.exists())

    def test_stale_state_and_failed_scan_cannot_block_normal_commit_or_run_code(self):
        self.auto()
        folder = self.state / hashlib.sha256(os.fsencode(os.path.normcase(self.root))).hexdigest()
        (folder / "busy").mkdir(parents=True)
        for name in ("task.json", "policy.json"):
            (folder / name).write_text("stale")
        self.write("verify.py", "open('ran.zip', 'w').close()")
        self.write("README.md", "[bad](missing.md)")
        self.cli("scan", "me-docs", code=1)
        self.git("add", ".")
        self.commit(0)
        self.assertFalse((self.root / "ran.zip").exists())
        self.assertTrue((folder / "busy").is_dir())
        for name in ("task.json", "policy.json"):
            self.assertEqual((folder / name).read_text(), "stale")

    def test_only_commit_preserves_unrelated_staging_and_worktree(self):
        self.auto()
        self.write("README.md", "staged")
        self.git("add", "README.md")
        self.write("README.md", "newer")
        original = self.git("ls-files", "--stage", "README.md")
        self.write("engine.py", "LIMIT = 2")
        self.git("--literal-pathspecs", "commit", "--only", "-qm", "right", "--", "engine.py")
        self.assertEqual(self.git("diff", "--name-only", self.head, "HEAD"), "engine.py")
        self.assertEqual(self.git("ls-files", "--stage", "README.md"), original)
        self.assertEqual((self.root / "README.md").read_text(), "newer")
        self.assertFalse(self.state.exists())

    def test_minimal_install_never_imports_a_scanner(self):
        self.env["GIT_CONFIG_GLOBAL"] = str(self.root.parent / "config")
        scripts = self.root.parent / ".agents/skills/me-tools/scripts"
        (scripts / "delivery").mkdir(parents=True)
        shutil.copyfile(JUDGE, scripts / "judge.py")
        shutil.copyfile(JUDGE.parent / "delivery/privacy.py", scripts / "delivery/privacy.py")
        manage = JUDGE.parents[3] / "scripts/delivery_hooks.py"
        for action in ("--install", "--check"):
            self.invoke(sys.executable, "-B", manage, action)
        self.write("engine.py", "LIMIT = 3")
        self.git("add", "engine.py")
        self.commit(0)
        self.head = self.git("rev-parse", "HEAD")
        self.write(".env", "fixture")
        self.git("add", ".env")
        self.commit()
        self.invoke(sys.executable, "-B", manage, "--remove")
        self.assertFalse(self.state.exists())

    def test_deletion_allowed_modification_and_rename_to_private_blocked(self):
        self.write("ssh.md", "fixture")
        self.git("add", "ssh.md")
        self.commit(0)
        self.head = self.git("rev-parse", "HEAD")
        self.auto()
        self.write("ssh.md", "changed")
        self.git("add", "ssh.md")
        self.commit()
        self.git("rm", "-f", "ssh.md")
        self.commit(0)
        self.head = self.git("rev-parse", "HEAD")
        self.git("mv", "engine.py", ".env.local")
        self.commit()
        self.git("mv", ".env.local", ".env.example")
        self.commit(0)
        self.assertFalse(self.state.exists())

    def test_alternate_index_and_old_repository_hook_still_check_privacy(self):
        self.auto()
        self.env["GIT_INDEX_FILE"] = str(self.root.parent / "alternate")
        self.git("read-tree", "HEAD")
        self.write("credential.json", "fixture")
        self.git("add", "credential.json")
        self.commit()
        self.cli("commit", code=1)
        del self.env["GIT_INDEX_FILE"]
        self.cli("commit")
        self.assertEqual(self.git("diff", "--cached", "--name-only"), "")

    def test_hook_and_zip_share_backup_and_docker_credential_rules(self):
        self.auto()
        (self.root / ".docker").mkdir()
        for name in ("ssh.md.bak", ".docker/config.json.old", ".npmrc.~1~", "config.json.old", ".env.template"):
            blocked = name not in ("config.json.old", ".env.template")
            with self.subTest(name=name):
                self.write(name, "fixture")
                self.git("add", "-f", name)
                self.commit(int(blocked))
                if blocked:
                    self.git("rm", "--cached", "-f", "--", name)
                else:
                    self.head = self.git("rev-parse", "HEAD")
                with zipfile.ZipFile(self.root / "test.zip", "w") as archive:
                    archive.writestr(name, "fixture")
                self.cli("scan", "--archive", "test.zip", code=int(blocked))

    def test_ignored_anchor_target_needs_review_not_an_extra_read(self):
        self.write(".gitignore", "notes.md\n")
        self.write("README.md", "[draft](notes.md#ok)")
        self.write("notes.md", "# OK")
        report = json.loads(self.cli("scan", "me-docs", code=2))
        self.assertIn("outside the scanned Markdown inputs", str(report["review"]))
        self.git("add", "-f", "notes.md")
        self.cli("scan", "me-docs")

    def test_no_git_requires_an_explicit_list_and_never_falls_back_on_git_errors(self):
        self.cli("scan", "me-docs", "--file", "README.md", code=1)
        self.root = self.root.parent / "plain"
        self.root.mkdir()
        self.write("README.md", "[link](index.md#ok)")
        self.write("index.md", "# OK")
        self.write("unlisted.md", "[missing](missing.md)")
        self.write("ssh.md.bak", "fixture")
        (self.root / "sub").mkdir()
        self.write("sub/.git", "invalid")
        self.write("sub/note.md", "# Nested")
        args = ("scan", "me-docs", "--file", "README.md", "--file", "index.md")
        self.cli("scan", "me-docs", code=1)
        result = json.loads(self.cli(*args))
        self.assertEqual(result["listed_files"], ["README.md", "index.md"])
        self.assertEqual(result["result"], "READY")
        self.cli(*args, "--against-head", code=1)
        self.cli("scan", "me-docs", "--file", "README.md", code=2)
        for path in ("../my project/engine.py", self.root / "README.md", "missing.md", "sub", "sub/note.md",
                     "ssh.md.bak", "README.md:stream"):
            with self.subTest(path=path):
                self.cli(*args, "--file", path, code=1)
        with zipfile.ZipFile(self.root / "dist.zip", "w") as archive:
            archive.writestr("app", b"fixture")
        self.cli("scan", "--archive", "dist.zip")
        self.write(".git", "gitdir: missing")
        self.cli(*args, code=1)
        self.cli("scan", "--archive", "dist.zip", code=1)

    def test_private_paths_blocked_without_a_task_and_partial_commit_uses_real_index(self):
        self.auto()
        self.write("PRIVATE.md", "fixture")
        self.write("engine.py", "LIMIT = 3")
        self.git("add", ".")
        self.commit()
        self.git("commit", "--only", "-qm", "public", "--", "engine.py")
        self.assertEqual(self.git("diff", "--cached", "--name-only"), "PRIVATE.md")
        self.assertEqual(self.git("diff", "--name-only", self.head, "HEAD"), "engine.py")
        self.git("commit", "--only", "-qm", "private", "--", "PRIVATE.md", code=1)

    def test_standalone_scan_does_not_create_state_or_run_commands(self):
        self.auto()
        self.write("verify.py", "open('ran.zip','w').close()")
        self.write("draft.md", "[bad](missing.md)")
        self.assertIn("draft.md", self.cli("scan", "me-docs", code=1))
        self.write("draft.md", "# Doc")
        report = json.loads(self.cli("scan", "me-docs"))
        self.assertEqual(report["result"], "READY")
        self.assertNotIn("next", report)
        self.assertIn("source", json.loads(self.cli("scan", "0-optimize"))["metrics"])
        self.cli("scan", "0-review", code=1)
        self.assertFalse((self.root / "ran.zip").exists())
        self.assertFalse((self.root.parent / ".local/state/0-delivery").exists())
        self.git("add", ".")
        self.commit(0)

    def test_standalone_zip_and_combined_scan(self):
        for member, code in (("app", 0), (".env.example", 0), ("private.md", 1), ("keys/server.pem", 1)):
            with zipfile.ZipFile(self.root / "dist.zip", "w") as archive:
                archive.writestr(member, b"app")
            self.cli("scan", "--archive", "dist.zip", code=code)
        self.cli("scan", "--archive", "../dist.zip", code=1)
        self.cli("scan", "me-docs", "--archive", "dist.zip", code=1)
        self.assertFalse(self.state.exists())

    def test_against_head_reports_stale_options_and_deleted_documentation(self):
        self.write("cli.py", 'option = "--out"')
        self.write("README.md", "run --out")
        self.write("legacy.md", "Before")
        self.git("add", ".")
        self.commit(0)
        self.write("cli.py", 'option = "--dest"')
        self.write("legacy.md", "")
        report = json.loads(self.cli("scan", "me-docs", "--against-head", code=2))
        self.assertIn("--out", str(report["review"]))
        self.assertIn("legacy.md", str(report["review"]))
        self.write("README.md", "run --dest")
        self.write("legacy.md", "After")
        self.cli("scan", "me-docs", "--against-head")
        self.assertFalse(self.state.exists())

    def test_source_regressions_and_restoration(self):
        self.write("test_api.py", "def test_api(): assert get_result() == 1")
        self.git("add", ".")
        self.commit(0)
        self.write("test_api.py", "def test_api(): pass")
        self.write("engine.py", "def work():\n    return 1\n    print(2)")
        report = json.loads(self.cli("scan", "0-optimize", "--against-head", code=1))
        self.assertIn("test_api.py", str(report["fail"]))
        self.assertIn("engine.py", str(report["fail"]))
        self.write("test_api.py", "def test_api(): assert get_result() == 2")
        self.write("engine.py", "def work(): return 1")
        self.cli("scan", "0-optimize", "me-docs", "--against-head")
        self.assertFalse(self.state.exists())

    def test_design_token_detection(self):
        self.write("App.tsx", "export const App = () => <div />")
        self.write("DESIGN.md", "# Empty")
        self.assertIn("Token", self.cli("scan", "me-ui", code=2))
        template = JUDGE.parents[2] / "me-ui/assets/design-template.md"
        self.write("DESIGN.md", template.read_text(encoding="utf-8"))
        self.cli("scan", "me-ui")
        self.assertFalse(self.state.exists())

    def test_design_lint_reports_each_app_and_ignores_project_executables(self):
        template = (JUDGE.parents[2] / "me-ui/assets/design-template.md").read_text(encoding="utf-8")
        app = "web/管理 & %TEMP%"
        (self.root / app).mkdir(parents=True)
        (self.root / "web/front").mkdir()
        self.write("App.tsx", "export const App = () => <div />")
        self.write("DESIGN.md", template)
        self.write(f"{app}/DESIGN.md", "# Empty")
        self.write("web/front/DESIGN.md", '---\nname: Front\ncolors:\n  primary: xx\n---\n')
        self.write(f"{app}/designmd.cmd", "@echo hijacked > ran.zip\nexit /b 1")
        self.write(f"{app}/node.cmd", "@echo hijacked > ran.zip\nexit /b 1")
        self.env["PATH"] = str(self.root / app) + os.pathsep + self.env["PATH"]
        report = json.loads(self.cli("scan", "me-ui", code=1))
        self.assertEqual(report["fail"], ["web/front/DESIGN.md lint 失败"])
        self.assertIn(f"{app}/DESIGN.md lint 有警告", report["review"])
        self.assertIn(f"{app}/DESIGN.md 未确认识别到设计 Token", report["review"])
        self.write(f"{app}/DESIGN.md", template)
        self.write("web/front/DESIGN.md", template)
        self.cli("scan", "me-ui")
        self.assertFalse(list(self.root.rglob("ran.zip")))

    def test_plain_design_scan_only_lints_the_listed_app(self):
        self.root = self.root.parent / "apps"
        (self.root / "web").mkdir(parents=True)
        self.write("DESIGN.md", "# Empty")
        self.write("web/App.tsx", "export const App = () => <div />")
        template = JUDGE.parents[2] / "me-ui/assets/design-template.md"
        self.write("web/DESIGN.md", template.read_text(encoding="utf-8"))
        args = ("scan", "me-ui", "--file", "web/App.tsx", "--file", "web/DESIGN.md")
        self.cli(*args)
        report = json.loads(self.cli(*args, "--file", "DESIGN.md", code=2))
        self.assertIn("DESIGN.md 未确认识别到设计 Token", report["review"])
