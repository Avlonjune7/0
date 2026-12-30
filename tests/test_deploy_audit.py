import io
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import shutil
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

WORKSPACE = Path(__file__).resolve().parents[1]


def load_module(name: str, rel_path: str):
    path = WORKSPACE / rel_path
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


deploy_mod = load_module("deploy_mod", "scripts/deploy.py")
audit_mod = load_module("audit_mod", "scripts/audit_skills.py")


def make_audit_skills(root: Path) -> None:
    # Keep real metadata and link checking without copying the entire UI catalog.
    source = WORKSPACE / "skills"
    for name in audit_mod.EXPECTED_SKILLS:
        (root / name / "agents").mkdir(parents=True)
        entry = (source / name / "SKILL.md").read_text(encoding="utf-8")
        header, delimiter, _ = entry.partition("\n---\n")
        (root / name / "SKILL.md").write_text(header + delimiter, encoding="utf-8")
        policy = Path(name, "agents", "openai.yaml")
        shutil.copyfile(source / policy, root / policy)


def make_audit_repo(repo: Path):
    make_audit_skills(repo / "skills")
    entries = ("AGENTS.md", "global/AGENTS.md", "evals/triggers.md", "scripts/deploy.py",
               "skills/me-tools/references/results.md", "skills/me-tools/references/space.md",
               "skills/me-tools/scripts/space.py", "tests/test_space.py",
               *(p.relative_to(WORKSPACE) for p in (WORKSPACE / "evals").glob("*.py")))
    for rel in entries:
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(WORKSPACE / rel, repo / rel)
    for helper in ("scripts/audit_skills.py", "scripts/skill_catalog.py",
                   "scripts/verify.py", "skills/me-docs/scripts/check_links.py",
                   "agents/reviewer.toml", "LICENSE"):
        (repo / helper).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(WORKSPACE / helper, repo / helper)
    (repo / "README.md").write_text("# 安装与维护\n", encoding="utf-8")


