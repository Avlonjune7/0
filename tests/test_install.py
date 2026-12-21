import importlib.util
import io
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import tomllib
import unittest
from unittest.mock import patch

WORKSPACE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("install_mod", WORKSPACE / "scripts" / "install.py")
install_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(install_mod)


class InstallTest(unittest.TestCase):
    def test_antigravity_agents_only_preserves_codex_opt_out(self):
        with TemporaryDirectory() as tmp:
            codex, agy = Path(tmp) / "codex", Path(tmp) / "agy"
            codex.mkdir()
            blank = codex / "AGENTS.md"
            blank.write_bytes(b"")
            marker = install_mod.baseline_path(blank)
            marker.write_bytes(b"a" * 64)
            items = ["antigravity-agents-md"]
            self.assertEqual(install_mod.run_install(codex, agy, items=items, check=True), 1)
            self.assertFalse(agy.exists())
            self.assertEqual(install_mod.run_install(codex, agy, items=items), 0)
            self.assertEqual(install_mod.run_install(codex, agy, items=items, check=True), 0)
            self.assertEqual((agy / "AGENTS.md").read_bytes(), install_mod.snapshot_global()["global/AGENTS.md"])
            self.assertEqual(blank.read_bytes(), b"")
            self.assertEqual(marker.read_bytes(), b"a" * 64)
            self.assertEqual(set(codex.iterdir()), {blank, marker})

    def test_explicit_revision_must_resolve_to_a_commit(self):
        head = install_mod.resolve_revision()
        self.assertEqual(install_mod.resolve_revision(head), head)
        for bad in ("main", head[:7], "0" * 40):
            with self.subTest(revision=bad), self.assertRaises(install_mod.InstallError):
                install_mod.resolve_revision(bad)

    def test_invalid_baseline_is_preserved_and_atomic_failure_leaves_no_temp(self):
        with TemporaryDirectory() as tmp:
            marker = install_mod.baseline_path(Path(tmp) / "target")
            marker.write_bytes(b"z" * 64)
            with self.assertRaises(install_mod.InstallError):
                install_mod.read_baseline(marker)
            with patch.object(Path, "replace", side_effect=PermissionError("locked")):
                with self.assertRaises(PermissionError):
                    install_mod.save_baseline(marker, "b" * 64)
            self.assertEqual(marker.read_bytes(), b"z" * 64)
            self.assertEqual(list(marker.parent.iterdir()), [marker])

    def test_default_install_preserves_existing_hooks_and_creates_backups(self):
        with TemporaryDirectory(prefix="cga-install-") as tmp:
            root = Path(tmp)
            codex = root / ".codex"
            agy = root / ".gemini" / "config"
            codex.mkdir(parents=True)
            agy.mkdir(parents=True)

            (codex / "AGENTS.md").write_text("old agents", encoding="utf-8")
            install_mod.save_baseline(
                install_mod.baseline_path(codex / "AGENTS.md"),
                install_mod.digest(b"old agents"),
            )
            personal = b'{"hooks":{"Stop":[{"hooks":[{"type":"command","command":"echo keep"}]}]}}'
            (codex / "hooks.json").write_bytes(personal)
            config = (
                b'[plugins."pdf@openai-primary-runtime"]\r\nenabled = true\r\n'
                b'[features]\r\nmemories = true\r\n[features.multi_agent_v2]\r\nenabled = false\r\n'
                b'[memories]\r\nuse_memories = true\r\ngenerate_memories = true\r\n'
                b'[agents]\r\ndefault_subagent_reasoning_effort = "high"\r\n'
            )
            (codex / "config.toml").write_bytes(config)

            self.assertEqual(install_mod.run_install(codex, agy, check=True), 1)
            self.assertEqual((codex / "hooks.json").read_bytes(), personal)
            self.assertEqual(install_mod.run_install(codex, agy, check=False), 0)
            self.assertEqual(install_mod.run_install(codex, agy, check=True), 0)

            self.assertTrue((codex / "AGENTS.md.bak").is_file())
            self.assertFalse((codex / "hooks.json.bak").exists())
            committed = install_mod.snapshot_global()
            global_rules = committed["global/AGENTS.md"]
            self.assertNotEqual(global_rules, (WORKSPACE / "AGENTS.md").read_bytes())
            for target in (codex / "AGENTS.md", agy / "AGENTS.md"):
                self.assertEqual(target.read_bytes(), global_rules)
            self.assertFalse((agy / "hooks.json").exists())
            self.assertEqual((codex / "hooks.json").read_bytes(), personal)
            self.assertTrue((codex / "rules" / "default.rules").is_file())

            self.assertEqual((codex / "config.toml").read_bytes(), config)
            self.assertFalse((codex / "config.toml.bak").exists())

    def test_codex_roles_set_model_and_effort_without_parent_session_overrides(self):
        expected = {
            "explorer": ("gpt-6.3-astra", "low"),
            "worker": ("gpt-6.3-astra", "low"),
            "reviewer": ("gpt-6.3-astra", "high"),
        }
        for name, model_and_effort in expected.items():
            with self.subTest(name=name):
                role = tomllib.loads((WORKSPACE / "agents" / f"{name}.toml").read_text(encoding="utf-8"))
                self.assertEqual(role["name"], name)
                self.assertEqual((role["model"], role["model_reasoning_effort"]), model_and_effort)
                self.assertFalse({"sandbox_mode", "approval_policy", "service_tier"} & role.keys())

    def test_committed_snapshot_scoping_and_local_conflict_protection(self):
        with TemporaryDirectory(prefix="cga-global-snap-") as tmp, patch("sys.stdout", new_callable=io.StringIO) as out:
            root = Path(tmp).resolve()
            repo = root / "repo"
            codex = root / ".codex"
            agy = root / ".gemini" / "config"
            repo.mkdir()
            codex.mkdir()
            agy.mkdir(parents=True)

            def git(*args):
                return subprocess.check_output(
                    ["git", "-C", str(repo), *args], stderr=subprocess.PIPE
                ).strip().decode()

            def write_repo(rel, text):
                path = repo / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")

            git("init")
            git("config", "user.name", "Fixture")
            git("config", "user.email", "fixture@example.invalid")
            write_repo("global/AGENTS.md", "rules v1\n")
            write_repo("agents/worker.toml", 'name = "worker"\nversion = 1\n')
            write_repo("agents/explorer.toml", 'name = "explorer"\nversion = 1\n')
            write_repo("rules/default.rules", "rule v1\n")
            git("add", ".")
            git("commit", "-m", "v1")
            rev1 = git("rev-parse", "HEAD")

            personal_hooks = {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "echo keep"}]}]}}
            (codex / "hooks.json").write_text(json.dumps(personal_hooks), encoding="utf-8")
            self.assertEqual(install_mod.run_install(codex, agy, revision=rev1, repo=repo), 0)

            write_repo("global/AGENTS.md", "rules v2\n")
            write_repo("agents/worker.toml", 'name = "worker"\nversion = 2\n')
            git("add", "global/AGENTS.md", "agents/worker.toml")
            git("commit", "-m", "v2")
            rev2 = git("rev-parse", "HEAD")

            # Uncommitted drafts in working tree must never be installed.
            write_repo("agents/worker.toml", 'name = "worker"\nversion = 999\n')
            write_repo("agents/explorer.toml", 'name = "explorer"\nversion = 999\n')
            # Local personal edit on codex AGENTS.md must be preserved as CONFLICT.
            (codex / "AGENTS.md").write_text("personal codex rules\n", encoding="utf-8")

            # Scoped sync of agents/worker.toml only installs committed v2, leaving AGENTS.md & explorer untouched.
            self.assertEqual(
                install_mod.run_install(codex, agy, revision=rev2, items=["agents/worker.toml"], repo=repo), 0
            )
            self.assertEqual((codex / "agents" / "worker.toml").read_text(encoding="utf-8"), 'name = "worker"\nversion = 2\n')
            self.assertEqual((codex / "agents" / "explorer.toml").read_text(encoding="utf-8"), 'name = "explorer"\nversion = 1\n')
            self.assertEqual((codex / "AGENTS.md").read_text(encoding="utf-8"), "personal codex rules\n")

            # Full sync at rev2 preserves local edit in codex/AGENTS.md as CONFLICT while updating agy/AGENTS.md.
            self.assertEqual(install_mod.run_install(codex, agy, revision=rev2, repo=repo), 1)
            self.assertIn("CONFLICT", out.getvalue())
            self.assertEqual((codex / "AGENTS.md").read_text(encoding="utf-8"), "personal codex rules\n")
            self.assertEqual((agy / "AGENTS.md").read_text(encoding="utf-8"), "rules v2\n")
            self.assertEqual(
                json.loads((codex / "hooks.json").read_text(encoding="utf-8"))["hooks"]["Stop"],
                personal_hooks["hooks"]["Stop"],
            )

            # First-time migration without baseline: unknown content conflicts, matching --base migrates cleanly.
            worker_dst = codex / "agents" / "worker.toml"
            install_mod.baseline_path(worker_dst).unlink()
            worker_dst.write_text('name = "worker"\nversion = 1\n', encoding="utf-8")
            self.assertEqual(install_mod.run_install(codex, agy, revision=rev2, items=["agents/worker.toml"], repo=repo), 1)
            self.assertEqual(worker_dst.read_text(encoding="utf-8"), 'name = "worker"\nversion = 1\n')
            self.assertEqual(
                install_mod.run_install(codex, agy, revision=rev2, items=["agents/worker.toml"], base=rev1, repo=repo), 0
            )
            self.assertEqual(worker_dst.read_text(encoding="utf-8"), 'name = "worker"\nversion = 2\n')


if __name__ == "__main__":
    unittest.main()
