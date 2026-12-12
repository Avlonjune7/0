import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import tomllib
import unittest

WORKSPACE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("install_mod", WORKSPACE / "scripts" / "install.py")
install_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(install_mod)


class InstallTest(unittest.TestCase):
    def test_default_install_preserves_existing_hooks_and_creates_backups(self):
        with TemporaryDirectory(prefix="cga-install-") as tmp:
            root = Path(tmp)
            codex = root / ".codex"
            agy = root / ".gemini" / "config"
            claude = root / ".claude"
            codex.mkdir(parents=True)
            agy.mkdir(parents=True)
            claude.mkdir(parents=True)

            (codex / "AGENTS.md").write_text("old agents", encoding="utf-8")
            initial_hooks = {
                "hooks": {
                    "Stop": [{
                        "hooks": [
                            {"type": "command", "command": "impeccable hook"},
                            {"type": "command", "command": "echo keep-me"},
                        ]
                    }]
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
            (claude / "settings.json").write_text(json.dumps({"permissions": {"allow": ["Read"]}}), encoding="utf-8")

            # Default mode: should NOT strip impeccable or touch config.toml, but MUST create .bak
            self.assertEqual(install_mod.run_install(codex, agy, claude, check=True, tune_codex=False), 1)
            self.assertEqual(install_mod.run_install(codex, agy, claude, check=False, tune_codex=False), 0)
            self.assertEqual(install_mod.run_install(codex, agy, claude, check=True, tune_codex=False), 0)

            self.assertTrue((codex / "AGENTS.md.bak").is_file())
            self.assertTrue((codex / "hooks.json.bak").is_file())
            global_rules = (WORKSPACE / "global" / "AGENTS.md").read_bytes()
            self.assertNotEqual(global_rules, (WORKSPACE / "AGENTS.md").read_bytes())
            for target in (codex / "AGENTS.md", agy / "AGENTS.md", claude / "CLAUDE.md"):
                self.assertEqual(target.read_bytes(), global_rules)
            self.assertTrue((claude / "hooks" / "git_guard.py").is_file())
            self.assertTrue((codex / "rules" / "default.rules").is_file())
            claude_settings = json.loads((claude / "settings.json").read_text(encoding="utf-8"))
            self.assertEqual(claude_settings["permissions"], {"allow": ["Read"]})
            self.assertEqual(claude_settings["hooks"]["PreToolUse"][0]["matcher"], "Bash")

            hooks_after_default = json.loads((codex / "hooks.json").read_text(encoding="utf-8"))
            self.assertEqual(len(hooks_after_default["hooks"]["Stop"][0]["hooks"]), 2)
            self.assertEqual((codex / "config.toml").read_bytes(), config)

            # The opt-in cleanup keeps sibling hooks and ignores personal config, even in check mode.
            self.assertEqual(install_mod.run_install(codex, agy, claude, check=True, tune_codex=True), 1)
            self.assertEqual(json.loads((codex / "hooks.json").read_bytes()), hooks_after_default)
            self.assertEqual(install_mod.run_install(codex, agy, claude, check=False, tune_codex=True), 0)
            self.assertEqual(install_mod.run_install(codex, agy, claude, check=True, tune_codex=True), 0)
            self.assertFalse((codex / "config.toml.bak").exists())
            self.assertEqual((codex / "config.toml").read_bytes(), config)
            hooks_after_tune = json.loads((codex / "hooks.json").read_text(encoding="utf-8"))
            stop_hooks = hooks_after_tune["hooks"]["Stop"][0]["hooks"]
            self.assertEqual(len(stop_hooks), 1)
            self.assertEqual(stop_hooks[0]["command"], "echo keep-me")

    def test_codex_install_repairs_stale_guard_paths(self):
        with TemporaryDirectory(prefix="guard path ") as tmp:
            root = Path(tmp)
            targets = (root / "codex", root / "agy", root / "claude")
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

    def test_antigravity_install_detects_and_repairs_guard_drift(self):
        with TemporaryDirectory(prefix="cga-install-") as tmp:
            root = Path(tmp)
            codex = root / ".codex"
            agy = root / "Antigravity config"
            claude = root / ".claude"
            install_mod.run_install(codex, agy, claude)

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

                    self.assertEqual(install_mod.run_install(codex, agy, claude, check=True), 1)
                    self.assertEqual(json.loads(hook_path.read_text(encoding="utf-8")), stale)
                    self.assertEqual(install_mod.run_install(codex, agy, claude), 0)
                    self.assertEqual(install_mod.run_install(codex, agy, claude, check=True), 0)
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
            "explorer": ("gpt-6.2-sol", "medium"),
            "worker": ("gpt-6.2-sol", "high"),
            "reviewer": ("gpt-6.3-astra", "high"),
        }
        for name, model_and_effort in expected.items():
            with self.subTest(name=name):
                role = tomllib.loads((WORKSPACE / "agents" / f"{name}.toml").read_text(encoding="utf-8"))
                self.assertEqual(role["name"], name)
                self.assertEqual((role["model"], role["model_reasoning_effort"]), model_and_effort)
                self.assertFalse({"sandbox_mode", "approval_policy", "service_tier"} & role.keys())

    def test_claude_install_detects_and_repairs_guard_drift(self):
        with TemporaryDirectory(prefix="cga-install-") as tmp:
            root = Path(tmp)
            codex = root / ".codex"
            agy = root / ".gemini" / "config"
            claude = root / ".claude"
            # When ~/.claude does not exist, run_install must not create it.
            install_mod.run_install(codex, agy, claude)
            self.assertFalse(claude.exists())

            claude.mkdir(parents=True)
            install_mod.run_install(codex, agy, claude)
            settings_path = claude / "settings.json"
            expected = json.loads(settings_path.read_text(encoding="utf-8"))
            script = (claude / "hooks" / install_mod.GUARD).resolve()
            self.assertEqual(
                expected["hooks"]["PreToolUse"][0]["hooks"][0]["command"],
                f'python "{script.as_posix()}"',
            )

            stale = json.loads(json.dumps(expected))
            stale["hooks"]["PreToolUse"][0]["matcher"] = "Edit"
            stale["hooks"]["PreToolUse"][0]["hooks"][0]["command"] = 'python "old/hooks/git_guard.py"'
            settings_path.write_text(json.dumps(stale), encoding="utf-8")
            self.assertEqual(install_mod.run_install(codex, agy, claude, check=True), 1)
            self.assertEqual(install_mod.run_install(codex, agy, claude), 0)
            self.assertEqual(install_mod.run_install(codex, agy, claude, check=True), 0)
            self.assertEqual(json.loads(settings_path.read_text(encoding="utf-8")), expected)


if __name__ == "__main__":
    unittest.main()
