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
            codex.mkdir(parents=True)
            agy.mkdir(parents=True)

            (codex / "AGENTS.md").write_text("old agents", encoding="utf-8")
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
            global_rules = (WORKSPACE / "global" / "AGENTS.md").read_bytes()
            self.assertNotEqual(global_rules, (WORKSPACE / "AGENTS.md").read_bytes())
            for target in (codex / "AGENTS.md", agy / "AGENTS.md"):
                self.assertEqual(target.read_bytes(), global_rules)
            for client in (codex, agy):
                self.assertEqual((client / "hooks" / install_mod.GUARD).read_bytes(),
                                 (WORKSPACE / "hooks" / install_mod.GUARD).read_bytes())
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


if __name__ == "__main__":
    unittest.main()
