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
        retired = self.first / "0-setup/SKILL.md"
        untouched = self.first / "me-ui/SKILL.md"
        self.write(retired, "legacy")
        self.write(untouched, "local")
        self.assertEqual(deploy_mod.deploy([self.first], check=True, skills=["me-tools"]), 1)
        self.assertIn("2 change(s) (+1 ~1 -0)", self.out.getvalue())
        self.assertNotIn("example.md", self.out.getvalue())
        self.assertEqual((self.first / "me-tools/SKILL.md").read_text(encoding="utf-8"), "first old")
        self.assertEqual(deploy_mod.deploy([self.first], check=True, skills=["me-tools"], verbose=True), 1)
        self.assertIn("+ references/example.md", self.out.getvalue())
        self.write(self.src / "0-learn/SKILL.md", "---\nname: 0-learn\n---\nnew\n")
        argv = ["deploy", "--skill", "me-tools", "--skill", "0-learn", "--skill", "me-tools",
                "--target", str(self.first)]
        with patch.object(sys, "argv", argv), patch.object(deploy_mod, "deploy_global") as global_install:
            self.assertEqual(deploy_mod.main(), 0)
            global_install.assert_not_called()
        self.assertEqual(untouched.read_text(encoding="utf-8"), "local")
        self.assertEqual(retired.read_text(encoding="utf-8"), "legacy")
        self.assertEqual(deploy_mod.deploy([self.first], check=True, skills=["me-tools", "0-learn"]), 0)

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

    def test_cli_rechecks_exact_scope_and_detects_drift_without_repairing_twice(self):
        entry = self.first / "me-tools/SKILL.md"
        swap = deploy_mod.safe_replace_dir

        def changed_after_swap(src, dst, expected):
            swap(src, dst, expected)
            entry.write_text("concurrent edit", encoding="utf-8")

        with patch.object(sys, "argv", ["deploy", "--skill", "me-tools", "--target", str(self.first)]), \
             patch.object(deploy_mod, "safe_replace_dir", side_effect=changed_after_swap) as write, \
             patch.object(deploy_mod, "deploy_global") as global_install:
            self.assertEqual(deploy_mod.main(), 1)
            global_install.assert_not_called()
            write.assert_called_once()
        self.assertEqual(entry.read_text(encoding="utf-8"), "concurrent edit")

    def test_global_only_rechecks_the_pinned_selection_without_touching_skills(self):
        argv = ["deploy", "--global-only", "--global-item", "agents-md"]
        with patch.object(sys, "argv", argv), patch.object(deploy_mod, "resolve_revision", return_value="a"*40), \
             patch.object(deploy_mod, "deploy_global", side_effect=[0, 1]) as config:
            self.assertEqual(deploy_mod.main(), 1)
        self.snapshot.assert_not_called()
        self.assertEqual([c.kwargs["check"] for c in config.call_args_list], [False, True])
        for c in config.call_args_list:
            self.assertEqual(c.kwargs["revision"], "a"*40)
            self.assertEqual(c.kwargs["items"], ["agents-md"])

    def test_only_source_is_reused_and_only_within_one_deployment(self):
        argv = ["deploy", "--skill", "me-tools", "--global-item", "agents-md"]
        with patch.object(sys, "argv", argv), patch.object(deploy_mod, "PRIMARY_TARGETS", [self.first]), \
             patch.object(deploy_mod, "deploy_global", return_value=0), \
             patch.object(deploy_mod, "local_tree", wraps=deploy_mod.local_tree) as reads:
            for count in (1, 2):
                reads.reset_mock()
                self.assertEqual(deploy_mod.main(), 0)
                self.assertEqual(self.snapshot.call_count, count)
                target_reads = sum(call.args[0] == self.first / "me-tools" for call in reads.call_args_list)
                self.assertGreaterEqual(target_reads, 3)  # preflight, pre-global and final readback

    def test_combined_deploy_stops_on_early_drift_and_detects_late_drift(self):
        entry = self.first / "me-tools/SKILL.md"
        argv = ["deploy", "--skill", "me-tools", "--global-item", "agents-md"]
        self.enterContext(patch.object(sys, "argv", argv))
        self.enterContext(patch.object(deploy_mod, "PRIMARY_TARGETS", [self.first]))
        swap = deploy_mod.safe_replace_dir

        def early_edit(src, dst, expected):
            swap(src, dst, expected)
            entry.write_text("early edit", encoding="utf-8")

        with patch.object(deploy_mod, "safe_replace_dir", side_effect=early_edit), \
             patch.object(deploy_mod, "deploy_global") as install:
            self.assertEqual(deploy_mod.main(), 1)
            install.assert_not_called()
        self.assertEqual(entry.read_text(encoding="utf-8"), "early edit")

        def late_edit(*, check, **kwargs):
            if not check:
                entry.write_text("late edit", encoding="utf-8")
            return 0

        entry.write_bytes((self.src / "me-tools/SKILL.md").read_bytes())
        with patch.object(deploy_mod, "deploy_global", side_effect=late_edit) as install:
            self.assertEqual(deploy_mod.main(), 1)
            self.assertEqual([call.kwargs["check"] for call in install.call_args_list], [False, True])
        self.assertEqual(entry.read_text(encoding="utf-8"), "late edit")

    def test_combined_recheck_keeps_clients_that_disappear_during_install(self):
        def lose_client(*, check, **kwargs):
            if not check:
                self.first.rename(self.base / "offline")
            return 0

        with patch.object(sys, "argv", ["deploy", "--skill", "me-tools", "--global-item", "rules"]), \
             patch.object(deploy_mod, "PRIMARY_TARGETS", [self.first, self.second]), \
             patch.object(deploy_mod, "deploy_global", side_effect=lose_client):
            self.assertEqual(deploy_mod.main(), 1)
        self.assertIn("target directory does not exist", self.out.getvalue())
        self.assertFalse(self.first.exists())

    def test_cli_recheck_retains_disappearing_default_target(self):
        swap = deploy_mod.safe_replace_dir

        def lose_first_client(src, dst, expected):
            swap(src, dst, expected)
            if dst.parent == self.second:
                self.first.rename(self.base / "offline")

        with patch.object(sys, "argv", ["deploy", "--skill", "me-tools"]), \
             patch.object(deploy_mod, "PRIMARY_TARGETS", [self.first, self.second]), \
             patch.object(deploy_mod, "safe_replace_dir", side_effect=lose_first_client):
            self.assertEqual(deploy_mod.main(), 1)
        self.assertIn("target directory does not exist", self.out.getvalue())
        self.assertFalse(self.first.exists())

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

    def test_empty_selection_and_missing_installer_fail_closed(self) -> None:
        self.assertEqual(deploy_mod.deploy([self.first], skills=[]), 1)
        with patch.object(deploy_mod, "REPO_ROOT", self.base):
            self.assertEqual(deploy_mod.deploy_global(check=True), 1)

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
        validate = deploy_mod.CATALOG["validate_catalog"]
        for managed, retired in (
            ("me-tools", []),
            ([], []),
            (["me-tools"], "0-setup"),
            (["../me-tools"], []),
            (["me-tools"], ["0-setup/.."]),
            (["me-tools", "me-tools"], []),
            (["me-tools"], ["me-tools"]),
            (["me-tools"], [None]),
        ):
            with self.subTest(managed=managed, retired=retired), self.assertRaises(ValueError):
                validate({"skills": managed, "retired": retired})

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


