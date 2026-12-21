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

    def test_guard_conflict_skips_hook_merge_for_affected_client(self):
        for index in (0, 1):
            with self.subTest(client=index), TemporaryDirectory() as tmp, patch("sys.stdout", new_callable=io.StringIO) as out:
                clients = (Path(tmp) / "codex", Path(tmp) / "agy")
                blocked, other = clients[index], clients[1 - index]
                guard = blocked / "hooks" / install_mod.GUARD
                guard.parent.mkdir(parents=True)
                guard.write_bytes(b"# local changes")
                hooks = blocked / "hooks.json"
                if index == 1:
                    hooks.write_bytes(b'{"git-guard":{"enabled":false}}')

                for check in (True, False):
                    self.assertEqual(install_mod.run_install(*clients, items=["git-guard"], check=check), 1)
                    self.assertNotIn(f"+ updated {hooks}", out.getvalue())
                    self.assertEqual(guard.read_bytes(), b"# local changes")
                    if index == 1:
                        self.assertEqual(hooks.read_bytes(), b'{"git-guard":{"enabled":false}}')
                    else:
                        self.assertFalse(hooks.exists())
                    self.assertEqual((other / "hooks.json").exists(), not check)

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
            initial_hooks = {
                "hooks": {
                    "Stop": [{
                        "hooks": [
                            {"type": "command", "command": "echo first"},
                            {"type": "command", "command": "echo keep-me"},
                        ]
                    }],
                    "PostToolUse": [{"hooks": [{"type": "command", "command": "echo after"}]}],
                }
            }
            (codex / "hooks.json").write_text(json.dumps(initial_hooks), encoding="utf-8")
            config = (
                b'[plugins."pdf@openai-primary-runtime"]\r\nenabled = true\r\n'
                b'[features]\r\nmemories = true\r\n[features.multi_agent_v2]\r\nenabled = false\r\n'
                b'[memories]\r\nuse_memories = true\r\ngenerate_memories = true\r\n'
                b'[agents]\r\ndefault_subagent_reasoning_effort = "high"\r\n'
            )
            (codex / "config.toml").write_bytes(config)

            self.assertEqual(install_mod.run_install(codex, agy, check=True), 1)
            self.assertEqual(json.loads((codex / "hooks.json").read_bytes()), initial_hooks)
            self.assertEqual(install_mod.run_install(codex, agy, check=False), 0)
            self.assertEqual(install_mod.run_install(codex, agy, check=True), 0)

            self.assertTrue((codex / "AGENTS.md.bak").is_file())
            self.assertTrue((codex / "hooks.json.bak").is_file())
            committed = install_mod.snapshot_global()
            global_rules = committed["global/AGENTS.md"]
            self.assertNotEqual(global_rules, (WORKSPACE / "AGENTS.md").read_bytes())
            for target in (codex / "AGENTS.md", agy / "AGENTS.md"):
                self.assertEqual(target.read_bytes(), global_rules)
            for client in (codex, agy):
                self.assertEqual((client / "hooks" / install_mod.GUARD).read_bytes(),
                                 committed[f"hooks/{install_mod.GUARD}"])
            self.assertTrue((codex / "rules" / "default.rules").is_file())

            installed = json.loads((codex / "hooks.json").read_bytes())["hooks"]
            for event, handlers in initial_hooks["hooks"].items():
                self.assertEqual(installed[event], handlers)
            self.assertEqual(json.loads((codex / "hooks.json.bak").read_bytes()), initial_hooks)
            self.assertEqual((codex / "config.toml").read_bytes(), config)
            self.assertFalse((codex / "config.toml.bak").exists())

    def test_codex_install_repairs_stale_guard_paths(self):
        with TemporaryDirectory(prefix="guard path ") as tmp:
            root = Path(tmp)
            targets = (root / "codex", root / "agy")
            install_mod.run_install(*targets)
            path = targets[0] / "hooks.json"
            expected = json.loads(path.read_text(encoding="utf-8"))
            handlers = expected["hooks"]["PreToolUse"][0]["hooks"]
            handlers.insert(0, {"type": "command", "command": "python custom_git_guard.py"})
            for key in ("command", "commandWindows"):
                with self.subTest(key=key):
                    stale = json.loads(json.dumps(expected))
                    stale["hooks"]["PreToolUse"][0]["hooks"][1][key] = 'python "old profile/hooks/git_guard.py"'
                    before = json.dumps(stale).encode()
                    path.write_bytes(before)
                    self.assertEqual(install_mod.run_install(*targets, check=True), 1)
                    self.assertEqual(path.read_bytes(), before)
                    self.assertEqual(install_mod.run_install(*targets), 0)
                    self.assertEqual(json.loads(path.read_text(encoding="utf-8")), expected)
                    self.assertEqual(install_mod.run_install(*targets, check=True), 0)

    def test_codex_guard_repair_keeps_personal_matcher_and_custom_settings(self):
        personal = [{"command": "echo first"}, {"command": "echo second"}]
        guard = {"commandWindows": "python hooks/git_guard.py", "timeout": 9, "statusMessage": "custom"}
        group = {"matcher": "Bash", "hooks": [personal[0], guard, personal[1]]}
        other = {"matcher": "Read", "hooks": [{"command": "echo unrelated"}]}
        data = {"hooks": {"PreToolUse": [group, other]}}
        self.assertTrue(install_mod.codex_hooks(data))
        siblings, repaired, untouched = data["hooks"]["PreToolUse"]
        self.assertEqual(siblings, {"matcher": "Bash", "hooks": personal})
        self.assertEqual(untouched, other)
        self.assertEqual(repaired["matcher"], "Bash|shell|exec_command|local_shell|exec|code_mode_exec")
        handler, = repaired["hooks"]
        self.assertEqual(handler["timeout"], 9)
        self.assertEqual(handler["statusMessage"], "custom")
        self.assertFalse(install_mod.codex_hooks(data))

    def test_antigravity_install_detects_and_repairs_guard_drift(self):
        with TemporaryDirectory(prefix="cga-install-") as tmp:
            root = Path(tmp)
            codex = root / ".codex"
            agy = root / "Antigravity config"
            install_mod.run_install(codex, agy)

            hook_path = agy / "hooks.json"
            expected = json.loads(hook_path.read_text(encoding="utf-8"))["git-guard"]
            command = expected["PreToolUse"][0]["hooks"][0]["command"]
            script = (agy / "hooks" / install_mod.GUARD).resolve()
            self.assertEqual(command, f'python "{script.as_posix()}" --agy')

            unrelated = {"Stop": [{"command": "echo keep-me"}]}
            for field, value in (
                ("enabled", False),
                ("matcher", "view_file"),
                ("command", "python hooks/git_guard.py --agy"),
            ):
                with self.subTest(field=field):
                    group = json.loads(json.dumps(expected))
                    if field == "enabled":
                        group[field] = value
                    elif field == "matcher":
                        group["PreToolUse"][0][field] = value
                    else:
                        group["PreToolUse"][0]["hooks"][0][field] = value
                    stale = {"git-guard": group, "keep-me": unrelated}
                    hook_path.write_text(json.dumps(stale), encoding="utf-8")

                    self.assertEqual(install_mod.run_install(codex, agy, check=True), 1)
                    self.assertEqual(json.loads(hook_path.read_text(encoding="utf-8")), stale)
                    self.assertEqual(install_mod.run_install(codex, agy), 0)
                    self.assertEqual(install_mod.run_install(codex, agy, check=True), 0)
                    self.assertEqual(
                        json.loads(hook_path.read_text(encoding="utf-8")),
                        {"git-guard": expected, "keep-me": unrelated},
                    )

    def test_antigravity_guard_repair_preserves_other_handlers_in_the_same_group(self):
        guard_event = {
            "matcher": "view_file",
            "hooks": [{"command": "echo sibling"}, {"command": "python hooks/git_guard.py --agy"}],
        }
        custom_event = {"matcher": "grep_search", "hooks": [{"command": "echo unrelated"}]}
        custom_stop = [{"command": "echo stop"}]
        data = {"git-guard": {"PreToolUse": [guard_event, custom_event], "Stop": custom_stop}}

        self.assertTrue(install_mod.agy_hooks(data))
        group = data["git-guard"]
        sibling, guard, unrelated = group["PreToolUse"]
        self.assertEqual(sibling, {"matcher": "view_file", "hooks": [{"command": "echo sibling"}]})
        self.assertEqual(guard["matcher"], "run_command")
        self.assertIn(install_mod.AGY.resolve().as_posix(), guard["hooks"][0]["command"])
        self.assertEqual(unrelated, custom_event)
        self.assertEqual(group["Stop"], custom_stop)
        self.assertFalse(install_mod.agy_hooks(data))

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
            write_repo("hooks/git_guard.py", "print('v1')\n")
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
