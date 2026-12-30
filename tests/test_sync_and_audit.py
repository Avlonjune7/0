"""Test audit_skills.py zero-coupling rules and sync.py one-step sync, hook setup, and rollback."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from scripts import audit_skills, skill_catalog, sync

WORKSPACE = Path(__file__).resolve().parents[1]


def make_synthetic_repo(repo: Path) -> None:
    """Create a minimal synthetic repository layout for isolated sync and audit tests."""
    (repo / "scripts").mkdir(parents=True)
    for name in ("guard.py", "skill_catalog.py", "audit_skills.py", "sync.py"):
        shutil.copyfile(WORKSPACE / "scripts" / name, repo / "scripts" / name)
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
            USERPROFILE=str(self.home),
            XDG_CONFIG_HOME=str(self.home / ".config"),
            GIT_CONFIG_NOSYSTEM="1",
            GIT_CONFIG_GLOBAL=str(self.home / ".gitconfig"),
            PYTHONUTF8="1",
        )

    def test_live_repository_passes_skill_audit(self):
        self.assertEqual(audit_skills.audit(WORKSPACE / "skills", repository=True), [])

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

    def test_sync_installs_skills_roles_guard_preserves_blank_global_and_rolls_back(self):
        shared = self.home / ".agents/skills"
        third_party = shared / "shadcn"
        third_party.mkdir(parents=True)
        (third_party / "SKILL.md").write_text("official shadcn\n", encoding="utf-8")

        # Seed blank global AGENTS.md in both clients + 1 retired managed role + 1 personal unmanaged role.
        for client in (self.home / ".codex", self.home / ".gemini/config"):
            client.mkdir(parents=True)
            (client / "AGENTS.md").write_bytes(b"")
        roles_dir = self.home / ".codex/agents"
        roles_dir.mkdir(parents=True)
        retired_role = roles_dir / "explorer.toml"
        retired_bytes = b'name = "explorer"\n'
        retired_role.write_bytes(retired_bytes)
        sync.write_atomic(sync.baseline_path(retired_role), sync.digest(retired_bytes).encode("ascii"))
        personal_role = roles_dir / "personal.toml"
        personal_role.write_bytes(b'name = "personal"\n')

        # Preview (--check) detects pending changes without modifying disk.
        code, diffs, backup_id = sync.plan_and_sync(home=self.home, repo=self.repo, check=True, env=self.env)
        self.assertEqual(code, 1)
        self.assertIsNone(backup_id)
        self.assertFalse((shared / "0-docs").exists())

        # Execute one-step sync (without --enable-global).
        code, diffs, backup_id = sync.plan_and_sync(home=self.home, repo=self.repo, check=False, env=self.env)
        self.assertEqual(code, 0)
        self.assertIsNotNone(backup_id)

        # Verify: 4 managed skills & reviewer.toml present, retired explorer.toml removed, third-party & personal untouched.
        for name in skill_catalog.SKILLS:
            self.assertTrue((shared / name / "SKILL.md").is_file())
        self.assertTrue((roles_dir / "reviewer.toml").is_file())
        self.assertFalse(retired_role.exists())
        self.assertFalse(sync.baseline_path(retired_role).exists())
        self.assertTrue(personal_role.is_file())
        self.assertEqual((third_party / "SKILL.md").read_text(encoding="utf-8"), "official shadcn\n")

        # Verify: blank global AGENTS.md files remained 0 bytes.
        self.assertEqual((self.home / ".codex/AGENTS.md").read_bytes(), b"")
        self.assertEqual((self.home / ".gemini/config/AGENTS.md").read_bytes(), b"")

        # Verify: git-guard.py deployed and global Git hook configured.
        self.assertTrue((self.home / sync.GUARD_REL).is_file())
        active_hook = subprocess.check_output(
            ["git", "config", "--global", "--get", "hook.delivery-judge.command"], env=self.env, text=True
        ).strip()
        self.assertIn("git-guard.py", active_hook)

        # Re-running --check is now completely silent (0 diffs, exit 0).
        code2, diffs2, _ = sync.plan_and_sync(home=self.home, repo=self.repo, check=True, env=self.env)
        self.assertEqual((code2, diffs2), (0, []))

        # Rollback removes the 4 newly installed skills, restores explorer.toml, and keeps third-party/personal untouched.
        assert backup_id is not None
        sync.rollback(backup_id, home=self.home)
        for name in skill_catalog.SKILLS:
            self.assertFalse((shared / name).exists())
        self.assertEqual(retired_role.read_bytes(), retired_bytes)
        self.assertTrue(personal_role.is_file())
        self.assertEqual((third_party / "SKILL.md").read_text(encoding="utf-8"), "official shadcn\n")

    def test_unverified_local_edit_blocks_sync_and_enable_global_is_explicit(self):
        shared = self.home / ".agents/skills"
        edited_skill = shared / "0-docs"
        edited_skill.mkdir(parents=True)
        (edited_skill / "SKILL.md").write_text("user local edits\n", encoding="utf-8")
        sync.write_atomic(sync.baseline_path(edited_skill), ("0" * 64).encode("ascii"))

        with self.assertRaisesRegex(sync.SyncError, "未同步修改"):
            sync.plan_and_sync(home=self.home, repo=self.repo, check=False, env=self.env)
        self.assertEqual((edited_skill / "SKILL.md").read_text(encoding="utf-8"), "user local edits\n")

        # Remove conflicted folder and test --enable-global explicitly populating blank global AGENTS.md.
        shutil.rmtree(edited_skill)
        sync.baseline_path(edited_skill).unlink()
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

    def test_xdg_git_config_supported_and_symlink_rejected_on_linux_layout(self):
        xdg_env = {k: v for k, v in self.env.items() if k != "GIT_CONFIG_GLOBAL"}
        xdg_cfg = self.home / ".config/git/config"
        xdg_cfg.parent.mkdir(parents=True)
        xdg_cfg.write_text("[init]\n\tdefaultBranch = main\n", encoding="utf-8")

        code, _, _ = sync.plan_and_sync(home=self.home, repo=self.repo, check=False, env=xdg_env)
        self.assertEqual(code, 0)
        self.assertFalse((self.home / ".gitconfig").exists())
        self.assertIn("hook \"delivery-judge\"", xdg_cfg.read_text(encoding="utf-8"))
        self.assertEqual(sync.plan_and_sync(home=self.home, repo=self.repo, check=True, env=xdg_env), (0, [], None))

        real_cfg = self.home / "real-gitconfig"
        xdg_cfg.replace(real_cfg)
        xdg_cfg.symlink_to(real_cfg)
        with self.assertRaisesRegex(sync.SyncError, "拒绝写入链接形式的全局 Git 配置"):
            sync.sync_git_hook(self.home, remove=True, env=xdg_env)

    def test_hook_accepts_other_valid_base_python_heals_stale_or_venv_and_blocks_tamper(self):
        alt_bin = self.base / "alt-python/bin"
        alt_bin.mkdir(parents=True)
        alt_py = alt_bin / "python3"
        alt_py.write_text(f'#!/bin/sh\nexec "{sys.executable}" "$@"\n', encoding="utf-8")
        alt_py.chmod(0o755)

        code, _, _ = sync.plan_and_sync(
            home=self.home, repo=self.repo, check=False, env=self.env, python_exe=str(alt_py)
        )
        self.assertEqual(code, 0)
        # Running check under default interpreter accepts existing valid base python without churn.
        self.assertEqual(sync.plan_and_sync(home=self.home, repo=self.repo, check=True, env=self.env), (0, [], None))

        # Turning alt_py into a venv layout or removing it triggers self-heal instead of tamper error.
        (alt_bin.parent / "pyvenv.cfg").write_text("home = /usr/bin\n", encoding="utf-8")
        code_venv, diffs_venv, _ = sync.plan_and_sync(home=self.home, repo=self.repo, check=True, env=self.env)
        self.assertEqual(code_venv, 1)
        self.assertTrue(any("hook.delivery-judge." in d for d in diffs_venv), diffs_venv)

        alt_py.unlink()
        (alt_bin.parent / "pyvenv.cfg").unlink()
        self.assertEqual(sync.plan_and_sync(home=self.home, repo=self.repo, check=False, env=self.env)[0], 0)
        self.assertEqual(sync.plan_and_sync(home=self.home, repo=self.repo, check=True, env=self.env), (0, [], None))

        # Genuine manual tampering is still strictly rejected.
        subprocess.run(
            ["git", "config", "--global", "hook.delivery-judge.command", "echo tampered"],
            env=self.env, check=True,
        )
        with self.assertRaisesRegex(sync.SyncError, "非受管命令"):
            sync.plan_and_sync(home=self.home, repo=self.repo, check=True, env=self.env)


if __name__ == "__main__":
    unittest.main()
