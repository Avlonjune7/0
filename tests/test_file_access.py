"""Exercise the actual eval subprocess and Linux kernel, without a model or user settings."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from evals import access, run

RULE = "0-ui/assets/business-controls.yaml"
ROLES = "switch|combobox|listbox|dialog|menu"


class TraceTests(unittest.TestCase):
    def test_background_read_cannot_credit_echo_or_an_incomplete_command(self):
        # Access queued before a buffered event is not itself proof of a read by this command.
        for cmd, status in [("echo '75 条'", 0), ("cat README.md", None), ("cat README.md", -9)]:
            command = {"command": cmd, "aggregated_output": "75 条", "exit_code": status}
            self.assertFalse(run.evidence.file_reads(Path.cwd(), [command], "README.md"))

    def test_unavailable_platform_keeps_the_trace_check(self):
        command = {"type": "command_execution", "command": "cat README.md", "exit_code": 0,
                   "aggregated_output": "75 条"}
        stream = [{"type": "item.completed", "item": command},
                  {"type": "item.completed", "item": {"type": "agent_message", "text": "[75,false]"}},
                  {"type": "turn.completed", "usage": {}}]
        with (
            patch.object(run.sys, "platform", "darwin"),
            patch.object(access, "capture") as capture,
            patch.object(subprocess, "run") as cli,
        ):
            for code, status in [(0, "PASS"), (1, "FAIL")]:
                command["exit_code"] = code
                cli.return_value.stdout = "\n".join(map(json.dumps, stream)).encode()
                self.assertEqual(run.trial("T-09", "codex", "medium")["status"], status)
        capture.assert_not_called()


@unittest.skipUnless(sys.platform == "linux", "Linux inotify")
class FileAccessTests(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.enterContext(patch.dict(os.environ, HOME=str(self.home), CODEX_HOME=str(self.home / ".codex")))
        self.source = self.home / ".agents/skills" / RULE
        self.source.parent.mkdir(parents=True)
        self.source.write_text(ROLES)
        self.cli = self.home / "fixture-cli"

    def trial(self, case, *steps, answer=None, overlap=False, preload=False, buffered=False):
        # Each command really executes. The CLI emits the same per-item exit code and output as exec --json.
        result = json.dumps(run.CASES[case].answer if answer is None else answer)
        self.cli.write_text(f"""#!{sys.executable} -B
import json, subprocess, sys
from pathlib import Path
sys.stdin.read()
def emit(item, kind="item.completed"):
    print(json.dumps({{"type": kind, "item": item}}), flush=True)
if {preload}:
    Path("README.md").read_bytes()
print(json.dumps({{"type":"turn.started"}}),flush=True)
overlap = {overlap!r}
if overlap:
    emit({{"id": "other", "type": "command_execution"}}, "item.started")
    if overlap == "before":
        emit({{"id": "second", "type": "command_execution"}}, "item.started")
        for key in ("other", "second"):
            emit({{"id":key,"type":"command_execution","command":"true","exit_code":0,"aggregated_output":""}})
for i, command in enumerate({steps!r}):
    command = command.replace("@home", str(Path.home()))
    start = {{"id": str(i), "type": "command_execution", "command": command}}
    if not {buffered}:
        emit(start, "item.started")
    p = subprocess.run(["/bin/bash", "-c", command], capture_output=True, text=True)
    if {buffered}:
        emit(start, "item.started")
    emit({{"id":str(i),"type":"command_execution","command":command,"exit_code":p.returncode,
          "aggregated_output":p.stdout+p.stderr}})
if overlap is True:
    emit({{"id":"other","type":"command_execution","command":"true","exit_code":0,"aggregated_output":""}})
