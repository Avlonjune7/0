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
spec = importlib.util.spec_from_file_location("deploy_global_mod", WORKSPACE / "scripts" / "deploy.py")
install_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(install_mod)


def worktree_global(*_args, **_kwargs) -> dict[str, bytes]:
    files = {"global/AGENTS.md": (WORKSPACE / "global" / "AGENTS.md").read_bytes()}
    for role in sorted((WORKSPACE / "agents").glob("*.toml")):
        files[f"agents/{role.name}"] = role.read_bytes()
    return files


class InstallTest(unittest.TestCase):
    def test_explicit_reactivation_preserves_personal_edits_and_reinstates_tracking(self):
        with TemporaryDirectory() as tmp, patch("sys.stdout", new_callable=io.StringIO):
            clients = Path(tmp) / "codex", Path(tmp) / "agy"
            old = [b"", b"\xef\xbb\xbf\r\n"]
            paths = [folder / "AGENTS.md" for folder in clients]
            for path, initial in zip(paths, old, strict=True):
                path.parent.mkdir()
                path.write_bytes(initial)
                install_mod.baseline_path(path).write_bytes(b"a" * 64)
            files = {"global/AGENTS.md": b"chosen version\n"}
            def sync(check=False):
                return install_mod.deploy_global(*clients, items=["agents-md"], enable_global=True,
                                                 check=check, read_global=lambda *_: files)
            self.assertEqual(sync(check=True), 1)
            self.assertEqual([p.read_bytes() for p in paths], old)
            self.assertEqual(sync(), 0)
            self.assertEqual(sync(check=True), 0)
            for path in paths:
                self.assertEqual(path.read_bytes(), files["global/AGENTS.md"])
                self.assertEqual(install_mod.read_baseline(install_mod.baseline_path(path)),
                                 install_mod.digest(path.read_bytes()))
            paths[1].write_bytes(b"personal change")
            self.assertEqual(sync(), 1)
            self.assertEqual(paths[1].read_bytes(), b"personal change")

    def test_unverified_one_line_instructions_are_never_overwritten_by_explicit_enable(self):
        with TemporaryDirectory() as tmp, patch("sys.stdout", new_callable=io.StringIO) as out:
            clients = Path(tmp) / "codex", Path(tmp) / "agy"
            paths = [folder / "AGENTS.md" for folder in clients]
            guides = [b"See local guidance.\n", b"See local guidance."]
            for path, guide in zip(paths, guides, strict=True):
                path.parent.mkdir()
                path.write_bytes(guide)
                install_mod.baseline_path(path).write_bytes(b"b" * 64)
            files = {"global/AGENTS.md": b"consolidated rules\n"}
            sync = install_mod.deploy_global
            with patch.object(install_mod, "snapshot_global", return_value=files):
                for items in (None, ["agents-md"], ["global/AGENTS.md"]):
                    for check in (True, False):
                        with self.subTest(items=items, check=check):
                            out.seek(0)
                            out.truncate()
                            self.assertEqual(sync(*clients, items=items, check=check), 1)
                            self.assertEqual(out.getvalue().count("CONFLICT"), len(paths))
                            self.assertEqual([p.read_bytes() for p in paths], guides)
                            for path in paths:
                                self.assertEqual(install_mod.baseline_path(path).read_bytes(), b"b" * 64)

    def test_default_sync_preserves_both_codex_and_antigravity_agents_opt_out(self):
        with TemporaryDirectory() as tmp, patch.object(install_mod, "snapshot_global", side_effect=worktree_global):
            codex, agy = Path(tmp) / "codex", Path(tmp) / "agy"
            codex.mkdir()
            agy.mkdir()
            for folder in (codex, agy):
                blank = folder / "AGENTS.md"
                blank.write_bytes(b"")
                install_mod.baseline_path(blank).write_bytes(b"a" * 64)
            self.assertEqual(install_mod.deploy_global(codex, agy, check=True), 1)
            self.assertEqual(install_mod.deploy_global(codex, agy), 0)
            self.assertEqual(install_mod.deploy_global(codex, agy, check=True), 0)
            self.assertEqual((codex / "AGENTS.md").read_bytes(), b"")
            self.assertEqual((agy / "AGENTS.md").read_bytes(), b"")
            self.assertFalse((codex / "rules").exists())
            for name in ("explorer", "worker", "reviewer"):
                rel = f"agents/{name}.toml"
                self.assertEqual((codex / rel).read_bytes(), (WORKSPACE / rel).read_bytes())
                self.assertFalse((agy / rel).exists())

    def test_explicit_agents_md_creates_missing_but_preserves_blank(self):
        with TemporaryDirectory() as tmp:
            codex, agy = Path(tmp) / "codex", Path(tmp) / "agy"
            codex.mkdir()
            blank = codex / "AGENTS.md"
            blank.write_bytes(b"")
            marker = install_mod.baseline_path(blank)
            marker.write_bytes(b"a" * 64)
            items = ["agents-md"]
            self.assertEqual(install_mod.deploy_global(codex, agy, items=items, check=True), 1)
            self.assertFalse(agy.exists())
            self.assertEqual(install_mod.deploy_global(codex, agy, items=items), 0)
            self.assertEqual(install_mod.deploy_global(codex, agy, items=items, check=True), 0)
            self.assertEqual((agy / "AGENTS.md").read_bytes(), install_mod.snapshot_global()["global/AGENTS.md"])
            self.assertEqual(blank.read_bytes(), b"")
            self.assertEqual(marker.read_bytes(), b"a" * 64)
            self.assertEqual(set(codex.iterdir()), {blank, marker})

    def test_enabled_agents_sync_both_clients_and_preserve_opt_out_and_edits(self):
        with TemporaryDirectory() as tmp, patch("sys.stdout", new_callable=io.StringIO) as out:
            clients = Path(tmp) / "codex", Path(tmp) / "agy"
            paths = [folder / "AGENTS.md" for folder in clients]
            files = {"global/AGENTS.md": b"initial\n"}
            with patch.object(install_mod, "snapshot_global", return_value=files):
                self.assertEqual(install_mod.deploy_global(*clients), 0)
                self.assertFalse(any(path.exists() for path in paths))
                for path in paths:
                    path.parent.mkdir()
                    path.write_bytes(b"initial\r\n")
                self.assertEqual(install_mod.deploy_global(*clients, check=True), 0)
                self.assertFalse(any(install_mod.baseline_path(path).exists() for path in paths))
                self.assertEqual(install_mod.deploy_global(*clients), 0)
                files["global/AGENTS.md"] = b"updated\n"
                self.assertEqual(install_mod.deploy_global(*clients, check=True), 1)
                for path in paths:
                    self.assertIn(f"~ {path}", out.getvalue())
                    self.assertEqual(path.read_bytes(), b"initial\r\n")
                self.assertEqual(install_mod.deploy_global(*clients, items=["roles"]), 0)
                self.assertTrue(all(path.read_bytes() == b"initial\r\n" for path in paths))
                self.assertEqual(install_mod.deploy_global(*clients), 0)
                self.assertTrue(all(path.read_bytes() == b"updated\n" for path in paths))
                paths[0].write_bytes(b"personal")
                paths[1].write_bytes(b" \r\n")
                for items in (None, ["agents-md"]):
                    self.assertEqual(install_mod.deploy_global(*clients, items=items), 1)
                    self.assertEqual(paths[0].read_bytes(), b"personal")
                    self.assertEqual(paths[1].read_bytes(), b" \r\n")
                self.assertIn("CONFLICT", out.getvalue())

    def test_agents_optional_final_newline_preserves_local_bytes_and_allows_upgrade(self):
        files = {"global/AGENTS.md": b"first\nlast\n"}
        with TemporaryDirectory() as tmp, patch.object(install_mod, "snapshot_global", return_value=files):
            clients = Path(tmp) / "codex", Path(tmp) / "agy"
            paths = [folder / "AGENTS.md" for folder in clients]
            sync = install_mod.deploy_global
            self.assertEqual(sync(*clients, items=["agents-md"]), 0)
            for source, local in ((b"first\nlast\n", b"first\r\nlast"),
                                  (b"next", b"next\r\n")):
                with self.subTest(source=source):
                    files["global/AGENTS.md"] = source
                    self.assertEqual(sync(*clients), 0)
                    for path in paths:
                        path.write_bytes(local)
                    self.assertEqual(sync(*clients, check=True), 0)
                    self.assertEqual(sync(*clients), 0)
                    for path in paths:
                        self.assertEqual(path.read_bytes(), local)
                        self.assertEqual(install_mod.read_baseline(install_mod.baseline_path(path)),
                                         install_mod.digest(source))
            files["global/AGENTS.md"] = b"updated\n"
            self.assertEqual(sync(*clients, check=True, pending_ok=True), 0)
            self.assertEqual(sync(*clients), 0)
            self.assertTrue(all(path.read_bytes() == b"updated\n" for path in paths))

    def test_optional_final_newline_does_not_hide_edits_or_apply_to_roles(self):
        files = {"global/AGENTS.md": b"rules\n", "agents/worker.toml": b"role\n"}
        with TemporaryDirectory() as tmp, patch.object(install_mod, "snapshot_global", return_value=files):
            codex, agy = Path(tmp) / "codex", Path(tmp) / "agy"
            sync = install_mod.deploy_global
            self.assertEqual(sync(codex, agy, items=["agents-md", "roles"]), 0)
            for name, local in (("AGENTS.md", b"rules\n\n"), ("AGENTS.md", b"rules "),
                                ("AGENTS.md", b"edited"), ("agents/worker.toml", b"role")):
                with self.subTest(local=local):
                    path = codex / name
                    original = path.read_bytes()
                    path.write_bytes(local)
                    self.assertEqual(sync(codex, agy, check=True, pending_ok=True), 1)
                    self.assertEqual(sync(codex, agy), 1)
                    self.assertEqual(path.read_bytes(), local)
                    path.write_bytes(original)

    def test_explicit_revision_must_resolve_to_a_commit(self):
        head = install_mod.resolve_revision()
        self.assertEqual(install_mod.resolve_revision(head), head)
        for bad in ("main", head[:7], "0" * 40):
            with self.subTest(revision=bad), self.assertRaises(install_mod.DeployError):
                install_mod.resolve_revision(bad)

    def test_invalid_baseline_is_preserved_and_atomic_failure_leaves_no_temp(self):
        with TemporaryDirectory() as tmp:
            marker = install_mod.baseline_path(Path(tmp) / "target")
            marker.write_bytes(b"z" * 64)
            with self.assertRaises(install_mod.DeployError):
                install_mod.read_baseline(marker)
            with patch.object(Path, "replace", side_effect=PermissionError("locked")):
                with self.assertRaises(PermissionError):
                    install_mod.save_baseline(marker, "b" * 64)
            self.assertEqual(marker.read_bytes(), b"z" * 64)
            self.assertEqual(list(marker.parent.iterdir()), [marker])

    def test_default_install_preserves_personal_files(self):
        with TemporaryDirectory(prefix="cga-install-") as tmp:
            root = Path(tmp)
            codex = root / ".codex"
            agy = root / ".gemini" / "config"
            codex.mkdir(parents=True)
            agy.mkdir(parents=True)

            (codex / "AGENTS.md").write_bytes(b"")
            (agy / "AGENTS.md").write_bytes(b"")
            personal = b'{"hooks":{"Stop":[{"hooks":[{"type":"command","command":"echo keep"}]}]}}'
            (codex / "hooks.json").write_bytes(personal)
            config = b'[features]\r\nmemories = true\r\n'
            (codex / "config.toml").write_bytes(config)
            local_policy = codex / "rules" / "default.rules"
            local_policy.parent.mkdir()
            local_policy.write_bytes(b"personal")

            self.assertEqual(install_mod.deploy_global(codex, agy, check=True), 1)
            self.assertEqual((codex / "hooks.json").read_bytes(), personal)
            self.assertEqual(install_mod.deploy_global(codex, agy, check=False), 0)
            self.assertEqual(install_mod.deploy_global(codex, agy, check=True), 0)

            self.assertEqual((codex / "AGENTS.md").read_bytes(), b"")
            self.assertEqual((agy / "AGENTS.md").read_bytes(), b"")
            self.assertFalse((agy / "hooks.json").exists())
            self.assertEqual((codex / "hooks.json").read_bytes(), personal)
            self.assertEqual(local_policy.read_bytes(), b"personal")
            self.assertFalse(install_mod.baseline_path(local_policy).exists())
            self.assertEqual((codex / "config.toml").read_bytes(), config)

    def test_removed_global_items_do_not_partially_sync(self):
        for item in ("rules", "rules/default.rules", "project-guide", "agents/unknown.toml"):
            argv = ["deploy", "--check", "--skill", "me-tools", "--global-item", item]
            with self.subTest(item=item), patch("sys.argv", argv), \
                    patch.object(install_mod, "snapshot_global", side_effect=worktree_global), \
                    patch.object(install_mod, "deploy") as sync, \
                    patch.object(install_mod, "deploy_global") as glob, \
                    patch("sys.stdout", new_callable=io.StringIO) as out:
                self.assertEqual(install_mod.main(), 1)
                self.assertIn("unknown global item", out.getvalue())
                sync.assert_not_called()
                glob.assert_not_called()

    def test_codex_roles_inherit_model_and_set_effort_without_parent_session_overrides(self):
        expected = {"explorer": "low", "worker": "low", "reviewer": "high"}
        self.assertEqual({p.stem for p in (WORKSPACE / "agents").glob("*.toml")}, set(expected))
        for name, effort in expected.items():
            with self.subTest(name=name):
                role = tomllib.loads((WORKSPACE / "agents" / f"{name}.toml").read_text(encoding="utf-8"))
                self.assertEqual(role["name"], name)
                self.assertTrue(str(role.get("description", "")).strip())
                self.assertTrue(str(role.get("developer_instructions", "")).strip())
                self.assertNotIn("model", role)
                self.assertEqual(role["model_reasoning_effort"], effort)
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
            write_repo("agents/reviewer.toml", 'name = "reviewer"\nversion = 1\n')
            git("add", ".")
            git("commit", "-m", "v1")
            rev1 = git("rev-parse", "HEAD")

            personal_hooks = {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "echo keep"}]}]}}
            (codex / "hooks.json").write_text(json.dumps(personal_hooks), encoding="utf-8")
            self.assertEqual(install_mod.deploy_global(codex, agy, revision=rev1, items=["roles", "agents-md"], repo=repo), 0)

            write_repo("global/AGENTS.md", "rules v2\n")
            write_repo("agents/reviewer.toml", 'name = "reviewer"\nversion = 2\n')
            git("add", "global/AGENTS.md", "agents/reviewer.toml")
            git("commit", "-m", "v2")
            rev2 = git("rev-parse", "HEAD")

            # Uncommitted drafts in working tree must never be installed.
            write_repo("agents/reviewer.toml", 'name = "reviewer"\nversion = 999\n')
            (agy / "AGENTS.md").write_text("personal rules\n", encoding="utf-8")

            self.assertEqual(
                install_mod.deploy_global(codex, agy, revision=rev2, items=["agents/reviewer.toml"], repo=repo), 0
            )
            self.assertEqual((codex / "agents" / "reviewer.toml").read_text(encoding="utf-8"), 'name = "reviewer"\nversion = 2\n')
            self.assertEqual((agy / "AGENTS.md").read_text(encoding="utf-8"), "personal rules\n")

            # Explicit agents-md sync detects local edit conflict and preserves personal rules.
            self.assertEqual(install_mod.deploy_global(codex, agy, revision=rev2, items=["agents-md"], repo=repo), 1)
            self.assertIn("CONFLICT", out.getvalue())
            self.assertEqual((agy / "AGENTS.md").read_text(encoding="utf-8"), "personal rules\n")
            self.assertEqual((codex / "AGENTS.md").read_text(encoding="utf-8"), "rules v2\n")

            # First-time migration without baseline: unknown content conflicts, matching --base migrates cleanly.
            reviewer_dst = codex / "agents" / "reviewer.toml"
            install_mod.baseline_path(reviewer_dst).unlink()
            reviewer_dst.write_text('name = "reviewer"\nversion = 1\n', encoding="utf-8")
            self.assertEqual(install_mod.deploy_global(codex, agy, revision=rev2, items=["agents/reviewer.toml"], repo=repo), 1)
            self.assertEqual(reviewer_dst.read_text(encoding="utf-8"), 'name = "reviewer"\nversion = 1\n')
            self.assertEqual(
                install_mod.deploy_global(codex, agy, revision=rev2, items=["agents/reviewer.toml"], base=rev1, repo=repo), 0
            )
            self.assertEqual(reviewer_dst.read_text(encoding="utf-8"), 'name = "reviewer"\nversion = 2\n')


if __name__ == "__main__":
    unittest.main()
