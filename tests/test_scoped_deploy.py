"""Regression tests for scoped synchronization and physical destination checks."""

import importlib.util
import io
from _winapi import CreateJunction
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "deploy.py"
spec = importlib.util.spec_from_file_location("scoped_deploy", SCRIPT)
deploy_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(deploy_mod)


def make_link(link: Path, target: Path) -> None:
    CreateJunction(str(target), str(link))


class RetirementTests(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(TemporaryDirectory())).resolve()
        repo = root / "repo"
        self.shared, self.client, self.other = [root / name for name in ("shared", "client", "other")]
        self.roots = [self.shared, self.client, self.other]
        for folder in (repo, *self.roots):
            folder.mkdir()

        def git(*args):
            return subprocess.check_output(
                ["git", "-C", str(repo), *args], stderr=subprocess.PIPE, text=True).strip()

        git("init")
        git("config", "user.name", "Fixture")
        git("config", "user.email", "fixture@example.invalid")
        old = repo / "skills/0-old/SKILL.md"
        old.parent.mkdir(parents=True)
        old.write_text("---\nname: 0-old\n---\nold\n", encoding="utf-8")
        (repo / "keep").touch()
        git("add", ".")
        git("commit", "-m", "before")
        self.before = git("rev-parse", "HEAD")
        self.link = self.client / "0-old"
        for folder in (self.shared, self.other):
            dst = folder / "0-old"
            dst.mkdir()
            (dst / old.name).write_bytes(old.read_bytes())
            deploy_mod.save_baseline(deploy_mod.baseline_path(dst), deploy_mod.fingerprint(deploy_mod.local_tree(dst)))
        self.link.symlink_to(self.shared / "0-old", target_is_directory=True)
        self.personal = self.client / "personal"
        self.personal.touch()
        git("rm", "skills/0-old/SKILL.md")
        git("commit", "-m", "retire")
        self.after = git("rev-parse", "HEAD")
        self.enterContext(patch.object(deploy_mod, "REPO_ROOT", repo))
        self.enterContext(patch.object(deploy_mod, "PRIMARY_TARGETS", self.roots))
        self.gate = self.enterContext(patch.object(deploy_mod, "verify_revision"))
        self.out = self.enterContext(patch("sys.stdout", new_callable=io.StringIO))

    def invoke(self, *flags, rev=None):
        args = ["deploy", "--revision", rev or self.after, "--base", self.before, "--retire-skill", "0-old", *flags]
        with patch.object(sys, "argv", args):
            return deploy_mod.main()

    def test_preview_retire_and_repeat_preserve_neighbors(self):
        self.assertEqual(self.invoke("--check", "--verbose"), 1)
        self.assertIn(str(self.link), self.out.getvalue())
        self.gate.assert_not_called()
        self.assertTrue(self.link.is_symlink() and self.link.exists())
        self.assertEqual(self.invoke(), 0)
        self.gate.assert_called_once_with(self.after)
        for root in self.roots:
            self.assertFalse((root / "0-old").exists() or (root / "0-old").is_symlink())
            self.assertFalse((root / ".0-old.sync.sha256").exists())
        self.assertTrue(self.personal.is_file())
        self.assertEqual(self.invoke("--check"), 0)

    def test_conflict_preserves_every_copy_and_link(self):
        self.assertEqual(self.invoke(rev=self.before), 1)
        marker = self.other / ".0-old.sync.sha256"
        stamp = marker.read_bytes()
        marker.unlink()
        self.assertEqual(self.invoke(), 1)
        marker.write_bytes(stamp)
        cache = self.other / "0-old/__pycache__/extra.pyc"
        cache.parent.mkdir()
        cache.write_bytes(b"untracked")
        self.assertEqual(self.invoke(), 1)
        self.assertEqual(cache.read_bytes(), b"untracked")
        cache.unlink()
        edited = self.other / "0-old/SKILL.md"
        edited.write_bytes(b"local changes")
        with patch.object(deploy_mod, "deploy_global", return_value=0) as config:
            self.assertEqual(self.invoke("--global-item", "agents-md"), 1)
            config.assert_called_once()
            self.assertTrue(config.call_args.kwargs["check"])
        self.assertIn("CONFLICT", self.out.getvalue())
        self.assertTrue(self.link.is_symlink() and self.link.exists())
        self.assertTrue((self.shared / ".0-old.sync.sha256").exists())
        self.assertEqual(edited.read_bytes(), b"local changes")

    def test_retirement_rejects_active_skills_and_unselected_link_targets(self):
        self.assertEqual(self.invoke("--retire-skill", "me-tools"), 1)
        self.assertEqual(self.invoke("--target", str(self.client)), 1)
        self.assertTrue(self.link.is_symlink() and self.link.exists())
        self.assertTrue((self.other / "0-old/SKILL.md").exists())

    def test_retirement_restores_copy_edited_after_preflight(self):
        dst = self.other / "0-old"
        rename = Path.rename

        def edit_before_move(path, to):
            if path == dst:
                (dst / "local.txt").write_bytes(b"concurrent")
            return rename(path, to)

        with patch.object(Path, "rename", edit_before_move):
            self.assertEqual(self.invoke("--target", str(self.other)), 1)
        self.assertEqual((dst / "local.txt").read_bytes(), b"concurrent")
        self.assertTrue(deploy_mod.baseline_path(dst).is_file())
        self.assertTrue(self.link.is_symlink() and self.link.exists())


class ScopedDeployTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = Path(self.enterContext(TemporaryDirectory(prefix="scoped-deploy-"))).resolve()
        self.src = self.base / "repository"
        self.first = self.base / "a-client"
        self.second = self.base / "b-client"
        self.first.mkdir()
        self.second.mkdir()
        self.write(self.src / "me-tools/SKILL.md", "---\nname: me-tools\n---\nnew\n")
        self.write(self.src / "me-tools/references/example.md", "source")
        self.write(self.first / "me-tools/SKILL.md", "first old")
        self.enterContext(patch.object(deploy_mod, "REPO_SKILLS", self.src))
        self.snapshot = self.enterContext(patch.object(
            deploy_mod, "snapshot",
            side_effect=lambda names, revision="HEAD": {n: deploy_mod.local_tree(self.src / n) for n in names}))
        self.marker = self.first / ".me-tools.sync.sha256"
        self.write(self.marker, deploy_mod.fingerprint(deploy_mod.local_tree(self.first / "me-tools")))
        self.out = self.enterContext(patch("sys.stdout", new_callable=io.StringIO))

    def write(self, path: Path, data: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data, encoding="utf-8")

    def test_preview_reports_summary_and_scoped_cli_preserves_neighbors(self) -> None:
        other = self.first / "personal/SKILL.md"
        untouched = self.first / "me-ui/SKILL.md"
        self.write(other, "local")
        self.write(untouched, "local")
        self.assertEqual(deploy_mod.deploy([self.first], check=True, skills=["me-tools"]), 1)
        self.assertIn("2 change(s) (+1 ~1 -0)", self.out.getvalue())
        self.assertNotIn("example.md", self.out.getvalue())
        self.assertEqual((self.first / "me-tools/SKILL.md").read_text(encoding="utf-8"), "first old")
        self.assertEqual(deploy_mod.deploy([self.first], check=True, skills=["me-tools"], verbose=True), 1)
        self.assertIn("+ references/example.md", self.out.getvalue())
        self.write(self.src / "0-learn/SKILL.md", "---\nname: 0-learn\n---\nnew\n")
        argv = ["deploy", "--skill", "me-tools", "--skill", "0-learn", "--skill", "me-tools",
                "--target", str(self.first), "--revision", deploy_mod.resolve_revision()]
        with patch.object(sys, "argv", argv), patch.object(deploy_mod, "deploy_global") as global_install, \
             patch.object(deploy_mod, "verify_revision"):
            self.assertEqual(deploy_mod.main(), 0)
            global_install.assert_not_called()
        self.assertEqual(untouched.read_text(encoding="utf-8"), "local")
        self.assertEqual(other.read_text(encoding="utf-8"), "local")
        self.assertEqual(deploy_mod.deploy([self.first], check=True, skills=["me-tools", "0-learn"]), 0)

    def configure_shared_clients(self):
        self.enterContext(patch.object(deploy_mod, "PRIMARY_TARGETS", [self.first, self.second]))
        self.enterContext(patch.object(deploy_mod, "CC_SKILLS", self.first))
        self.enterContext(patch.object(deploy_mod, "CODEX_SKILLS", self.second))

    def test_default_install_links_only_missing_codex_skill(self) -> None:
        self.configure_shared_clients()
        real = self.first / "me-tools"
        alias = self.second / "me-tools"
        self.assertEqual(deploy_mod.deploy([self.first], skills=["me-tools"]), 0)
        self.assertEqual(deploy_mod.deploy(check=True, skills=["me-tools"]), 1)
        self.assertIn(f"link to {real}", self.out.getvalue())
        self.assertFalse(alias.exists())
        self.assertEqual(deploy_mod.deploy(skills=["me-tools"]), 0)
        self.assertTrue(alias.is_symlink() and alias.samefile(real))
        self.assertFalse(deploy_mod.baseline_path(alias).exists())
        self.assertEqual(deploy_mod.deploy(check=True, skills=["me-tools"]), 0)

    def test_existing_copy_or_baseline_is_not_converted_to_link(self) -> None:
        self.configure_shared_clients()
        alias = self.second / "me-tools"
        self.assertEqual(deploy_mod.deploy([self.first, self.second], skills=["me-tools"]), 0)
        self.assertEqual(deploy_mod.deploy(skills=["me-tools"]), 0)
        self.assertFalse(deploy_mod.is_reparse_or_link(alias))
        alias.rename(self.second / "moved")
        self.assertEqual(deploy_mod.deploy(skills=["me-tools"]), 1)
        self.assertFalse(alias.exists())

    def test_scoped_default_install_follows_unselected_independent_copy(self) -> None:
        self.configure_shared_clients()
        personal = self.second / "me-ui/SKILL.md"
        self.write(personal, "local edit")
        self.assertEqual(deploy_mod.deploy(skills=["me-tools"]), 0)
        installed = self.second / "me-tools"
        self.assertFalse(deploy_mod.is_reparse_or_link(installed))
        self.assertTrue((installed / "SKILL.md").is_file())
        self.assertEqual(personal.read_text(), "local edit")

    def test_mixed_layout_blocks_preview_and_write_before_updating_shared_copy(self) -> None:
        self.configure_shared_clients()
        personal = self.second / "me-ui/SKILL.md"
        self.write(personal, "local edit")
        alias = self.second / "me-tools"
        real = self.first / "me-tools"
        make_link(alias, real)
        for check in (True, False):
            self.assertEqual(deploy_mod.deploy(check=check, skills=["me-tools"], pending_ok=True), 1)
            self.assertIn("mixed physical skill roots", self.out.getvalue())
            self.assertEqual((real / "SKILL.md").read_text(), "first old")
            self.assertTrue(alias.samefile(real))
            self.assertEqual(personal.read_text(), "local edit")

    def test_explicit_copy_cannot_split_existing_shared_layout(self) -> None:
        self.configure_shared_clients()
        self.write(self.first / "me-ui/SKILL.md", "installed")
        make_link(self.second / "me-ui", self.first / "me-ui")
        self.assertEqual(deploy_mod.deploy([self.first, self.second], skills=["me-tools"]), 1)
        self.assertFalse((self.second / "me-tools").exists())
        self.assertEqual((self.first / "me-tools/SKILL.md").read_text(), "first old")
        self.assertEqual(deploy_mod.deploy(skills=["me-tools"]), 0)
        self.assertTrue((self.second / "me-tools").samefile(self.first / "me-tools"))

    def test_conflicting_shared_skill_is_not_linked(self) -> None:
        self.configure_shared_clients()
        self.write(self.first / "me-tools/SKILL.md", "local edit")
        self.assertEqual(deploy_mod.deploy(skills=["me-tools"]), 1)
        self.assertFalse((self.second / "me-tools").exists())

    def test_same_skill_junction_is_kept_and_written_once(self) -> None:
        alias = self.second / "me-tools"
        real = self.first / "me-tools"
        make_link(alias, real)
        self.assertEqual(deploy_mod.deploy([self.second], skills=["me-tools"]), 1)
        self.assertEqual((real / "SKILL.md").read_text(encoding="utf-8"), "first old")
        with patch.object(deploy_mod, "safe_replace_dir", wraps=deploy_mod.safe_replace_dir) as swap:
            self.assertEqual(deploy_mod.deploy([self.second, self.first], skills=["me-tools"]), 0)
            swap.assert_called_once()
            self.assertEqual(swap.call_args.args[1], real)
        self.assertTrue(deploy_mod.is_reparse_or_link(alias))
        self.assertTrue(alias.samefile(real))
        self.assertIn("shares", self.out.getvalue())
        self.assertEqual(deploy_mod.deploy([self.second, self.first], skills=["me-tools"], check=True), 0)

    def test_global_only_runs_pinned_selection_without_touching_skills(self):
        argv = ["deploy", "--global-only", "--global-item", "agents-md", "--revision", "a" * 40]
        with patch.object(sys, "argv", argv), patch.object(deploy_mod, "resolve_revision", return_value="a" * 40), \
             patch.object(deploy_mod, "verify_revision") as gate, \
             patch.object(deploy_mod, "deploy_global", return_value=0) as config:
            self.assertEqual(deploy_mod.main(), 0)
        self.snapshot.assert_not_called()
        gate.assert_called_once_with("a" * 40)
        self.assertEqual([c.kwargs["check"] for c in config.call_args_list], [True, False, True])
        for call in config.call_args_list:
            self.assertEqual(call.kwargs["revision"], "a" * 40)
            self.assertEqual(call.kwargs["items"], ["agents-md"])

    def test_only_committed_sources_are_reused_and_readback_detects_drift(self):
        rev = deploy_mod.resolve_revision()
        argv = ["deploy", "--skill", "me-tools", "--revision", rev, "--target", str(self.first)]
        entry = self.first / "me-tools/SKILL.md"
        save = deploy_mod.save_baseline

        def edit_after_write(path, stamp):
            save(path, stamp)
            entry.write_bytes(b"changed after write")

        with patch.object(sys, "argv", argv), patch.object(deploy_mod, "verify_revision") as gate, \
             patch.object(deploy_mod, "save_baseline", side_effect=edit_after_write):
            self.assertEqual(deploy_mod.main(), 1)
            self.snapshot.assert_called_once_with(("me-tools",), rev)
            gate.assert_called_once_with(rev)
            self.assertIn("CONFLICT", self.out.getvalue())
            self.assertEqual(entry.read_bytes(), b"changed after write")
        with patch.object(sys, "argv", [*argv, "--check"]):
            self.assertEqual(deploy_mod.main(), 1)
            self.assertEqual(self.snapshot.call_count, 2)

    def test_write_requires_pinned_revision_and_stops_before_any_write_on_conflict(self):
        argv = ["deploy", "--skill", "me-tools", "--target", str(self.first), "--target", str(self.second)]
        with patch.object(deploy_mod, "verify_revision") as gate:
            with patch.object(sys, "argv", argv):
                self.assertEqual(deploy_mod.main(), 1)
            gate.assert_not_called()
            self.write(self.second / "me-tools/SKILL.md", "personal")
            with patch.object(sys, "argv", [*argv, "--revision", deploy_mod.resolve_revision()]):
                self.assertEqual(deploy_mod.main(), 1)
            self.assertIn("CONFLICT", self.out.getvalue())
            self.assertEqual((self.first / "me-tools/SKILL.md").read_bytes(), b"first old")
            self.assertEqual((self.second / "me-tools/SKILL.md").read_bytes(), b"personal")

    def test_global_conflict_stops_joint_install_before_skills_are_written(self):
        argv = ["deploy", "--revision", deploy_mod.resolve_revision(), "--skill", "me-tools",
                "--global-item", "roles"]
        with patch.object(sys, "argv", argv), patch.object(deploy_mod, "verify_revision"), \
             patch.object(deploy_mod, "PRIMARY_TARGETS", [self.first]), \
             patch.object(deploy_mod, "deploy_global", return_value=1) as config:
            self.assertEqual(deploy_mod.main(), 1)
        config.assert_called_once()
        self.assertTrue(config.call_args.kwargs["check"])
        self.assertEqual((self.first / "me-tools/SKILL.md").read_bytes(), b"first old")

    def test_wrong_skill_outside_and_nested_links_block_the_whole_batch(self) -> None:
        for case in ("wrong skill", "unselected root", "nested link", "broken link"):
            with self.subTest(case=case), TemporaryDirectory(dir=self.base) as tmp:
                root = Path(tmp)
                client = root / "client"
                client.mkdir()
                link = client / "me-tools"
                if case == "wrong skill":
                    target = self.first / "me-ui"
                elif case == "nested link":
                    link.mkdir()
                    link /= "linked"
                    target = client / "personal"
                else:
                    target = root / "unselected" / "me-tools"
                target.mkdir(parents=True, exist_ok=True)
                marker = target / "untouched.txt"
                self.write(marker, "keep")
                make_link(link, target)
                if case == "broken link":
                    renamed = target.rename(target.with_name("moved"))
                    marker = renamed / marker.name
                self.assertEqual(deploy_mod.deploy([self.first, client], skills=["me-tools"]), 1)
                self.assertEqual(marker.read_text(encoding="utf-8"), "keep")
                self.assertEqual((self.first / "me-tools/SKILL.md").read_text(encoding="utf-8"), "first old")

    def test_interrupted_backup_blocks_all_writes(self) -> None:
        backup = self.second / ".me-tools.bak/local-only.md"
        self.write(backup, "keep")
        for check in (True, False):
            self.assertEqual(deploy_mod.deploy([self.first, self.second], check=check, skills=["me-tools"]), 1)
            self.assertIn(str(backup.parent), self.out.getvalue())
            self.assertEqual(backup.read_bytes(), b"keep")
            self.assertFalse((self.second / "me-tools").exists())
            self.assertEqual((self.first / "me-tools/SKILL.md").read_bytes(), b"first old")

    def test_default_targets_are_limited_to_three_clients(self) -> None:
        with patch("os.path.lexists", return_value=True):
            active, _ = deploy_mod.resolve_targets(None)
        self.assertCountEqual(active, [
            Path(r"D:\DATA\cc switch\skills"),
            Path.home() / ".codex" / "skills",
            Path.home() / ".gemini" / "config" / "skills",
        ])

    def test_invalid_default_root_blocks_other_writes(self) -> None:
        invalid = self.base / "invalid"
        missing = self.base / "missing"
        with patch.object(deploy_mod, "PRIMARY_TARGETS", [self.first, missing, invalid]):
            invalid.write_bytes(b"file")
            self.assertEqual(deploy_mod.deploy(skills=["me-tools"]), 1)
            invalid.unlink()
            make_link(invalid, self.second)
            self.second.rename(self.base / "moved")
            self.assertEqual(deploy_mod.deploy(skills=["me-tools"]), 1)
            self.assertEqual((self.first / "me-tools/SKILL.md").read_bytes(), b"first old")
            self.assertFalse(missing.exists())

    def test_parent_link_requires_selected_physical_root(self) -> None:
        alias = self.base / "alias"
        make_link(alias, self.second)
        physical = self.second / "skills"
        physical.mkdir()
        through_link = alias / "skills"
        self.assertEqual(deploy_mod.deploy([through_link], skills=["me-tools"]), 1)
        self.assertEqual(list(physical.iterdir()), [])
        self.assertEqual(deploy_mod.deploy([through_link, physical], skills=["me-tools"]), 0)
        self.assertTrue((physical / "me-tools/SKILL.md").is_file())

    def test_empty_selection_and_invalid_repo_fail_closed(self) -> None:
        self.assertEqual(deploy_mod.deploy([self.first], skills=[]), 1)
        self.assertEqual(deploy_mod.deploy_global(check=True, repo=self.base), 1)

    def test_failed_swap_restores_original_and_removes_owned_staging(self) -> None:
        dst = self.first / "me-tools"
        original_rename = Path.rename

        def fail_swap(path: Path, to: Path) -> Path:
            if path.name == ".me-tools.tmp":
                raise PermissionError("locked directory")
            return original_rename(path, to)

        with patch.object(Path, "rename", fail_swap):
            self.assertEqual(deploy_mod.deploy([self.first], skills=["me-tools"]), 1)
        self.assertEqual(set(self.first.iterdir()), {dst, self.marker})
        self.assertEqual((dst / "SKILL.md").read_text(encoding="utf-8"), "first old")

    def test_catalog_rejects_invalid_scopes(self) -> None:
        for skills in ([], ["../me-tools"], ["me-tools", "unknown"], ["me-tools/.."], [""]):
            with self.subTest(skills=skills), patch.object(deploy_mod, "snapshot") as read:
                self.assertEqual(deploy_mod.deploy([self.first], skills=skills), 1)
                read.assert_not_called()

    def test_conflict_keeps_local_files_and_updates_independent_skills(self):
        entry = self.first / "me-tools/SKILL.md"
        entry.write_bytes(b"local edit")
        self.write(self.src / "0-learn/SKILL.md", "---\nname: 0-learn\n---\nnew")
        other = self.first / "0-learn/SKILL.md"
        for check in (True, False):
            self.assertEqual(deploy_mod.deploy([self.first], check, skills=["me-tools", "0-learn"]), 1)
            self.assertEqual(entry.read_bytes(), b"local edit")
            self.assertEqual(other.exists(), not check)
        self.assertIn("CONFLICT", self.out.getvalue())
        self.assertEqual(other.read_bytes(), (self.src / "0-learn/SKILL.md").read_bytes())
        self.marker.unlink()
        self.assertEqual(deploy_mod.deploy([self.first], skills=["me-tools"]), 1)
        self.assertEqual(entry.read_bytes(), b"local edit")

    def test_changed_during_staging_restores_local_version(self):
        dst = self.first / "me-tools"
        original = Path.rename

        def edit_before_swap(path, new):
            if path == dst:
                (dst / "local.txt").write_bytes(b"concurrent")
            return original(path, new)

        with patch.object(Path, "rename", edit_before_swap):
            self.assertEqual(deploy_mod.deploy([self.first], skills=["me-tools"]), 1)
        self.assertEqual((dst / "local.txt").read_bytes(), b"concurrent")

    def test_default_output_is_bounded_for_many_targets(self) -> None:
        roots = [self.base / f"client-{i}" for i in range(deploy_mod.SUMMARY_LIMIT + 3)]
        for path in roots:
            path.mkdir()
        self.assertEqual(deploy_mod.deploy(roots, check=True, skills=["me-tools"]), 1)
        lines = self.out.getvalue().splitlines()
        self.assertEqual(len(lines), deploy_mod.SUMMARY_LIMIT + 1)
        self.assertIn("3 more entries", lines[-1])
        self.assertTrue(all(not list(p.iterdir()) for p in roots))

    def test_scoped_update_preserves_links_from_installed_skills(self):
        guide = self.src / "me-tools/references/example.md"
        self.write(guide, "# Existing\n")
        self.assertEqual(deploy_mod.deploy([self.second], skills=["me-tools"]), 0)
        consumer = self.second / "me-docs/SKILL.md"
        self.write(consumer, "[guide](../me-tools/references/example.md#existing)\n")
        original = consumer.read_bytes()
        self.write(guide, "# Renamed\n")
        for check in (True, False):
            with self.subTest(check=check):
                self.assertEqual(deploy_mod.deploy([self.second], check=check, skills=["me-tools"]), 1)
                self.assertIn("incompatible cross-skill anchor", self.out.getvalue())
                self.assertIn("me-docs/SKILL.md:1", self.out.getvalue())
                self.assertEqual((self.second / "me-tools/references/example.md").read_text(), "# Existing\n")
                self.assertEqual(consumer.read_bytes(), original)
        self.write(guide, "# Existing\nNew content\n")
        self.assertEqual(deploy_mod.deploy([self.second], skills=["me-tools"]), 0)
        self.assertEqual(consumer.read_bytes(), original)

    def test_nested_installed_references_are_checked_after_local_edits(self):
        consumer = self.second / "me-ui/.local/notes.MARKDOWN"
        self.write(consumer, "[guide][ref]\n[ref]: notes.md\n")
        self.assertEqual(deploy_mod.deploy([self.second], skills=["me-tools"]), 0)
        for parent in ("%2E%2e", "&#46;&period;", r"\.\.", ".\t."):
            with self.subTest(parent=parent):
                self.write(consumer, f"[guide][ref]\n[ref]: <{parent}/{parent}/me-tools/missing.md>\n")
                with self.assertRaisesRegex(deploy_mod.DeployError, r"notes.MARKDOWN:1: me-tools/missing.md"):
                    deploy_mod.validate_cross_skill_deps({"me-tools": {}}, [self.second])

    def test_unselected_skill_rejects_nested_junction_before_reading_files(self):
        folder = self.second / "me-ui"
        self.write(folder / "notes.md", "[guide](../me-tools/SKILL.md)")
        make_link(folder / "linked", self.src)
        with patch.object(Path, "read_bytes", side_effect=AssertionError("read before validation")):
            with self.assertRaisesRegex(deploy_mod.DeployError, "unexpected nested link"):
                deploy_mod.validate_cross_skill_deps({"me-tools": {}}, [self.second])

    def test_scoped_deploy_verifies_cross_skill_dependencies_without_expanding_writes(self) -> None:
        self.write(
            self.src / "me-docs/SKILL.md",
            "---\nname: me-docs\n---\n[guide](../me-tools/references/example.md#section-a)\n",
        )
        self.write(self.src / "me-tools/references/example.md", "# Section A\n")
        target = self.second
        # Missing dependency blocks both check and write without touching target.
        for check in (True, False):
            self.assertEqual(deploy_mod.deploy([target], check=check, skills=["me-docs"]), 1)
            self.assertIn("missing cross-skill dependency", self.out.getvalue())
            self.assertFalse((target / "me-docs").exists())
            self.assertFalse((target / "me-tools").exists())
        # Incompatible anchor in existing dependency blocks without overwriting me-tools.
        self.write(target / "me-tools/references/example.md", "# Other Heading\n")
        self.assertEqual(deploy_mod.deploy([target], check=False, skills=["me-docs"]), 1)
        self.assertIn("incompatible cross-skill anchor", self.out.getvalue())
        self.assertFalse((target / "me-docs").exists())
        # Compatible dependency allows scoped sync of me-docs only (does not rewrite me-tools).
        self.write(target / "me-tools/references/example.md", "# Section A\nlocal-note\n")
        self.assertEqual(deploy_mod.deploy([target], check=True, skills=["me-docs"]), 1)
        self.assertEqual(deploy_mod.deploy([target], check=False, skills=["me-docs"]), 0)
        self.assertTrue((target / "me-docs/SKILL.md").is_file())
        self.assertIn("local-note", (target / "me-tools/references/example.md").read_text(encoding="utf-8"))
        # Joint sync satisfies dependency from the committed snapshot directly on an empty target.
        fresh = self.base / "fresh-client"
        fresh.mkdir()
        self.assertEqual(deploy_mod.deploy([fresh], check=False, skills=["me-docs", "me-tools"]), 0)
        self.assertTrue((fresh / "me-docs/SKILL.md").is_file())
        self.assertTrue((fresh / "me-tools/references/example.md").is_file())


