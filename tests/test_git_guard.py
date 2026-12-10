import json
import subprocess
import sys
import unittest
from pathlib import Path

GUARD = Path(__file__).resolve().parents[1] / "hooks" / "git_guard.py"


def run(command: str, agy: bool = False) -> str:
    payload = {"toolCall": {"name": "run_command", "args": {"CommandLine": command}}} if agy else {"tool_name": "Bash", "tool_input": {"command": command}}
    return run_payload(json.dumps(payload), agy)


def run_payload(payload: str, agy: bool = False) -> str:
    argv = [sys.executable, str(GUARD)] + (["--agy"] if agy else [])
    return subprocess.run(argv, input=payload, capture_output=True, text=True, encoding="utf-8", check=True).stdout


class GitGuardTest(unittest.TestCase):
    blocked = [
        "git add -A",
        "git add .",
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
        "git reset --hard HEAD~1",
        "git clean -fd",
        "git checkout -- .",
        "git restore .",
        "git restore -- ':(glob)**'",
        "git checkout -- $path",
        'git checkout "$revision" -- "$path"',
        'git restore --source "$revision" -- "$path"',
        "rm -rf /",
        "rm -rf ~",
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
        "git reset --soft HEAD~1",
        "git restore --staged .",
        'git checkout -b "$branch"',
        'git checkout "$revision" -- src/app.py',
        'git restore --source "$revision" -- src/app.py',
        'git restore -s "$revision" src/app.py',
        "git status 2>&1",
        "Remove-Item -Recurse -Force ./dist",
        "rm -rf node_modules",
        "npm test",
        'rg "rm -rf /" hooks/',
        'git commit -m "avoid rm -rf / and format D:"',
        'echo "reg delete HKLM\\Software\\Test"',
    ]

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

    def test_shell_command_in_argv_keeps_its_git_decision(self):
        for command in ("git status; git add -A -- skills/me-tools", "git status; git add -A"):
            with self.subTest(command=command):
                payload = {"tool_name": "Bash", "tool_input": {"command": ["pwsh", "-Command", command]}}
                self.assertEqual(run_payload(json.dumps(payload)), run(command))


if __name__ == "__main__":
    unittest.main()