class DeployAuditTest(unittest.TestCase):
    def test_shared_install_checks_cross_skill_links_within_physical_root(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp) / "skills"
            client = Path(tmp) / "client"
            client.mkdir()
            make_audit_skills(root)
            for name in audit_mod.EXPECTED_SKILLS:
                (client / name).symlink_to(root / name, target_is_directory=True)
            entry = root / "0-optimize/SKILL.md"
            with entry.open("a", encoding="utf-8") as stream:
                stream.write("[tools](../me-tools/SKILL.md)\n")
            self.assertEqual(audit_mod.audit(client), [])
            with entry.open("a", encoding="utf-8") as stream:
                stream.write("[outside](../../outside.md)\n")
            self.assertTrue(any("outside the project root" in e for e in audit_mod.audit(client)))

    def test_multiple_clients_validate_every_mapping_and_reuse_only_shared_content(self):
        with TemporaryDirectory() as tmp:
            root, client, copy = (Path(tmp) / name for name in ("shared", "client", "copy"))
            make_audit_skills(root)
            shutil.copytree(root, copy)
            client.mkdir()
            for name in audit_mod.EXPECTED_SKILLS:
                (client / name).symlink_to(root / name, target_is_directory=True)

            def run():
                return subprocess.run(
                    [sys.executable, "-B", audit_mod.__file__, "--stats",
                     "--skills-root", root, "--skills-root", client, "--skills-root", copy],
                    capture_output=True, text=True, encoding="utf-8",
                )

            result = run()
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(result.stdout.count("STAT: total:"), 2)
            for path in (root, client, copy):
                self.assertIn(f"in {path} (", result.stdout)

            with patch.object(sys, "argv", ["audit", "--skills-root", str(root), "--skills-root", str(client),
                                            "--skills-root", str(copy)]), patch("sys.stdout", io.StringIO()), \
                    patch.object(audit_mod, "_audit_content", wraps=audit_mod._audit_content) as check:
                self.assertEqual(audit_mod.main(), 0)
                self.assertEqual([call.args[0] for call in check.call_args_list], [root.resolve(), copy.resolve()])

            last = audit_mod.EXPECTED_SKILLS[-1]
            (client / last).unlink()
            (client / last).symlink_to(copy / last, target_is_directory=True)
            result = run()
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn(f"FAIL: {client}: {last}", result.stdout)
            self.assertIn(f"in {copy} (", result.stdout)

            (client / last).unlink()
            (copy / last / "SKILL.md").unlink()
            result = run()
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn(f"FAIL: {client}:", result.stdout)
            self.assertIn(f"FAIL: {copy}: {last}: missing SKILL.md", result.stdout)
            self.assertIn(f"in {root} (", result.stdout)

    def test_manual_skill_requires_explicit_disable(self):
        with TemporaryDirectory() as tmp:
            skills = Path(tmp)
            make_audit_skills(skills)
            for name in ("0-review", "me-ui", "me-tools"):
                entry = skills / name / "SKILL.md"
                original = entry.read_text(encoding="utf-8")
                for field in ("", "disable-model-invocation: false"):
                    with self.subTest(name=name, field=field):
                        entry.write_text(original.replace("disable-model-invocation: true", field), encoding="utf-8")
                        self.assertTrue(any(f"{name}: disable-model-invocation" in e for e in audit_mod.audit(skills)))

    def test_only_me_docs_allows_implicit_invocation(self):
        with TemporaryDirectory() as tmp:
            skills = Path(tmp)
            make_audit_skills(skills)
            for name in audit_mod.EXPECTED_SKILLS:
                policy = skills / name / "agents/openai.yaml"
                wrong = "false" if name == "me-docs" else "true"
                policy.write_text(f"policy:\n  allow_implicit_invocation: {wrong}\n", encoding="utf-8")
            self.assertEqual({e.split(":")[0] for e in audit_mod.audit(skills)}, set(audit_mod.EXPECTED_SKILLS))

    def test_implicit_skill_requires_direct_implicit_policy(self):
        with TemporaryDirectory() as tmp:
            skills = Path(tmp)
            make_audit_skills(skills)
            policy = skills / "me-docs" / "agents" / "openai.yaml"
            for fields in (
                "  # allow_implicit_invocation: true\n  allow_implicit_invocation: false",
                "  nested:\n    allow_implicit_invocation: true",
                "  example: |\n    allow_implicit_invocation: true",
            ):
                with self.subTest(fields=fields):
                    policy.write_text(f"policy:\n{fields}\n", encoding="utf-8")
                    self.assertTrue(any("me-docs: openai.yaml" in e for e in audit_mod.audit(skills)))

    def test_unmanaged_directory_does_not_enable_automatic_install(self):
        with TemporaryDirectory() as tmp:
            home = Path(tmp)
            skills = home / ".unmanaged" / "skills"
            skills.mkdir(parents=True)
            with patch.object(Path, "home", return_value=home):
                deploy = load_module("deploy_local", "scripts/deploy.py")
            self.assertNotIn(skills, deploy.resolve_targets(None)[0])
            self.assertEqual(deploy.deploy_global(home / ".codex", home / ".gemini" / "config"), 0)
            self.assertEqual(list(skills.parent.iterdir()), [skills])

    def test_audit_passes_on_repository_skills(self):
        subprocess.run([sys.executable, "-B", audit_mod.__file__, "--repo-root", str(WORKSPACE)], check=True)

    def test_audit_requires_repo_entries_only_in_repository_mode(self):
        with TemporaryDirectory() as tmp:
            repo = Path(tmp).resolve()
            skills = repo / "skills"
            make_audit_repo(repo)
            entries = ("AGENTS.md", "global/AGENTS.md", "evals/triggers.md")
            self.assertEqual(audit_mod.audit(skills, repository=True), [])
            extra = skills / "other" / "SKILL.md"
            extra.parent.mkdir()
            extra.write_text("external", encoding="utf-8")
            self.assertIn("skill missing from catalog: other", audit_mod.audit(skills, repository=True))
            self.assertEqual(audit_mod.audit(skills), [])
            extra.unlink()

            def run(*args):
                return subprocess.run(
                    [sys.executable, "-B", str(repo / "scripts/audit_skills.py"), *args],
                    capture_output=True, text=True, encoding="utf-8",
                )

            for rel in entries:
                with self.subTest(rel=rel):
                    (repo / rel).unlink()
                    result = run("--repo-root", repo)
                    self.assertEqual(result.returncode, 1)
                    self.assertIn(str(repo / rel), result.stdout)
                    shutil.copyfile(WORKSPACE / rel, repo / rel)
            (repo / "scripts/deploy.py").unlink()
            errors = audit_mod.audit(skills, repository=True)
            self.assertTrue(any("AGENTS.md" in e and "scripts/deploy.py" in e for e in errors))
            for rel in entries:
                (repo / rel).unlink()
            (repo / "README.md").write_text("unrelated parent README", encoding="utf-8")
            result = run("--skills-root", skills)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_invalid_last_source_blocks_all_deploy_writes(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, target = root / "src", root / "target"
            make_audit_skills(source)
            target.mkdir()
            existing = target / deploy_mod.SKILLS[0]
            existing.mkdir()
            (existing / "only.txt").write_bytes(b"preserve")
            entry = source / deploy_mod.SKILLS[-1] / "SKILL.md"
            entry.unlink()
            with patch.object(deploy_mod, "REPO_SKILLS", source), patch.object(
                    deploy_mod, "snapshot",
                    side_effect=lambda names, revision="HEAD": {n: deploy_mod.local_tree(source / n) for n in names}):
                for bad in (None, "", "---\nname: wrong\n---\nname: me-ui\n"):
                    if bad is not None:
                        entry.write_text(bad, encoding="utf-8")
                    for check in (True, False):
                        with self.subTest(bad=bad, check=check):
                            self.assertEqual(deploy_mod.deploy([target], check=check), 1)
                            self.assertEqual(list(target.iterdir()), [existing])
                            self.assertEqual(list(existing.iterdir()), [existing / "only.txt"])
                            self.assertEqual((existing / "only.txt").read_bytes(), b"preserve")
                with patch.object(sys, "argv", ["deploy"]), patch.object(deploy_mod, "deploy_global") as glob:
                    self.assertEqual(deploy_mod.main(), 1)
                    glob.assert_not_called()

    def test_audit_detects_missing_description_and_nested_references(self):
        with TemporaryDirectory(prefix="audit-test-") as tmp:
            root = Path(tmp)
            make_audit_skills(root)
            me_ui = root / "me-ui" / "SKILL.md"
            me_ui.write_text("---\nname: me-ui\n---\nbody\n", encoding="utf-8")
            nested = root / "me-ui" / "references" / "nested"
            nested.mkdir(parents=True)
            errors = audit_mod.audit(root)
            self.assertTrue(any("missing description" in e for e in errors))
            self.assertTrue(any("nested directory inside references/" in e for e in errors))

    def test_deploy_fails_on_missing_explicit_target(self):
        with TemporaryDirectory(prefix="deploy-missing-") as tmp:
            missing = Path(tmp) / "does-not-exist"
            self.assertEqual(deploy_mod.deploy(targets=[missing], check=True), 1)
            self.assertEqual(deploy_mod.deploy(targets=[missing], check=False), 1)

    def test_deploy_syncs_and_check_passes_with_backup_cleanup(self):
        with TemporaryDirectory(prefix="deploy-sync-") as tmp:
            target = Path(tmp).resolve()
            scope = ["0-learn", "me-tools", "me-docs", "me-ui"]
            # Catch new cross-skill dependencies before the release is committed.
            current = {name: deploy_mod.local_tree(WORKSPACE / "skills" / name) for name in scope}
            deploy_mod.validate_cross_skill_deps(current, [target])
            self.assertEqual(deploy_mod.deploy(targets=[target], skills=scope, check=True), 1)
            self.assertEqual(deploy_mod.deploy(targets=[target], skills=scope, check=False), 0)
            with patch("sys.stdout", new_callable=io.StringIO) as out:
                self.assertEqual(deploy_mod.deploy(targets=[target], skills=scope, check=True), 0)
            self.assertIn(str(target), out.getvalue())

            entry = target / "0-learn" / "SKILL.md"
            original = entry.read_bytes()
            entry.write_text("corrupted", encoding="utf-8")
            self.assertEqual(deploy_mod.deploy(targets=[target], skills=scope, check=True), 1)
            self.assertEqual(deploy_mod.deploy(targets=[target], skills=scope, check=False), 1)
            self.assertEqual(entry.read_bytes(), b"corrupted")
            entry.write_bytes(original)
            self.assertFalse((target / ".0-learn.bak").exists())
            self.assertFalse((target / ".0-learn.tmp").exists())
            self.assertEqual(deploy_mod.deploy(targets=[target], skills=scope, check=True), 0)

    def test_deploy_rejects_conflicting_mode_flags(self):
        with TemporaryDirectory(prefix="deploy-flags-") as tmp:
            for argv in (
                ["deploy", "--skills-only", "--global-only", "--check"],
                ["deploy", "--target", tmp, "--global-only"],
            ):
                with self.subTest(argv=argv), patch.object(sys, "argv", argv), patch("sys.stderr", new_callable=io.StringIO):
                    with self.assertRaises(SystemExit) as ctx:
                        deploy_mod.main()
                    self.assertEqual(ctx.exception.code, 2)

    def test_deploy_and_audit_preserve_unmanaged_skills(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            source, target = root / "source", root / "target"
            make_audit_skills(source)
            self.enterContext(patch.object(deploy_mod, "REPO_SKILLS", source))
            self.enterContext(patch.object(deploy_mod, "snapshot", side_effect=lambda names, revision: {
                n: deploy_mod.local_tree(source / n) for n in names}))
            other = target / "personal" / "SKILL.md"
            other.parent.mkdir(parents=True)
            other.write_bytes(b"private")
            self.assertEqual(deploy_mod.deploy([target]), 0)
            self.assertEqual(deploy_mod.deploy([target], check=True), 0)
            self.assertEqual(audit_mod.audit(target), [])
            self.assertEqual(other.read_bytes(), b"private")

            with (target / "0-learn" / "SKILL.md").open("a", encoding="utf-8") as entry:
                entry.write("\n[bad](missing.md)\n")
            self.assertTrue(any("broken links" in e for e in audit_mod.audit(target)))

    def test_audit_rejects_unverified_only(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp) / "skills"
            make_audit_skills(root)
            with (root / "0-learn/SKILL.md").open("a", encoding="utf-8") as entry:
                entry.write("[outside](../../outside.md)\n")
            errors = audit_mod.audit(root)
            self.assertTrue(any("outside the project root" in e and "0-learn" in e for e in errors))

    def test_audit_checks_markdown_anchors_via_shared_checker(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp) / "skills"
            make_audit_skills(root)
            target = root / "me-tools" / "references" / "guide.md"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("# Valid Section\n", encoding="utf-8")
            with (root / "me-docs" / "SKILL.md").open("a", encoding="utf-8") as entry:
                entry.write("[ok](../me-tools/references/guide.md#valid-section)\n")
            self.assertEqual(audit_mod.audit(root), [])
            with (root / "me-docs" / "SKILL.md").open("a", encoding="utf-8") as entry:
                entry.write("[bad](../me-tools/references/guide.md#missing-section)\n")
            errors = audit_mod.audit(root)
            self.assertTrue(any("broken links" in e and "missing-section" in e for e in errors))

    def test_audit_reports_char_stats_without_enforcing_char_limits(self):
        with TemporaryDirectory(prefix="audit-stats-") as tmp:
            repo = Path(tmp)
            skills = repo / "skills"
            make_audit_repo(repo)

            implicit = skills / "me-docs" / "SKILL.md"
            implicit_text = "---\nname: me-docs\ndescription: concise semantic trigger\n---\n" + ("a" * 1600)
            implicit.write_text(implicit_text, encoding="utf-8")

            manual_md = skills / "0-learn" / "SKILL.md"
            manual_text = "---\nname: 0-learn\ndescription: learn\ndisable-model-invocation: true\n---\n" + ("b" * 2600)
            manual_md.write_text(manual_text, encoding="utf-8")

            ref = skills / "me-ui" / "references" / "workflow.md"
            ref.parent.mkdir()
            ref.write_text("x" * 5100, encoding="utf-8")

            (repo / "global" / "AGENTS.md").write_text("c" * 1500, encoding="utf-8")

            stats: dict[str, int] = {}
            self.assertEqual(audit_mod.audit(skills, repository=True, stats=stats), [])
            self.assertEqual(stats["me-docs/SKILL.md"], len(implicit_text))
            self.assertEqual(stats["0-learn/SKILL.md"], len(manual_text))
            self.assertEqual(stats["me-ui/references/workflow.md"], 5100)
            self.assertEqual(stats["global/AGENTS.md"], 1500)

            cmd = [sys.executable, "-B", str(repo / "scripts/audit_skills.py"), "--repo-root", str(repo)]
            default = subprocess.check_output(cmd, encoding="utf-8")
            self.assertIn("OK: audited", default)
            self.assertNotIn("chars", default)
            self.assertNotIn("STAT:", default)
            cli = subprocess.run([*cmd, "--stats"], capture_output=True, text=True, encoding="utf-8", check=False)
            self.assertEqual(cli.returncode, 0, cli.stdout + cli.stderr)
            self.assertIn("STAT: me-ui/references/workflow.md: 5100 chars", cli.stdout)
            self.assertIn("STAT: global/AGENTS.md: 1500 chars", cli.stdout)
            self.assertIn(f"STAT: total: {len(stats)} files, {sum(stats.values())} chars", cli.stdout)
            self.assertNotIn("WARN:", cli.stdout)

    def test_core_repository_markdown_links_and_anchors_are_valid(self):
        # Covers core repository docs and managed skill entry/reference/asset docs,
        # excluding me-ui catalog.md and blueprint trees (checked by test_me_ui.py).
        checker = WORKSPACE / "skills" / "me-docs" / "scripts" / "check_links.py"
        targets = ["README.md", "AGENTS.md", "global/AGENTS.md", "evals/triggers.md"]
        for name in audit_mod.EXPECTED_SKILLS:
            sdir = WORKSPACE / "skills" / name
            for rel in ("SKILL.md",):
                targets.append((sdir / rel).relative_to(WORKSPACE).as_posix())
            for sub in ("references", "assets"):
                sub_dir = sdir / sub
                if sub_dir.is_dir():
                    targets.extend(
                        p.relative_to(WORKSPACE).as_posix()
                        for p in sorted(sub_dir.glob("*.md"))
                    )
        proc = subprocess.run(
            [sys.executable, "-B", str(checker), "--root", str(WORKSPACE), "--summary-only", *targets],
            capture_output=True, text=True, encoding="utf-8", check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        report = json.loads(proc.stdout)
        self.assertEqual(report["broken_count"], 0, report)
        self.assertEqual(report["unverified_count"], 0, report)
        self.assertEqual(report["input_error_count"], 0, report)
        self.assertGreater(report["checked"], 0)


if __name__ == "__main__":
    unittest.main()