class CommittedSourceTests(unittest.TestCase):
    def test_joint_preview_detects_missing_git_guide_without_repairing_it(self):
        with TemporaryDirectory() as tmp, patch("sys.stdout", new_callable=io.StringIO) as out:
            rev = deploy_mod.resolve_revision()
            docs = ["deploy", "--revision", rev, "--target", tmp, "--skill", "me-docs"]
            joint = [*docs, "--skill", "me-tools"]
            with patch.object(sys, "argv", joint):
                self.assertEqual(deploy_mod.main(), 0)
            guide = Path(tmp) / "me-tools/references/git-setup.md"
            guide.unlink()
            with patch.object(sys, "argv", [*docs, "--check"]):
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
        with TemporaryDirectory() as tmp, patch("sys.stdout", new_callable=io.StringIO):
            repo = Path(tmp).resolve()
            entry = repo / "skills/me-tools/SKILL.md"
            entry.parent.mkdir(parents=True)
            target = repo / "client"
            target.mkdir()

            def commit(version):
                entry.write_text("---\nname: me-tools\n---\n" + version, encoding="utf-8")
                subprocess.check_call(["git", "-C", tmp, "add", "--", "skills/me-tools/SKILL.md"])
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
            (repo / "agents").mkdir()
            (repo / "agents/worker.toml").write_text('name = "worker"\n', encoding="utf-8")
            git("add", ".")
            git("commit", "-m", "v1")
            head = git("rev-parse", "HEAD")

            seen_revisions = []
            with patch.object(deploy_mod, "REPO_ROOT", repo), \
                 patch.object(deploy_mod, "deploy", side_effect=lambda *a, **kw: (seen_revisions.append(("skills", kw["revision"])), 0)[1]), \
                 patch.object(deploy_mod, "deploy_global", side_effect=lambda *a, **kw: (seen_revisions.append(("global", kw["revision"], kw.get("items"))), 0)[1]):
                with patch.object(sys, "argv", ["deploy", "--skill", "me-tools", "--global-item", "agents/worker.toml"]):
                    self.assertEqual(deploy_mod.main(), 0)
            self.assertEqual(
                seen_revisions,
                [
                    ("skills", head),
                    ("global", head, ["agents/worker.toml"]),
                    ("global", head, ["agents/worker.toml"]),
                    ("skills", head),
                ],
            )


if __name__ == "__main__":
    unittest.main()
