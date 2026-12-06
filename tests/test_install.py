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
            plugin = agy / "plugins" / "codex-worker"
            (plugin / "rules").mkdir(parents=True)
            (plugin / "rules" / "AGENTS.md").write_text("old routing", encoding="utf-8")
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
            self.assertEqual((plugin / "AGENTS.md.bak").read_text(encoding="utf-8"), "old routing")
            self.assertFalse((plugin / "rules" / "AGENTS.md.bak").exists())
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

    def test_upgrade_retires_scan_hook_and_preserves_custom_hooks(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            targets = root / "codex", root / "agy", root / "claude"
            install_mod.run_install(*targets)
            manifest = targets[1] / "plugins/codex-worker/hooks.json"
            self.assertFalse(manifest.exists())
            old = {"type": "command", "command": "python -B ./server/scan_guard.py", "timeout": 3}
            custom = {"type": "command", "command": "echo keep"}
            for hooks in ([old, custom], [old]):
                data = {"codex-worker-scan": {"PreToolUse": [{"matcher": "^call_mcp_tool$", "hooks": hooks}]}}
                if custom in hooks:
                    data["unrelated"] = {"Stop": [{"hooks": [custom]}]}
                before = json.dumps(data)
                manifest.write_text(before, encoding="utf-8")
                self.assertEqual(install_mod.run_install(*targets, check=True), 1)
                self.assertEqual(manifest.read_text(encoding="utf-8"), before)
                self.assertEqual(install_mod.run_install(*targets), 0)
                if custom in hooks:
                    data["codex-worker-scan"]["PreToolUse"][0]["hooks"] = [custom]
                    self.assertEqual(json.loads(manifest.read_text(encoding="utf-8")), data)
                else:
                    self.assertFalse(manifest.exists())
                self.assertEqual(install_mod.run_install(*targets, check=True), 0)

    def test_codex_worker_plugin_install_and_generated_mcp_config(self):
        with TemporaryDirectory(prefix="cga-plugin-") as tmp:
            root = Path(tmp)
            codex = root / ".codex"
            agy = root / ".gemini" / "config"
            claude = root / ".claude"
            self.assertEqual(install_mod.run_install(codex, agy, claude, check=True), 1)
            self.assertEqual(install_mod.run_install(codex, agy, claude, check=False), 0)
            self.assertEqual(install_mod.run_install(codex, agy, claude, check=True), 0)

            plug = agy / "plugins" / "codex-worker"
            self.assertTrue((plug / "plugin.json").is_file())
            self.assertTrue((plug / "rules" / "AGENTS.md").is_file())
            self.assertTrue((plug / "server" / "codex_worker_mcp.py").is_file())
            mcp = json.loads((plug / "mcp_config.json").read_text(encoding="utf-8"))
            srv = mcp["mcpServers"]["codex-worker"]
            self.assertEqual(srv["timeoutSeconds"], 600)
            self.assertEqual(Path(srv["args"][1]).resolve(), (plug / "server" / "codex_worker_mcp.py").resolve())

            # Regression: unexpected exception in _handle_message must still send a JSON-RPC error (no hang)
            mcp_spec = importlib.util.spec_from_file_location("codex_worker_mcp_mod", plug / "server" / "codex_worker_mcp.py")
            mcp_mod = importlib.util.module_from_spec(mcp_spec)
            mcp_spec.loader.exec_module(mcp_mod)
            captured = []
            orig_dispatch, orig_write = mcp_mod.dispatch, mcp_mod._write_response
            try:
                mcp_mod.dispatch = lambda m, p: (_ for _ in ()).throw(RuntimeError("boom"))
                mcp_mod._write_response = lambda rid, resp: captured.append((rid, resp))
                mcp_mod._handle_message({"id": 99, "method": "tools/call", "params": {}})
            finally:
                mcp_mod.dispatch, mcp_mod._write_response = orig_dispatch, orig_write
            self.assertEqual(len(captured), 1)
            self.assertEqual(captured[0][0], 99)
            self.assertEqual(captured[0][1]["error"]["code"], -32603)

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
