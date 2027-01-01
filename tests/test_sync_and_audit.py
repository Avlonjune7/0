"""Test audit_skills.py zero-coupling rules and POSIX sync.py state ledger, hook setup, migration, and rollback."""

import os
import shutil
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts import audit_skills, skill_catalog, sync

WORKSPACE = Path(__file__).resolve().parents[1]


def make_synthetic_repo(repo: Path) -> None:
    """Create a minimal synthetic repository layout for isolated sync and audit tests."""
    (repo / "scripts").mkdir(parents=True)
    for name in ("guard.py", "skill_catalog.py", "audit_skills.py", "sync.py"):
        shutil.copyfile(WORKSPACE / "scripts" / name, repo / "scripts" / name)
    (repo / "scripts/guard.py").chmod(0o755)
    (repo / "scripts/verify.py").write_text("import sys\nsys.exit(0)\n", encoding="utf-8")

    (repo / "global").mkdir()
    (repo / "global/AGENTS.md").write_text("## 个人全局指引\n\n- 简体中文结论先行。\n", encoding="utf-8")
    (repo / "AGENTS.md").write_text("# 维护规程\n\n参见 [README](README.md) 与 [全局](global/AGENTS.md)。\n", encoding="utf-8")
    (repo / "README.md").write_text("# 0 工作台\n\n参见 [0-docs](skills/0-docs/SKILL.md)。\n", encoding="utf-8")
    (repo / "evals").mkdir()
    (repo / "evals/triggers.md").write_text("# 回归\n", encoding="utf-8")

    (repo / "agents").mkdir()
    shutil.copyfile(WORKSPACE / "agents/reviewer.toml", repo / "agents/reviewer.toml")

    for name in skill_catalog.SKILLS:
        sdir = repo / "skills" / name
        (sdir / "agents").mkdir(parents=True)
        (sdir / "references").mkdir()
        implicit = name in skill_catalog.IMPLICIT_SKILLS
        disable_line = "" if implicit else "disable-model-invocation: true\n"
        (sdir / "SKILL.md").write_text(
            f"---\nname: {name}\ndescription: test {name}\n{disable_line}---\n\n# {name}\n\n"
            "参阅 [手册](references/guide.md#章节)。\n",
            encoding="utf-8",
        )
        (sdir / "references/guide.md").write_text("# 手册\n\n## 章节\n\n内容。\n", encoding="utf-8")
        (sdir / "agents/openai.yaml").write_text(
            f"policy:\n  allow_implicit_invocation: {str(implicit).lower()}\n",
            encoding="utf-8",
        )
    (repo / "skills/0-docs/scripts").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(
        WORKSPACE / "skills/0-docs/scripts/check_links.py",
        repo / "skills/0-docs/scripts/check_links.py",
    )


class AuditAndSyncTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory(prefix="zero-sync-")
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.repo = self.base / "repo"
        self.home = self.base / "home"
        self.home.mkdir()
        make_synthetic_repo(self.repo)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(
            HOME=str(self.home),
            XDG_CONFIG_HOME=str(self.home / ".config"),
            GIT_CONFIG_NOSYSTEM="1",
            GIT_CONFIG_GLOBAL=str(self.home / ".gitconfig"),
        )

    def test_live_repository_passes_skill_audit(self):
        self.assertEqual(audit_skills.audit(WORKSPACE / "skills", repository=True), [])

    def test_guide_requires_a_direct_link_from_its_own_entry(self):
        skills = self.repo / "skills"
        package = skills / "0-ops"
        (package / "references/extra.md").write_text("# 附录\n")
        with (package / "references/guide.md").open("a") as guide:
            guide.write("[间接引用](extra.md)\n")
        entry = package / "SKILL.md"
        link = "[按需查阅](./references/extra.md#附录)"
        with entry.open("a") as stream:
            stream.write(f"`{link}`\n")
        self.assertEqual(audit_skills.audit(skills, repository=True),
                         ["0-ops/SKILL.md: missing direct link to references/extra.md"])
        with entry.open("a") as stream:
            stream.write(link + "\n")
        self.assertEqual(audit_skills.audit(skills, repository=True), [])

    def hook_list(self):
        return subprocess.check_output(
            ["git", "hook", "list", "--show-scope", sync.HOOK_EVENT], cwd=self.home, env=self.env, text=True,
        ).splitlines()

    def test_cross_skill_and_outside_package_links_are_strictly_rejected(self):
        skills = self.repo / "skills"
        self.assertEqual(audit_skills.audit(skills, repository=True), [])

        target_md = skills / "0-audit/SKILL.md"
        original = target_md.read_text(encoding="utf-8")
        for forbidden in (
            "[跨技能](../0-ops/SKILL.md)\n",
            "[跨参考](../0-docs/references/guide.md)\n",
            "[越出技能包](../../README.md)\n",
            "[根路径](/README.md)\n",
        ):
            with self.subTest(forbidden=forbidden.strip()):
                target_md.write_text(original + forbidden, encoding="utf-8")
                errors = audit_skills.audit(skills, repository=True)
                self.assertTrue(
                    any("forbidden" in e or "escapes skill package" in e for e in errors),
                    errors,
                )

    def test_invocation_policy_symmetry_enforced(self):
        skills = self.repo / "skills"
        for name in skill_catalog.SKILLS:
            policy = skills / name / "agents/openai.yaml"
            wrong = "false" if name in skill_catalog.IMPLICIT_SKILLS else "true"
            saved = policy.read_text(encoding="utf-8")
            policy.write_text(f"policy:\n  allow_implicit_invocation: {wrong}\n", encoding="utf-8")
            errors = audit_skills.audit(skills, repository=True)
            self.assertTrue(any(e.startswith(f"{name}:") for e in errors), errors)
            policy.write_text(saved, encoding="utf-8")

    def test_sync_uses_single_state_ledger_executable_guard_and_rolls_back(self):
        shared = self.home / ".agents/skills"
        third_party = shared / "shadcn"
        third_party.mkdir(parents=True)
        (third_party / "SKILL.md").write_text("official shadcn\n", encoding="utf-8")

        for client in (self.home / ".codex", self.home / ".gemini/config"):
            client.mkdir(parents=True)
            (client / "AGENTS.md").write_bytes(b"")
        roles_dir = self.home / ".codex/agents"
        roles_dir.mkdir(parents=True)
        retired_role = roles_dir / "explorer.toml"
        retired_bytes = b'name = "explorer"\n'
        retired_role.write_bytes(retired_bytes)
        sync.save_state(self.home, {".codex/agents/explorer.toml": sync.digest(retired_bytes)})
        personal_role = roles_dir / "personal.toml"
        personal_role.write_bytes(b'name = "personal"\n')

        code, _, backup_id = sync.plan_and_sync(home=self.home, repo=self.repo, check=True, env=self.env)
        self.assertEqual(code, 1)
        self.assertIsNone(backup_id)
        self.assertFalse((shared / "0-docs").exists())

        code, _, backup_id = sync.plan_and_sync(home=self.home, repo=self.repo, check=False, env=self.env)
        self.assertEqual(code, 0)
        self.assertIsNotNone(backup_id)

        # Zero scattered .*.sync.sha256 markers anywhere in home; single state.json ledger recorded.
        self.assertEqual(list(self.home.rglob(".*.sync.sha256")), [])
        ledger = sync.load_state(self.home)
        for name in skill_catalog.SKILLS:
            self.assertTrue((shared / name / "SKILL.md").is_file())
            self.assertIn(f".agents/skills/{name}", ledger)
        self.assertTrue((roles_dir / "reviewer.toml").is_file())
        self.assertFalse(retired_role.exists())
        self.assertNotIn(".codex/agents/explorer.toml", ledger)
        self.assertTrue(personal_role.is_file())
        self.assertEqual((third_party / "SKILL.md").read_text(encoding="utf-8"), "official shadcn\n")

        self.assertEqual((self.home / ".codex/AGENTS.md").read_bytes(), b"")
        self.assertEqual((self.home / ".gemini/config/AGENTS.md").read_bytes(), b"")

        # Verify: 0755 executable git-guard.py and interpreter-free direct Git hook command.
        guard_bin = self.home / sync.GUARD_REL
        self.assertTrue(guard_bin.is_file() and os.access(guard_bin, os.X_OK))
        active_hook = subprocess.check_output(
            ["git", "config", "--global", "--get", "hook.delivery-judge.command"], env=self.env, text=True
        ).strip()
        self.assertEqual(active_hook, f'"{guard_bin.as_posix()}" auto-commit')

        self.assertEqual(sync.plan_and_sync(home=self.home, repo=self.repo, check=True, env=self.env), (0, [], None))

        assert backup_id is not None
        # Changes to unrelated Git settings after the backup must survive rollback.
        subprocess.run(["git", "config", "set", "--global", "hook.personal.command", "echo personal"],
                       env=self.env, check=True)
        subprocess.run(["git", "config", "set", "--global", "hook.personal.event", sync.HOOK_EVENT],
                       env=self.env, check=True)
        self.assertIn("global\tdelivery-judge", self.hook_list())
        sync.rollback(backup_id, home=self.home)
        self.assertEqual(self.hook_list(), ["global\tpersonal"])
        self.assertFalse(guard_bin.exists())
        for name in skill_catalog.SKILLS:
            self.assertFalse((shared / name).exists())
        self.assertEqual(retired_role.read_bytes(), retired_bytes)
        self.assertIn(".codex/agents/explorer.toml", sync.load_state(self.home))
        self.assertTrue(personal_role.is_file())
        self.assertEqual((third_party / "SKILL.md").read_text(encoding="utf-8"), "official shadcn\n")

    def test_hook_only_change_has_a_read_only_preview_and_rollback(self):
        sync.plan_and_sync(home=self.home, repo=self.repo, env=self.env)
        sync.sync_git_hook(self.home, remove=True, env=self.env)
        _, changes, backup_id = sync.plan_and_sync(home=self.home, repo=self.repo, env=self.env)
        self.assertIsNotNone(backup_id)
        self.assertEqual(changes, ["~ git global hook.delivery-judge.* (install)"])
        self.assertTrue(sync.rollback(backup_id, home=self.home, check=True))
        self.assertEqual(self.hook_list(), ["global\tdelivery-judge"])
        ledger = {**sync.load_state(self.home), "later": "a" * 64}
        sync.save_state(self.home, ledger)
        sync.rollback(backup_id, home=self.home)
        self.assertEqual(sync.load_state(self.home), ledger)
        self.assertEqual(sync.sync_git_hook(self.home, check=True, env=self.env), changes)
        self.assertTrue((self.home / sync.GUARD_REL).exists())

    def test_hook_drift_blocks_rollback_before_any_file_changes(self):
        _, _, backup_id = sync.plan_and_sync(home=self.home, repo=self.repo, env=self.env)
        subprocess.run(["git", "config", "set", "--global", "hook.delivery-judge.command", "echo local"],
                       env=self.env, check=True)
        for check in (True, False):
            with self.assertRaises(sync.SyncError):
                sync.rollback(backup_id, home=self.home, check=check)
        self.assertTrue((self.home / sync.GUARD_REL).is_file())
        self.assertTrue((self.home / ".agents/skills/0-docs/SKILL.md").is_file())
        self.assertIn("echo local", (self.home / ".gitconfig").read_text())

    def test_unverified_local_edit_blocks_sync_and_enable_global_is_explicit(self):
        shared = self.home / ".agents/skills"
        edited_skill = shared / "0-docs"
        edited_skill.mkdir(parents=True)
        (edited_skill / "SKILL.md").write_text("user local edits\n", encoding="utf-8")
        sync.save_state(self.home, {".agents/skills/0-docs": "0" * 64})

        with self.assertRaisesRegex(sync.SyncError, "未同步修改"):
            sync.plan_and_sync(home=self.home, repo=self.repo, check=False, env=self.env)
        self.assertEqual((edited_skill / "SKILL.md").read_text(encoding="utf-8"), "user local edits\n")

        shutil.rmtree(edited_skill)
        sync.save_state(self.home, {})
        for client in (self.home / ".codex", self.home / ".gemini/config"):
            client.mkdir(parents=True, exist_ok=True)
            (client / "AGENTS.md").write_bytes(b"")

        code, _, _ = sync.plan_and_sync(
            home=self.home, repo=self.repo, check=False, enable_global=True, env=self.env
        )
        self.assertEqual(code, 0)
        expected = (self.repo / "global/AGENTS.md").read_bytes()
        self.assertEqual((self.home / ".codex/AGENTS.md").read_bytes(), expected)
        self.assertEqual((self.home / ".gemini/config/AGENTS.md").read_bytes(), expected)

    def test_xdg_git_config_supported_and_symlink_rejected(self):
        xdg_env = {k: v for k, v in self.env.items() if k != "GIT_CONFIG_GLOBAL"}
        xdg_cfg = self.home / ".config/git/config"
        xdg_cfg.parent.mkdir(parents=True)
        xdg_cfg.write_text("[init]\n\tdefaultBranch = main\n", encoding="utf-8")

        code, _, backup_id = sync.plan_and_sync(home=self.home, repo=self.repo, check=False, env=xdg_env)
        self.assertEqual(code, 0)
        self.assertFalse((self.home / ".gitconfig").exists())
        self.assertIn('hook "delivery-judge"', xdg_cfg.read_text(encoding="utf-8"))
        self.assertEqual(sync.plan_and_sync(home=self.home, repo=self.repo, check=True, env=xdg_env), (0, [], None))

        real_cfg = self.home / "real-gitconfig"
        xdg_cfg.replace(real_cfg)
        xdg_cfg.symlink_to(real_cfg)
        with self.assertRaisesRegex(sync.SyncError, "拒绝写入链接形式的全局 Git 配置"):
            sync.rollback(backup_id, home=self.home, check=True, env=xdg_env)
        with self.assertRaisesRegex(sync.SyncError, "拒绝写入链接形式的全局 Git 配置"):
            sync.sync_git_hook(self.home, remove=True, env=xdg_env)

    def test_smooth_migration_from_legacy_markers_and_legacy_hook_plus_backup_pruning(self):
        # Simulate pre-migration layout: scattered .*.sync.sha256 files, 0600 guard, and python-prefixed hook.
        shared = self.home / ".agents/skills"
        for name in skill_catalog.SKILLS:
            src_tree = sync.read_tree(self.repo / "skills" / name)
            dst = shared / name
            sync.safe_replace_dir(src_tree, dst)
            sync.legacy_marker_path(dst).write_text(sync.fingerprint(src_tree), encoding="ascii")

        guard_dst = self.home / sync.GUARD_REL
        guard_bytes = (self.repo / "scripts/guard.py").read_bytes()
        sync.write_atomic(guard_dst, guard_bytes, mode=0o600)
        sync.legacy_marker_path(guard_dst).write_text(sync.digest(guard_bytes), encoding="ascii")

        subprocess.run(
            ["git", "config", "--global", "hook.delivery-judge.command",
             f'/usr/bin/python3 -I -B "{guard_dst.as_posix()}" auto-commit'],
            env=self.env, check=True,
        )
        subprocess.run(
            ["git", "config", "--global", "hook.delivery-judge.event", "prepare-commit-msg"],
            env=self.env, check=True,
        )

        # Seed 12 old backup directories to verify automatic rolling retention (MAX_BACKUPS = 10).
        backups_root = self.home / sync.BACKUPS_REL
        for idx in range(12):
            (backups_root / f"20260101T0000{idx:02d}Z-00000000").mkdir(parents=True)

        code_chk, diffs_chk, _ = sync.plan_and_sync(home=self.home, repo=self.repo, check=True, env=self.env)
        self.assertEqual(code_chk, 1)
        self.assertTrue(any(d.startswith("- legacy-marker ") for d in diffs_chk), diffs_chk)

        code_apply, _, backup_id = sync.plan_and_sync(home=self.home, repo=self.repo, check=False, env=self.env)
        self.assertEqual(code_apply, 0)
        self.assertEqual(list(self.home.rglob(".*.sync.sha256")), [])
        self.assertTrue(os.access(guard_dst, os.X_OK))
        self.assertEqual(sync.plan_and_sync(home=self.home, repo=self.repo, check=True, env=self.env), (0, [], None))
        self.assertEqual(len(list(backups_root.iterdir())), sync.MAX_BACKUPS)

        sync.rollback(backup_id, home=self.home, env=self.env)
        self.assertFalse(os.access(guard_dst, os.X_OK))
        command = subprocess.check_output(
            ["git", "config", "get", "--global", "hook.delivery-judge.command"], env=self.env, text=True,
        )
        self.assertEqual(command.strip(), f'/usr/bin/python3 -I -B "{guard_dst.as_posix()}" auto-commit')

        # Tampered non-managed hook is still rejected.
        subprocess.run(
            ["git", "config", "--global", "hook.delivery-judge.command", "echo tampered"],
            env=self.env, check=True,
        )
        with self.assertRaisesRegex(sync.SyncError, "非受管命令"):
            sync.plan_and_sync(home=self.home, repo=self.repo, check=True, env=self.env)


if __name__ == "__main__":
    unittest.main()
