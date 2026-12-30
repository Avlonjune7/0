"""Test audit_skills.py zero-coupling rules and sync.py one-step sync, retirement, hook migration, and rollback."""

import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from scripts import audit_skills, skill_catalog, sync

WORKSPACE = Path(__file__).resolve().parents[1]


def make_synthetic_repo(repo: Path) -> None:
    """Create a lightweight valid v2 repository layout without copying 225 UI blueprints."""
    (repo / "scripts").mkdir(parents=True)
    for name in ("guard.py", "check_links.py", "skill_catalog.py", "audit_skills.py", "sync.py"):
        shutil.copyfile(WORKSPACE / "scripts" / name, repo / "scripts" / name)
    (repo / "scripts/verify.py").write_text("import sys\nsys.exit(0)\n", encoding="utf-8")

    (repo / "global").mkdir()
    (repo / "global/AGENTS.md").write_text("## 个人全局指引\n\n- 简体中文结论先行。\n", encoding="utf-8")
    (repo / "AGENTS.md").write_text("# 维护规程\n\n参见 [README](README.md) 与 [全局](global/AGENTS.md)。\n", encoding="utf-8")
    (repo / "README.md").write_text("# 0 工作台\n\n参见 [0-docs](skills/0-docs/SKILL.md)。\n", encoding="utf-8")
    (repo / "evals").mkdir()
    (repo / "evals/triggers.md").write_text("# 回归\n", encoding="utf-8")

    (repo / "agents").mkdir()
    for role in ("explorer.toml", "reviewer.toml", "worker.toml"):
        shutil.copyfile(WORKSPACE / "agents" / role, repo / "agents" / role)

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


class AuditAndSyncTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory(prefix="zero-v2-")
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

    def test_sync_retires_legacy_6_skills_preserves_blank_global_migrates_hook_and_rolls_back(self):
        shared = self.home / ".agents/skills"
        # Seed all 6 v1 legacy skills with valid baselines + 1 third-party skill (shadcn).
        for legacy in skill_catalog.LEGACY_SKILLS:
            ldir = shared / legacy
            ldir.mkdir(parents=True)
            (ldir / "SKILL.md").write_text(f"legacy {legacy}\n", encoding="utf-8")
            fp = sync.fingerprint(sync.read_tree(ldir))
            sync.write_atomic(sync.baseline_path(ldir), fp.encode("ascii"))
        third_party = shared / "shadcn"
        third_party.mkdir(parents=True)
        (third_party / "SKILL.md").write_text("official shadcn\n", encoding="utf-8")

        # Seed blank global AGENTS.md in both clients (matching user's live opt-out setup).
        for client in (self.home / ".codex", self.home / ".gemini/config"):
            client.mkdir(parents=True)
            (client / "AGENTS.md").write_bytes(b"")

        # Seed legacy Git hook pointing to old me-tools/scripts/judge.py and legacy client hooks.json.
        old_cmd = sync.hook_command(self.home / ".agents/skills/me-tools/scripts/judge.py", "auto-commit")
        subprocess.run(["git", "config", "--global", "hook.delivery-judge.command", old_cmd], env=self.env, check=True)
        subprocess.run(["git", "config", "--global", "hook.delivery-judge.event", "prepare-commit-msg"], env=self.env, check=True)
        codex_legacy_hook = sync._legacy_client_config(
            sync.hook_command(self.home / ".codex/skills/me-tools/scripts/judge.py", "hook"), "codex"
        )
        codex_legacy_hook["hooks"]["Stop"].append({"hooks": [{"type": "command", "command": "personal-hook"}]})
        (self.home / ".codex/hooks.json").write_text(json.dumps(codex_legacy_hook), encoding="utf-8")

        # Preview (--check) detects pending changes without modifying disk.
        code, diffs, backup_id = sync.plan_and_sync(home=self.home, repo=self.repo, check=True, env=self.env)
        self.assertEqual(code, 1)
        self.assertIsNone(backup_id)
        self.assertTrue((shared / "me-tools").is_dir())

        # Execute one-step sync (without --enable-global).
        code, diffs, backup_id = sync.plan_and_sync(home=self.home, repo=self.repo, check=False, env=self.env)
        self.assertEqual(code, 0)
        self.assertIsNotNone(backup_id)

        # Verify: 4 new skills present, 6 legacy skills retired, third-party shadcn untouched.
        for name in skill_catalog.SKILLS:
            self.assertTrue((shared / name / "SKILL.md").is_file())
        for legacy in skill_catalog.LEGACY_SKILLS:
            self.assertFalse((shared / legacy).exists())
            self.assertFalse(sync.baseline_path(shared / legacy).exists())
        self.assertEqual((third_party / "SKILL.md").read_text(encoding="utf-8"), "official shadcn\n")

        # Verify: blank global AGENTS.md files remained 0 bytes!
        self.assertEqual((self.home / ".codex/AGENTS.md").read_bytes(), b"")
        self.assertEqual((self.home / ".gemini/config/AGENTS.md").read_bytes(), b"")

        # Verify: legacy client hook retired while personal hook preserved, Git global hook migrated to git-guard.py.
        hooks_after = json.loads((self.home / ".codex/hooks.json").read_text(encoding="utf-8"))
        self.assertEqual(hooks_after, {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "personal-hook"}]}]}})
        self.assertTrue((self.home / sync.GUARD_REL).is_file())
        active_hook = subprocess.check_output(
            ["git", "config", "--global", "--get", "hook.delivery-judge.command"], env=self.env, text=True
        ).strip()
        self.assertIn("git-guard.py", active_hook)

        # Re-running --check is now completely silent (0 diffs, exit 0)!
        code2, diffs2, _ = sync.plan_and_sync(home=self.home, repo=self.repo, check=True, env=self.env)
        self.assertEqual((code2, diffs2), (0, []))

        # Rollback restores all 6 legacy skills & removes the 4 new skills cleanly!
        assert backup_id is not None
        sync.rollback(backup_id, home=self.home)
        for legacy in skill_catalog.LEGACY_SKILLS:
            self.assertEqual((shared / legacy / "SKILL.md").read_text(encoding="utf-8"), f"legacy {legacy}\n")
        for name in skill_catalog.SKILLS:
            self.assertFalse((shared / name).exists())
        self.assertEqual((third_party / "SKILL.md").read_text(encoding="utf-8"), "official shadcn\n")

    def test_unverified_local_edit_blocks_sync_and_enable_global_is_explicit(self):
        shared = self.home / ".agents/skills"
        edited_legacy = shared / "me-docs"
        edited_legacy.mkdir(parents=True)
        (edited_legacy / "SKILL.md").write_text("user local edits\n", encoding="utf-8")
        sync.write_atomic(sync.baseline_path(edited_legacy), ("0" * 64).encode("ascii"))

        with self.assertRaisesRegex(sync.SyncError, "未同步修改"):
            sync.plan_and_sync(home=self.home, repo=self.repo, check=False, env=self.env)
        self.assertEqual((edited_legacy / "SKILL.md").read_text(encoding="utf-8"), "user local edits\n")

        # Remove conflicted folder and test --enable-global explicitly populating blank global AGENTS.md.
        shutil.rmtree(edited_legacy)
        sync.baseline_path(edited_legacy).unlink()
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


if __name__ == "__main__":
    unittest.main()
