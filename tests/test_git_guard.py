import importlib.util
import io
import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

GUARD = Path(__file__).resolve().parents[1] / "hooks" / "git_guard.py"
_spec = importlib.util.spec_from_file_location("git_guard", GUARD)
guard = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(guard)


def command_payload(command: str, agy: bool) -> str:
    payload = {"toolCall": {"name": "run_command", "args": {"CommandLine": command}}} if agy else {"tool_name": "Bash", "tool_input": {"command": command}}
    return json.dumps(payload)


def run(command: str, agy: bool = False) -> str:
    return run_payload(command_payload(command, agy), agy)


def run_payload(payload: str, agy: bool = False) -> str:
    argv = [str(GUARD)] + (["--agy"] if agy else [])
    with io.TextIOWrapper(io.BytesIO(payload.encode())) as stdin, \
            patch.object(sys, "argv", argv), patch.object(sys, "stdin", stdin), \
            patch.object(sys, "stdout", new_callable=io.StringIO) as stdout:
        if guard.main() != 0:
            raise AssertionError("Git guard returned a nonzero exit code")
        return stdout.getvalue()


class GitGuardTest(unittest.TestCase):
    blocked = [
        "git add -A",
        "git add .",
        "git add -- ././",
        "git add -- .//",
        "git add -- ':(top,literal).//'",
        "git add --all",
        "git add -vu",
        "git add -A -- $path",
        'git add -A -- "$path"',
        r'git add -A -- "skills\$path"',
        "git add -- ':(glob)**'",
        "git add -- ':(top).'",
        "git -C D:/repo add -A",
        "git status; git add .",
        'cmd /c "git add ."',
        "git commit -am wip",
        "git push --force origin main",
        "git push --force-with-lease origin main",
        "git push -f",
        "git push origin +main",
        "git push origin :topic",
        "git push origin main :refs/heads/topic",
        "git push origin --delete topic",
        "git push -d origin topic",
        "git push -o skip origin :topic",
        "git branch -D topic",
        "git branch --delete --force topic",
        "git stash clear",
        "git reset --hard HEAD~1",
        "git clean -fd",
        "git checkout -- .",
        "git checkout -f",
        "git checkout --force main",
        "git switch -f main",
        "git switch --discard-changes main",
        "git restore .",
        "git restore --staged --worktree .",
        "git restore --staged -W -- .//",
        "git restore -SW .",
        "git restore -sRELEASE .",
        "git restore --staged --no-staged .",
        "git restore --worktree --staged -- $path",
        "git restore -- ':(glob)**'",
        "git checkout -- $path",
        'git checkout "$revision" -- "$path"',
        'git restore --source "$revision" -- "$path"',
        "rm -rf /",
        "rm -rf ~",
        "rm -rf ~/",
        "rm -rf .git",
        "rm -rf -- './.git/'",
        r"Remove-Item -Recurse -Force .\.git",
        r"Remove-Item -LiteralPath 'D:\my repo\.git' -Force -Recurse",
        r"Remove-Item -LiteralPath .\repo\.GIT\ -Recurse -Force",
        r"Remove-Item -LiteralPath 'D:\repo\.git', 'D:\repo\build' -Recurse -Force",
        r"Remove-Item -Recurse -Force .\build,.\repo\.git",
        r"rm -LiteralPath '.\repo\.git','.\build' -Recurse -Force",
        "rm -rf /tmp/repo/.git/",
        "rm -rf -- ../repo/.git",
        "Remove-Item -Recurse -Force C:\\",
        "Remove-Item $env:USERPROFILE -Recurse",
        "rd /s /q D:\\",
        "format D:",
        "reg delete HKLM\\Software\\Test",
        'rm -rf "/"',
        'Remove-Item -Recurse -Force "C:\\"',
        'cmd /c "rm -rf /"',
        'cmd /c "format D:"',
        "sudo rm -rf /",
    ]
    allowed = [
        "git add src/a.py tests/test_a.py",
        "git add .gitignore",
        "git add -A -- skills/me-tools",
        "git add -- ':(glob)skills/**'",
        "git add -A -- 'skills/$name.txt'",
        'git add -A -- "skills/`$name.txt"',
        'git commit -m "fix add . handling"',
        "git commit --amend --no-edit",
        "git push -u origin main",
        "git push origin HEAD:refs/heads/topic",
        "git push origin :",
        "git push -o --delete origin main",
        "git push --push-option :topic origin main",
        "git push -odeploy origin main",
        "git branch -d merged",
        "git stash push -m clear",
        "git switch -c topic",
        "git switch -cfeature",
        "git checkout -bfeature",
        "git checkout -- -f",
        "git reset --soft HEAD~1",
        "git restore --staged .",
        "git restore -S .",
        "git restore --staged --worktree -- src/app.py",
        "git add -- ./src//",
        'git checkout -b "$branch"',
        'git checkout "$revision" -- src/app.py',
        'git restore --source "$revision" -- src/app.py',
        'git restore -s "$revision" src/app.py',
        "git status 2>&1",
        "Remove-Item -Recurse -Force ./dist",
        "rm -rf node_modules",
        "rm -rf ~/build",
        "rm -rf .github",
        "rm -rf .gitignore",
        r"Remove-Item -LiteralPath 'D:\my repo\.github' -Recurse -Force",
        r"Remove-Item -LiteralPath 'D:\repo\.git,notes' -Recurse -Force",
        "rm -rf /tmp/repo/.gitignore",
        "rm -rf nested/old.git",
        'rm -- "old .git notes.txt"',
        'rm -- "old .git"',
        'echo "rm -rf .git"',
        "npm test",
        'rg "rm -rf /" hooks/',
        'git commit -m "avoid rm -rf / and format D:"',
        'echo "reg delete HKLM\\Software\\Test"',
    ]

    def test_cli_matches_in_process_decisions(self):
        for agy in (False, True):
            argv = [sys.executable, "-B", str(GUARD)] + (["--agy"] if agy else [])
            for command in ("git status", "git add ."):
                with self.subTest(agy=agy, command=command):
                    result = subprocess.run(argv, input=command_payload(command, agy), capture_output=True,
                                            text=True, encoding="utf-8", check=True)
                    self.assertEqual(result.stdout, run(command, agy))

    def test_blocked_codex(self):
        for cmd in self.blocked:
            with self.subTest(cmd=cmd):
                out = json.loads(run(cmd))
                self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_blocked_agy(self):
        for cmd in self.blocked:
            with self.subTest(cmd=cmd):
                self.assertEqual(json.loads(run(cmd, agy=True))["decision"], "deny")

    def test_allowed_produces_no_decision(self):
        for cmd in self.allowed:
            with self.subTest(cmd=cmd):
                self.assertEqual(run(cmd), "")
                self.assertEqual(run(cmd, agy=True), "")

    def test_parser_failure_returns_explicit_deny_without_payload(self):
        with patch.object(guard, "check_payload", side_effect=RuntimeError("private-value")):
            for agy in (False, True):
                reply = run("git status", agy)
                self.assertNotIn("private-value", reply)
                data = json.loads(reply)
                decision = data["decision"] if agy else data["hookSpecificOutput"]["permissionDecision"]
                self.assertEqual(decision, "deny")

    def test_invalid_payload_is_denied_on_both_clients(self):
        for payload in ("{", "[]", "{}", '{"tool_input": {"command": 7}}', '{"tool_input": {"command": ["  ", "arg"]}}'):
            with self.subTest(payload=payload):
                out = json.loads(run_payload(payload))
                self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")
                self.assertEqual(json.loads(run_payload(payload, agy=True))["decision"], "deny")

    def test_code_mode_and_argv_payloads(self):
        code = {"tool_name": "code_mode_exec", "tool_input": {"code": 'await tools.exec_command({cmd:"git status"});'}}
        argv = {"tool_name": "Bash", "tool_input": {"command": ["git", "add", "--", "a file.txt"]}}
        for payload in (code, argv):
            with self.subTest(payload=payload):
                self.assertEqual(run_payload(json.dumps(payload)), "")

    def test_shell_code_field_still_checks_plain_commands(self):
        payload = {"tool_name": "shell", "tool_input": {"code": "git stash clear"}}
        self.assertEqual(run_payload(json.dumps(payload)), run("git stash clear"))

    def test_shell_command_in_argv_keeps_its_git_decision(self):
        for command in ("git status; git add -A -- skills/me-tools", "git status; git add -A"):
            with self.subTest(command=command):
                payload = {"tool_name": "Bash", "tool_input": {"command": ["pwsh", "-Command", command]}}
                self.assertEqual(run_payload(json.dumps(payload)), run(command))

    def test_code_mode_checks_each_literal_shell_command(self):
        for code, command in (
            ('await tools.exec_command({cmd:"git restore -SW ."});', "git restore -SW ."),
            (r'await tools.exec_command({cmd: ("git stash \u{63}lear")})', "git stash clear"),
            ("await tools.exec_command({workdir: 'a', cmd: 'git branch -D topic'})", "git branch -D topic"),
            ('await tools.exec_command({cmd:"git status"});\n'
             'await tools.exec_command({"cmd": `git status\ngit stash clear`})', "git stash clear"),
            (r'await tools.exec_command({cmd:"git status\ngit push origin --delete topic"})',
             "git push origin --delete topic"),
            (r'await tools.exec_command({cmd:"Remove-Item -LiteralPath \"D:\\my repo\\.git\" -Force -Recurse"})',
             r'Remove-Item -LiteralPath "D:\my repo\.git" -Force -Recurse'),
            (r'await tools.exec_command({cmd: String.raw`Remove-Item -Recurse .\repo\.git`})',
             r'Remove-Item -Recurse .\repo\.git'),
        ):
            with self.subTest(code=code):
                payload = {"tool_name": "code_mode_exec", "tool_input": {"code": code}}
                expected = run(command)
                self.assertTrue(expected)
                self.assertEqual(run_payload(json.dumps(payload)), expected)

    def test_code_mode_ignores_examples_and_allows_scoped_commands(self):
        for code in (
            """text('tools.exec_command({cmd:"git stash clear"})')""",
            '// tools.exec_command({cmd:"git add ."})\nawait tools.exec_command({cmd:"git status"})',
            'const example = {cmd:"git branch -D topic"}',
            'const example = /tools.exec_command({cmd:"git stash clear"})/',
            'await tools.exec_command({cmd:"git restore --staged ."});',
            """await tools.exec_command({cmd: 'git commit -m "avoid git stash clear"'})""",
        ):
            with self.subTest(code=code):
                payload = {"tool_name": "code_mode_exec", "tool_input": {"code": code}}
                self.assertEqual(run_payload(json.dumps(payload)), "")


if __name__ == "__main__":
    unittest.main()
