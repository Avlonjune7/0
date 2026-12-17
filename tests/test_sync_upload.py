"""Integration tests for scripts/sync.py."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SYNC_SCRIPT = REPO_ROOT / "scripts" / "sync.py"
CATALOG_PATH = Path("skills/0-learn/scripts/skill_catalog.json")
CATALOG_FILES = (CATALOG_PATH, CATALOG_PATH.with_suffix(".py"))
SKILL_NAMES = json.loads((REPO_ROOT / CATALOG_PATH).read_text(encoding="utf-8"))["skills"]
WORKFLOW_SKILLS = tuple(name for name in SKILL_NAMES if name.startswith("0-"))
PERSONAL_SKILLS = tuple(name for name in SKILL_NAMES if name.startswith("me-"))


def run_git(directory: Path, *args: str) -> str:
    proc = subprocess.run(
        ["git", "-C", str(directory), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    if proc.returncode != 0:
        raise AssertionError(f"git {' '.join(args)} failed: {proc.stderr.strip()}")
    return proc.stdout.strip()


def run_sync(script: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(script), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class SyncUploadTests(unittest.TestCase):
    def setUp(self) -> None:
        self.fixture = Path(tempfile.mkdtemp(prefix="zero-sync-test-"))
        self.addCleanup(shutil.rmtree, self.fixture, True)

        self.source = self.fixture / "installed skills"
        self.checkout = self.fixture / "checkout"
        self.remote = self.fixture / "remote.git"
        self.source.mkdir()
        self.checkout.mkdir()
        self.remote.mkdir()

        script_dir = self.checkout / "scripts"
        script_dir.mkdir()
        self.script = script_dir / "sync.py"
        shutil.copy2(SYNC_SCRIPT, self.script)
        for rel in CATALOG_FILES:
            catalog = self.checkout / rel
            catalog.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(REPO_ROOT / rel, catalog)

        run_git(self.remote, "init", "--bare", "-b", "main")
        run_git(self.checkout, "init", "-b", "main")
        run_git(self.checkout, "config", "user.name", "Sync Test")
        run_git(self.checkout, "config", "user.email", "sync-test@example.invalid")
        run_git(self.checkout, "config", "core.autocrlf", "false")
        run_git(self.checkout, "remote", "add", "origin", str(self.remote))
        (self.checkout / "README.md").write_text("# Fixture", encoding="utf-8")
        run_git(self.checkout, "add", "--", "README.md", "scripts/sync.py", *(rel.as_posix() for rel in CATALOG_FILES))
        run_git(self.checkout, "commit", "-m", "Bootstrap fixture")
        self.initial = run_git(self.checkout, "rev-parse", "HEAD")

        for name in WORKFLOW_SKILLS:
            folder = self.source / name
            (folder / "agents").mkdir(parents=True)
            (folder / "SKILL.md").write_text(
                f"---\nname: {name}\ndescription: Fixture.\n---\n",
                encoding="utf-8",
            )
            (folder / "agents" / "openai.yaml").write_text(
                "policy:\n  allow_implicit_invocation: false\n",
                encoding="utf-8",
            )
        for name in PERSONAL_SKILLS:
            folder = self.source / name
            folder.mkdir(parents=True)
            (folder / "SKILL.md").write_text(
                f"---\nname: {name}\ndescription: Fixture.\n---\n",
                encoding="utf-8",
            )

        (self.source / "me-ui" / "references").mkdir(parents=True)
        self.personal_ref = self.source / "me-ui" / "references" / "components.md"
        self.target_ref = self.checkout / "skills" / "me-ui" / "references" / "components.md"
        self.personal_ref.write_text("Personal UI reference", encoding="utf-8")

        extra_name = "\u6307\u5357 with spaces.md"
        self.source_extra = self.source / "0-optimize" / extra_name
        self.target_extra = self.checkout / "skills" / "0-optimize" / extra_name
        self.source_extra.write_text("Document to remove later", encoding="utf-8")

        cache_dir = self.source / "0-optimize" / "__pycache__"
        cache_dir.mkdir()
        (cache_dir / "helper.pyc").write_text("Generated file", encoding="utf-8")

    def assert_rejected(self, args: list[str], expected_error: str) -> None:
        proc = run_sync(self.script, *args)
        self.assertNotEqual(proc.returncode, 0, f"Expected sync to reject: {expected_error}")
        self.assertIn(expected_error, proc.stderr)

    def assert_catalog_only(self) -> None:
        files = {path.relative_to(self.checkout) for path in (self.checkout / "skills").rglob("*") if path.is_file()}
        self.assertEqual(files, set(CATALOG_FILES))
        for rel in CATALOG_FILES:
            self.assertEqual((self.checkout / rel).read_bytes(), (REPO_ROOT / rel).read_bytes())

    def test_docs_back_sync_keeps_implicit_policy(self) -> None:
        policy = Path("me-docs/agents/openai.yaml")
        source = self.source / policy
        source.parent.mkdir()
        args = ["--skills-root", str(self.source), "--skill", "me-docs"]
        source.write_text("policy:\n  allow_implicit_invocation: false\n", encoding="utf-8")
        self.assert_rejected(args, "me-docs must retain policy.allow_implicit_invocation: true")
        self.assert_catalog_only()
        source.write_text("policy:\n  allow_implicit_invocation: true\n", encoding="utf-8")
        result = run_sync(self.script, *args)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.checkout / "skills" / policy).read_bytes(), source.read_bytes())

    def test_repository_catalog_survives_back_sync(self) -> None:
        installed = [self.source / rel.relative_to("skills") for rel in CATALOG_FILES]
        installed[0].parent.mkdir()
        for path in installed:
            path.write_text("untrusted client content", encoding="utf-8")
        for mode in ("present", "case variant", "missing"):
            with self.subTest(mode=mode):
                if mode == "case variant":
                    installed = [path.rename(path.with_name(path.name.upper())) for path in installed]
                if mode == "missing":
                    for path in installed:
                        path.unlink()
                result = run_sync(self.script, "--skills-root", str(self.source), "--skill", "0-learn")
                self.assertEqual(result.returncode, 0, result.stderr)
                for rel in CATALOG_FILES:
                    self.assertEqual((self.checkout / rel).read_bytes(), (REPO_ROOT / rel).read_bytes())

    def test_full_sync_lifecycle_and_guards(self) -> None:
        index_path = self.checkout / ".git" / "index"
        initial_index_hash = file_sha256(index_path)

        # 1. Preview leaves index, worktree, FETCH_HEAD, and HEAD untouched.
        preview = run_sync(self.script, "--skills-root", str(self.source), "--preview")
        self.assertEqual(preview.returncode, 0, preview.stderr)
        preview_lines = [line for line in preview.stdout.splitlines() if line.strip()]
        self.assertEqual(len(preview_lines), 2 * len(WORKFLOW_SKILLS) + len(PERSONAL_SKILLS) + 2)
        self.assertEqual(file_sha256(index_path), initial_index_hash)
        self.assert_catalog_only()
        self.assertFalse((self.checkout / ".git" / "FETCH_HEAD").exists())
        self.assertEqual(run_git(self.checkout, "rev-parse", "HEAD"), self.initial)

        # An empty remote would implicitly publish the checkout's entire history.
        self.assert_rejected(["--skills-root", str(self.source), "--push"], self.initial)
        self.assertEqual(run_git(self.remote, "for-each-ref"), "")
        self.assert_catalog_only()
        run_git(self.checkout, "push", "origin", "main")
        # 2. Push only the new sync commit, even with configured tag following.
        run_git(self.checkout, "config", "--local", "push.followTags", "true")
        run_git(self.checkout, "tag", "-a", "local-only", "-m", "Keep this tag local")
        first_run = run_sync(
            self.script,
            "--skills-root",
            str(self.source),
            "--push",
            "--message",
            "First skill synchronization",
        )
        self.assertEqual(first_run.returncode, 0, first_run.stderr)
        first = run_git(self.checkout, "rev-parse", "HEAD")
        self.assertNotEqual(first, self.initial)
        self.assertEqual(run_git(self.remote, "rev-parse", "refs/heads/main"), first)
        self.assertEqual(run_git(self.remote, "for-each-ref", "--format=%(refname)"), "refs/heads/main")
        self.assertEqual(run_git(self.checkout, "tag", "--list", "local-only"), "local-only")
        self.assertTrue(self.target_extra.exists())
        self.assertFalse((self.checkout / "skills" / "0-optimize" / "__pycache__").exists())
        self.assertTrue((self.checkout / "skills" / "me-ui" / "SKILL.md").exists())
        self.assertTrue((self.checkout / "skills" / "me-tools" / "SKILL.md").exists())
        self.assertTrue(self.target_ref.exists())

        # 3. Default sync commits updates & deletions without reachable origin.
        source_entry = self.source / "0-build" / "SKILL.md"
        source_entry.write_text(source_entry.read_text(encoding="utf-8") + "\n# A real change\n", encoding="utf-8")
        self.source_extra.unlink()
        self.personal_ref.unlink()
        personal_entry = self.source / "me-tools" / "SKILL.md"
        personal_entry.write_text(
            personal_entry.read_text(encoding="utf-8") + "\n# Updated tool preference\n",
            encoding="utf-8",
        )
        (self.source / "me-tools" / "agents").mkdir(parents=True)
        personal_policy = "policy:\n  allow_implicit_invocation: true\n"
        (self.source / "me-tools" / "agents" / "openai.yaml").write_text(personal_policy, encoding="utf-8")

        run_git(self.checkout, "remote", "set-url", "origin", str(self.fixture / "missing.git"))
        second_run = run_sync(
            self.script,
            "--skills-root",
            str(self.source),
            "--message",
            "Change and delete skill files",
        )
        self.assertEqual(second_run.returncode, 0, second_run.stderr)
        second = run_git(self.checkout, "rev-parse", "HEAD")
        self.assertNotEqual(second, first)
        self.assertFalse(self.target_extra.exists())
        self.assertFalse(self.target_ref.exists())
        self.assertEqual(
            (self.checkout / "skills" / "me-tools" / "SKILL.md").read_text(encoding="utf-8"),
            personal_entry.read_text(encoding="utf-8"),
        )
        self.assertEqual(
            (self.checkout / "skills" / "me-tools" / "agents" / "openai.yaml").read_text(encoding="utf-8"),
            personal_policy,
        )
        self.assertEqual(run_git(self.remote, "rev-parse", "refs/heads/main"), first)

        # 4. Offline commits require separate publication even when no files differ.
        run_git(self.checkout, "remote", "set-url", "origin", str(self.remote))
        self.assert_rejected(["--skills-root", str(self.source), "--push"], second)
        self.assertEqual(run_git(self.remote, "rev-parse", "refs/heads/main"), first)
        run_git(self.checkout, "push", "--no-follow-tags", "origin", "main")
        self.assertEqual(run_git(self.remote, "rev-parse", "refs/heads/main"), second)
        noop_run = run_sync(self.script, "--skills-root", str(self.source))
        self.assertEqual(noop_run.returncode, 0, noop_run.stderr)
        self.assertEqual(run_git(self.checkout, "rev-parse", "HEAD"), second)

        # 5. Workflow policy guards.
        workflow_policy = self.source / "0-build" / "agents" / "openai.yaml"
        saved_policy = workflow_policy.read_text(encoding="utf-8")
        workflow_policy.unlink()
        self.assert_rejected(["--skills-root", str(self.source), "--no-push"], "0-build requires agents/openai.yaml")
        for invalid in (
            personal_policy,
            "policy:\n  nested:\n    allow_implicit_invocation: false\n",
            "policy:\n  example: |\n    allow_implicit_invocation: false\n",
        ):
            workflow_policy.write_text(invalid, encoding="utf-8")
            self.assert_rejected(
                ["--skills-root", str(self.source), "--no-push"],
                "0-build must retain policy.allow_implicit_invocation: false",
            )
        workflow_policy.write_text(saved_policy, encoding="utf-8")

        # 6. Dirty checkout guard preserves untracked work.
        untracked = self.checkout / "other-session.txt"
        untracked.write_text("Untracked work", encoding="utf-8")
        self.assert_rejected(["--skills-root", str(self.source), "--no-push"], "checkout has local changes")
        self.assertEqual(untracked.read_text(encoding="utf-8"), "Untracked work")
        untracked.unlink()

        # 7. Private file guard.
        private_file = self.source / "0-review" / ".env.local"
        private_file.write_text("Fixture only", encoding="utf-8")
        self.assert_rejected(["--skills-root", str(self.source), "--no-push"], "private-looking file")
        private_file.unlink()

        # 8. skip-worktree guard.
        skip_target = self.checkout / "skills" / "0-review" / "SKILL.md"
        saved_skip = skip_target.read_text(encoding="utf-8")
        run_git(self.checkout, "update-index", "--skip-worktree", "--", "skills/0-review/SKILL.md")
        skip_target.write_text("Local skip-worktree edit", encoding="utf-8")
        (self.source / "0-review" / "SKILL.md").write_text(saved_skip + "\n# Source change\n", encoding="utf-8")
        self.assert_rejected(["--skills-root", str(self.source), "--no-push"], "skip-worktree")
        self.assertEqual(skip_target.read_text(encoding="utf-8"), "Local skip-worktree edit")
        run_git(self.checkout, "update-index", "--no-skip-worktree", "--", "skills/0-review/SKILL.md")
        skip_target.write_text(saved_skip, encoding="utf-8")
        (self.source / "0-review" / "SKILL.md").write_text(saved_skip, encoding="utf-8")

        # 9. Nested .gitignore omission guard.
        nested_ignore = self.source / "0-review" / ".gitignore"
        nested_hidden = self.source / "0-review" / "ignored.txt"
        nested_ignore.write_text("ignored.txt\n", encoding="utf-8")
        nested_hidden.write_text("Should not be silently omitted", encoding="utf-8")
        self.assert_rejected(["--skills-root", str(self.source), "--no-push"], "not staged")
        self.assertEqual(run_git(self.checkout, "rev-parse", "HEAD"), second)
        run_git(self.checkout, "reset", "--hard", "HEAD")
        run_git(self.checkout, "clean", "-fd")
        nested_ignore.unlink()
        nested_hidden.unlink()

        # 10. Remote-ahead rejection preserves HEAD and clean worktree.
        other = self.fixture / "other checkout"
        run_git(self.fixture, "clone", "--branch", "main", str(self.remote), str(other))
        run_git(other, "config", "user.name", "Sync Test")
        run_git(other, "config", "user.email", "sync-test@example.invalid")
        (other / "remote-change.md").write_text("Remote work", encoding="utf-8")
        run_git(other, "add", "--", "remote-change.md")
        run_git(other, "commit", "-m", "Advance remote")
        run_git(other, "push", "origin", "main")
        source_entry.write_text(source_entry.read_text(encoding="utf-8") + "\n# Another change\n", encoding="utf-8")
        self.assert_rejected(["--skills-root", str(self.source), "--push"], "origin/main has commits absent")
        self.assertEqual(run_git(self.checkout, "rev-parse", "HEAD"), second)
        self.assertEqual(run_git(self.checkout, "status", "--porcelain"), "")

    def test_push_requires_explicit_flag(self):
        args = ["--skills-root", str(self.source)]
        self.assert_rejected([*args, "--pu"], "unrecognized arguments")
        self.assert_rejected([*args, "--push", "--no-push"], "not allowed")
        self.assert_catalog_only()
        run_git(self.checkout, "remote", "remove", "origin")
        result = run_sync(self.script, *args, "--push", "--preview")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assert_catalog_only()
        for flags in ([], ["--no-push"]):
            result = run_sync(self.script, *args, *flags)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse((self.checkout / ".git" / "FETCH_HEAD").exists())
            self.assertEqual(run_git(self.remote, "for-each-ref"), "")
        self.assertNotEqual(run_git(self.checkout, "rev-parse", "HEAD"), self.initial)

    def test_different_or_multiple_push_targets_block_before_copy(self):
        run_git(self.checkout, "push", "origin", "main")
        other = self.fixture / "other.git"
        run_git(self.fixture, "init", "--bare", "-b", "main", str(other))
        for remote in (other, self.remote):
            run_git(self.checkout, "remote", "set-url", "--add", "--push", "origin", str(remote))
            self.assert_rejected(["--skills-root", str(self.source), "--push"], "one origin push URL")
            self.assert_catalog_only()
            self.assertEqual(run_git(self.checkout, "rev-parse", "HEAD"), self.initial)
            self.assertEqual(run_git(self.remote, "rev-parse", "main"), self.initial)
            self.assertEqual(run_git(other, "for-each-ref"), "")

    def test_unpublished_unrelated_commit_blocks_before_copy(self):
        run_git(self.checkout, "push", "origin", "main")
        (self.checkout / "README.md").write_text("unrelated", encoding="utf-8")
        run_git(self.checkout, "add", "--", "README.md")
        run_git(self.checkout, "commit", "-m", "Unrelated unpublished note")
        head = run_git(self.checkout, "rev-parse", "HEAD")
        self.assert_rejected(["--skills-root", str(self.source), "--push"], "Unrelated unpublished note")
        self.assert_catalog_only()
        self.assertEqual(run_git(self.checkout, "rev-parse", "HEAD"), head)
        self.assertEqual(run_git(self.checkout, "status", "--porcelain"), "")
        self.assertEqual(run_git(self.remote, "rev-parse", "main"), self.initial)


if __name__ == "__main__":
    unittest.main()
