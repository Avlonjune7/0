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
            (codex / "config.toml").write_text('[plugins."pdf@openai-primary-runtime"]\nenabled = true\n', encoding="utf-8")

            # Default mode: should NOT strip impeccable or touch config.toml, but MUST create .bak
            self.assertEqual(install_mod.run_install(codex, agy, claude, check=True, tune_codex=False), 1)
            self.assertEqual(install_mod.run_install(codex, agy, claude, check=False, tune_codex=False), 0)
            self.assertEqual(install_mod.run_install(codex, agy, claude, check=True, tune_codex=False), 0)

            self.assertTrue((codex / "AGENTS.md.bak").is_file())
            self.assertTrue((codex / "hooks.json.bak").is_file())
            self.assertTrue((claude / "CLAUDE.md").is_file())
            self.assertTrue((codex / "rules" / "default.rules").is_file())

            hooks_after_default = json.loads((codex / "hooks.json").read_text(encoding="utf-8"))
            self.assertEqual(len(hooks_after_default["hooks"]["Stop"][0]["hooks"]), 2)
            self.assertIn("enabled = true", (codex / "config.toml").read_text(encoding="utf-8"))

            # --tune-codex mode: strips only the impeccable inner hook (keeps echo keep-me) and tunes config.toml
            self.assertEqual(install_mod.run_install(codex, agy, claude, check=False, tune_codex=True), 0)
            self.assertTrue((codex / "config.toml.bak").is_file())
            hooks_after_tune = json.loads((codex / "hooks.json").read_text(encoding="utf-8"))
            stop_hooks = hooks_after_tune["hooks"]["Stop"][0]["hooks"]
            self.assertEqual(len(stop_hooks), 1)
            self.assertEqual(stop_hooks[0]["command"], "echo keep-me")

            cfg_after = (codex / "config.toml").read_text(encoding="utf-8")
            parsed = tomllib.loads(cfg_after)
            self.assertFalse(parsed["plugins"]["pdf@openai-primary-runtime"]["enabled"])
            self.assertTrue(parsed["features"]["multi_agent_v2"])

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

    def test_tune_codex_preserves_nested_feature_subtable_without_toml_conflict(self):
        nested_toml = (
            "[features]\n"
            "fast_mode = true\n\n"
            "[features.multi_agent_v2]\n"
            "enabled = false\n"
            'usage_hint_text = "custom hint"\n'
        )
        tuned = install_mod.tune_codex_config(nested_toml)
        parsed = tomllib.loads(tuned)
        self.assertEqual(parsed["features"]["multi_agent_v2"]["enabled"], True)
        self.assertEqual(parsed["features"]["multi_agent_v2"]["usage_hint_text"], "custom hint")
        self.assertEqual(parsed["features"]["memories"], False)


if __name__ == "__main__":
    unittest.main()
