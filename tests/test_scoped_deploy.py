"""Regression tests for scoped synchronization and physical destination checks."""

import importlib.util
import io
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "deploy.py"
spec = importlib.util.spec_from_file_location("scoped_deploy", SCRIPT)
deploy_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(deploy_mod)


def make_link(link: Path, target: Path) -> None:
    if os.name == "nt":
        from _winapi import CreateJunction

        CreateJunction(str(target), str(link))
    else:
        link.symlink_to(target, target_is_directory=True)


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
            swap.assert_called_once_with(self.src / "me-tools", real)
        self.assertTrue(deploy_mod.is_reparse_or_link(alias))
        self.assertTrue(alias.samefile(real))
        self.assertIn("shares", self.out.getvalue())
        self.assertEqual(deploy_mod.deploy([self.second, self.first], skills=["me-tools"], check=True), 0)

    def test_cli_rechecks_exact_scope_and_detects_drift_without_repairing_twice(self):
        entry = self.first / "me-tools/SKILL.md"
        swap = deploy_mod.safe_replace_dir

        def changed_after_swap(src, dst):
            swap(src, dst)
            entry.write_text("concurrent edit", encoding="utf-8")

        with patch.object(sys, "argv", ["deploy", "--skill", "me-tools", "--target", str(self.first)]), \
             patch.object(deploy_mod, "safe_replace_dir", side_effect=changed_after_swap) as write, \
             patch.object(deploy_mod, "deploy_global") as global_install:
            self.assertEqual(deploy_mod.main(), 1)
            global_install.assert_not_called()
            write.assert_called_once()
        self.assertEqual(entry.read_text(encoding="utf-8"), "concurrent edit")

    def test_cli_recheck_retains_disappearing_default_target(self):
        swap = deploy_mod.safe_replace_dir

        def lose_first_client(src, dst):
            swap(src, dst)
            if dst.parent == self.second:
                self.first.rename(self.base / "offline")

        with patch.object(sys, "argv", ["deploy", "--skill", "me-tools"]), \
             patch.object(deploy_mod, "PRIMARY_TARGETS", [self.first, self.second]), \
             patch.object(deploy_mod, "OPTIONAL_TARGETS", []), \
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

    def test_invalid_default_root_blocks_other_writes(self) -> None:
        invalid = self.base / "invalid"
        missing = self.base / "missing"
        with patch.object(deploy_mod, "PRIMARY_TARGETS", [self.first, missing]), \
             patch.object(deploy_mod, "OPTIONAL_TARGETS", [invalid]):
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
        self.assertEqual(list(self.first.iterdir()), [dst])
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

    def test_default_output_is_bounded_for_many_targets(self) -> None:
        roots = [self.base / f"client-{i}" for i in range(deploy_mod.SUMMARY_LIMIT + 3)]
        for path in roots:
            path.mkdir()
        self.assertEqual(deploy_mod.deploy(roots, check=True, skills=["me-tools"]), 1)
        lines = self.out.getvalue().splitlines()
        self.assertEqual(len(lines), deploy_mod.SUMMARY_LIMIT + 1)
        self.assertIn("3 more entries", lines[-1])
        self.assertTrue(all(not list(p.iterdir()) for p in roots))


if __name__ == "__main__":
    unittest.main()