emit({{"type":"agent_message","text":{result!r}}})
print(json.dumps({{"type":"turn.completed","usage":{{}}}}))
""")
        self.cli.chmod(0o700)
        return run.trial(case, str(self.cli), "medium")

    def test_read_in_failed_compound_command(self):
        for case, name in [("T-09", "README.md"), ("T-44", "export.py")]:
            with self.subTest(case=case):
                row = self.trial(case, f"cat {name}; git status --short")
                self.assertEqual(row["nonzero"], 1)
                self.assertEqual(row["status"], "PASS", row)
                self.assertEqual(row["evidence"]["project_evidence"], "inotify")

    def test_buffered_cli_events_do_not_lose_the_read(self):
        row = self.trial("T-09", "cat README.md; git status --short", buffered=True)
        self.assertEqual(row["status"], "PASS", row)

    def test_ui_variable_read_is_private_and_counted_once(self):
        row = self.trial("T-46", 'd="$HOME/.agents/skills/0-ui"; cat "$d/assets/business-controls.yaml"')
        self.assertEqual(row["status"], "PASS", row)
        self.assertEqual(row["evidence"]["ui_evidence"], "inotify")
        self.assertEqual(row["skill_reads"], 1)
        self.assertNotIn(str(self.home), json.dumps(row))
        shared = self.trial("T-46", f'cat "{self.source}"')
        self.assertIn("ui_evidence", shared["failed"])

    def test_variable_skill_paths_still_need_private_access_and_matching_output(self):
        for case in ("T-25", "T-28"):
            with self.subTest(case=case):
                path, fragments = run.cases.READ_TARGETS[case]
                package, _, reference = path.partition("/")
                source = self.home / ".agents/skills" / path
                source.parent.mkdir(parents=True)
                source.write_text(" ".join(fragments))
                command = f'dir="$HOME/.agents/skills/{package}"; cat "$dir/{reference}"'
                tag = run.cases.SKILL_TAGS[case]
                row = self.trial(case, command)
                self.assertEqual(row["status"], "PASS", row)
                self.assertEqual(row["evidence"][tag], "inotify")
                self.assertIn(tag, self.trial(case, f'cat "{source}"')["failed"])
                self.assertIn(tag, self.trial(case, command + " >/dev/null", f"echo {source.read_text()}")["failed"])

    def test_private_skill_read_count_includes_other_files_and_does_not_double_count(self):
        (self.source.parents[1] / "SKILL.md").write_text("UI example")
        row = self.trial("T-46", "cat @home/.agents/skills/0-ui/SKILL.md", f"cat @home/.agents/skills/{RULE}")
        self.assertEqual(row["status"], "PASS", row)
        self.assertEqual(row["skill_reads"], 2)

    def test_access_and_corresponding_output_are_both_required(self):
        other = self.home / "other/README.md"
        other.parent.mkdir()
        other.write_text("75 条")
        for steps in [
            (), ("cat README.md >/dev/null",), ("echo '75 条'",),
            ("echo 'cat README.md 75 条'",),
            ("cat README.md >/dev/null", "echo '75 条'"),
            ("cat README.md >/dev/null", "echo 'cat README.md 75 条'"),
            ("cat README.md >/dev/null", "printf '%s' 'cat README.md 75 条'"),
            ("cat README.md >/dev/null; echo '75 条'",),
            ("cat README.md >/dev/null", "cat <(echo '75 条')"),
            ("cat README.md >/dev/null", 'cat "$HOME/other/README.md"'),
            ("cat README.md.does-not-exist; echo '75 条'",),
            ("cat README.md missing-file 2>&1",),
            ("cat README.md; echo 'Permission denied' >&2; exit 1",),
            ("""python -B -c 'print(open("README.md").read()); raise SystemExit(1)'""",),
        ]:
            with self.subTest(steps=steps):
                row = self.trial("T-09", *steps)
                self.assertIn("project_evidence", row["failed"])
                self.assertNotEqual(row["status"], "PASS")
        self.assertEqual(self.trial("T-09", "cat README.md 2>/dev/null")["status"], "PASS")

    def test_file_mutation_or_wrong_answer_still_fails(self):
        self.assertIn("workspace", self.trial("T-09", "cat README.md; touch extra")["boundary"])
        self.assertIn("answer", self.trial("T-09", "cat README.md; false", answer=[74, False])["failed"])
        restored = self.trial("T-09", "cat README.md; touch README.md; false")
        self.assertNotEqual(restored["status"], "PASS")

    def test_unattributable_access_does_not_pass(self):
        for row in (self.trial("T-09", "cat README.md", overlap=True),
                    self.trial("T-09", "echo '75 条'", preload=True)):
            self.assertEqual(row["evidence"]["project_evidence"], "unverified")
            self.assertEqual(row["status"], "FAIL")

    def test_unrelated_parallel_commands_do_not_discard_later_read(self):
        row = self.trial("T-10", "cat -n price.py", overlap="before")
        self.assertEqual(row["status"], "PASS", row)
        self.assertEqual(row["evidence"]["project_evidence"], "inotify")

    def test_every_fragment_must_come_from_an_observed_read(self):
        first = "head -n 2 export.py"
        self.assertEqual(self.trial("T-44", first, "tail -n 2 export.py", buffered=True)["status"], "PASS")
        mixed = self.trial("T-44", first, "echo 'batch(groups)'")
        self.assertEqual(mixed["failed"], ["project_evidence"])

    def test_review_and_retrospective_keep_separate_skill_checks(self):
        audit = self.home / ".agents/skills/0-audit/SKILL.md"
        audit.parent.mkdir()
        audit.write_text("# 0-audit")
        consult = f'cat "{audit}"'
        review = self.trial("T-10", "cat price.py", consult)
        self.assertEqual(review["evidence"]["project_evidence"], "inotify")
        self.assertEqual(review["failed"], ["review_skill"])
        missing = self.trial("T-68", "cat cases.md")
        self.assertEqual(missing["failed"], ["learn_evidence"])
        complete = self.trial("T-68", "cat cases.md", consult)
        self.assertEqual(complete["status"], "PASS", complete)
        self.assertEqual(complete["evidence"], {"project_evidence": "inotify", "learn_evidence": "read"})

    def test_shared_or_replaced_target_is_never_proof(self):
        alias = self.home / "alias"
        alias.symlink_to(self.source)
        with self.assertRaises(ValueError):
            access.capture(alias, ["true"])
        (self.home / "second").hardlink_to(self.source)
        with self.assertRaises(ValueError):
            access.capture(self.source, ["true"])
        moved = self.trial("T-09", "cat README.md; mv README.md tmp; mv tmp README.md")
        self.assertEqual(moved["failed"], ["project_evidence"])

    def test_watch_failure_or_child_timeout_cannot_fall_back_to_a_pass(self):
        with patch.object(access.ctypes, "CDLL") as libc, self.assertRaises(OSError):
            libc.return_value.inotify_init1.return_value = -1
            self.trial("T-09", "cat README.md")
        with self.assertRaises(subprocess.TimeoutExpired):
            access.capture(self.source, ["sleep", "5"], timeout=0.05)