class CommittedSourceTests(unittest.TestCase):
    def test_joint_preview_detects_local_drift_on_second_skill_without_repairing_it(self):
        with TemporaryDirectory() as tmp, patch("sys.stdout", new_callable=io.StringIO) as out:
            rev = deploy_mod.resolve_revision()
            learn = ["deploy", "--revision", rev, "--target", tmp, "--skill", "0-learn"]
            incomplete = [*learn, "--skill", "me-tools"]
            with patch("sys.argv", incomplete), patch.object(deploy_mod, "verify_revision"):
                self.assertEqual(deploy_mod.main(), 1)
                self.assertIn("missing cross-skill dependency", out.getvalue())
                self.assertEqual(list(Path(tmp).iterdir()), [])
            joint = [*incomplete, "--skill", "me-docs", "--skill", "me-ui"]
            with patch.object(sys, "argv", joint), patch.object(deploy_mod, "verify_revision"):
                self.assertEqual(deploy_mod.main(), 0)
            guide = Path(tmp) / "me-tools/references/git-setup.md"
            guide.unlink()
            with patch.object(sys, "argv", [*learn, "--check"]):
                self.assertEqual(deploy_mod.main(), 0)
            with patch.object(sys, "argv", [*joint, "--check", "--verbose"]):
                self.assertEqual(deploy_mod.main(), 1)
            self.assertIn("CONFLICT:", out.getvalue())
            self.assertIn("references/git-setup.md", out.getvalue())
            self.assertFalse(guide.exists())

    def test_only_committed_snapshot_is_installed_and_base_cannot_override_edits(self):
        with TemporaryDirectory() as tmp, patch("sys.stdout", new_callable=io.StringIO):
            repo = Path(tmp).resolve()

            def git(*args):
                return subprocess.check_output(["git", "-C", str(repo), *args], stderr=subprocess.PIPE).strip().decode()

            git("init")
            git("config", "user.name", "Fixture")
            git("config", "user.email", "fixture@example.invalid")
            src = repo / "skills/me-tools"
            dst = repo / "client"
            src.mkdir(parents=True)
            dst.mkdir()
            entry = dst / "me-tools/SKILL.md"

            def commit(text):
                (src / "SKILL.md").write_bytes(b"---\nname: me-tools\n---\n" + text)
                git("add", "--", "skills/me-tools/SKILL.md")
                git("commit", "-m", "fixture")
                return git("rev-parse", "HEAD")

            base = commit(b"first")
            with patch.object(deploy_mod, "REPO_ROOT", repo), patch.object(deploy_mod, "REPO_SKILLS", src.parent):
                def sync(**kwargs):
                    return deploy_mod.deploy([dst], skills=["me-tools"], **kwargs)

                self.assertEqual(sync(), 0)
                (dst / ".me-tools.sync.sha256").unlink()
                commit(b"second")
                (src / "draft.md").write_bytes(b"private")
                (src / "SKILL.md").write_bytes(b"uncommitted")
                self.assertEqual(sync(), 1)
                self.assertEqual(sync(base=base), 0)
                self.assertTrue(entry.read_bytes().endswith(b"second"))
                self.assertFalse((entry.parent / "draft.md").exists())
                commit(b"third")
                self.assertEqual(sync(), 0)
                self.assertTrue(entry.read_bytes().endswith(b"third"))
                entry.write_bytes(b"personal")
                self.assertEqual(sync(base=base), 1)
                self.assertEqual(entry.read_bytes(), b"personal")

    def test_revision_pins_the_preview_across_a_head_change(self):
        with TemporaryDirectory() as tmp, patch("sys.stdout", new_callable=io.StringIO) as out:
            repo = Path(tmp).resolve()
            entry = repo / "skills/me-tools/SKILL.md"
            entry.parent.mkdir(parents=True)
            target = repo / "client"
            target.mkdir()

            def commit(version):
                entry.write_text("---\nname: me-tools\n---\n" + version, encoding="utf-8")
                gate = repo / "scripts/verify.py"
                gate.parent.mkdir(exist_ok=True)
                gate.write_text("import sys\nsys.exit(" + ("0" if version == "approved" else "1") + ")\n")
                subprocess.check_call(["git", "-C", tmp, "add", "--", "skills/me-tools/SKILL.md", "scripts/verify.py"])
                subprocess.check_call(["git", "-C", tmp, "-c", "user.name=Fixture",
                                       "-c", "user.email=fixture@example.invalid", "commit", "-qm", version])

            subprocess.check_call(["git", "-C", tmp, "init", "-q"])
            with patch.object(deploy_mod, "REPO_ROOT", repo), patch.object(deploy_mod, "REPO_SKILLS", entry.parents[1]):
                commit("approved")
                rev = deploy_mod.resolve_revision()
                argv = ["deploy", "--target", str(target), "--skill", "me-tools", "--revision", rev]
                with patch.object(sys, "argv", [*argv, "--check"]):
                    self.assertEqual(deploy_mod.main(), 1)
                self.assertFalse(list(target.iterdir()))
                commit("later")
                with patch.object(sys, "argv", [*argv[:-1], deploy_mod.resolve_revision()]):
                    self.assertEqual(deploy_mod.main(), 1)
                self.assertFalse(list(target.iterdir()))
                self.assertIn("verification failed", out.getvalue())
                with patch.object(sys, "argv", argv):
                    self.assertEqual(deploy_mod.main(), 0)
                self.assertTrue((target / "me-tools/SKILL.md").read_bytes().endswith(b"approved"))

    def test_main_uses_single_committed_revision_for_skills_and_global_items(self):
        with TemporaryDirectory() as tmp, patch("sys.stdout", new_callable=io.StringIO):
            repo = Path(tmp).resolve()

            def git(*args):
                return subprocess.check_output(["git", "-C", str(repo), *args], stderr=subprocess.PIPE).strip().decode()

            git("init")
            git("config", "user.name", "Fixture")
            git("config", "user.email", "fixture@example.invalid")
            (repo / "skills/me-tools").mkdir(parents=True)
            (repo / "skills/me-tools/SKILL.md").write_text("---\nname: me-tools\n---\nv1\n", encoding="utf-8")
            (repo / "global").mkdir()
            (repo / "global/AGENTS.md").write_text("project guidance\n", encoding="utf-8")
            (repo / "agents").mkdir()
            (repo / "agents/reviewer.toml").write_text('name = "reviewer"\n', encoding="utf-8")
            git("add", ".")
            git("commit", "-m", "v1")
            head = git("rev-parse", "HEAD")

            seen_revisions = []
            with patch.object(deploy_mod, "REPO_ROOT", repo), \
                 patch.object(deploy_mod, "verify_revision") as gate, \
                 patch.object(deploy_mod, "deploy", side_effect=lambda *a, **kw: (seen_revisions.append(("skills", kw["revision"], kw["check"])), 0)[1]), \
                 patch.object(deploy_mod, "deploy_global", side_effect=lambda *a, **kw: (seen_revisions.append(("global", kw["revision"], kw["check"], kw.get("items"))), 0)[1]):
                with patch.object(sys, "argv", ["deploy", "--revision", head, "--skill", "me-tools", "--global-item", "agents/reviewer.toml"]):
                    self.assertEqual(deploy_mod.main(), 0)
                gate.assert_called_once_with(head)
            self.assertEqual(
                seen_revisions,
                [
                    ("skills", head, True),
                    ("global", head, True, ["agents/reviewer.toml"]),
                    ("skills", head, False),
                    ("global", head, False, ["agents/reviewer.toml"]),
                    ("skills", head, True),
                    ("global", head, True, ["agents/reviewer.toml"]),
                ],
            )


if __name__ == "__main__":
    unittest.main()
