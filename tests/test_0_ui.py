import json
import os
import shlex
import subprocess
import tempfile
import unittest
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parents[1]
ZERO_UI = WORKSPACE / "skills" / "0-ui"
ADMIN = ZERO_UI / "references/admin.md"


def bash_example(marker):
    guide = ADMIN.read_text(encoding="utf-8")
    snippets = (part.partition("\n```")[0] for part in guide.split("```bash\n")[1:])
    command, = (snippet for snippet in snippets if marker in snippet)
    return command


class ZeroUiSourceTest(unittest.TestCase):
    def test_0_ui_is_lean_package_without_legacy_blueprints(self):
        for retired in ("brands", "styles", "layouts", "catalog.md", "assets/design-template.md"):
            self.assertFalse((ZERO_UI / retired).exists(), f"unexpected legacy asset: {retired}")
        self.assertTrue(ADMIN.is_file())
        self.assertTrue((ZERO_UI / "assets/business-controls.yaml").is_file())

    def test_ui_sdk_sole_base_and_admin_unification_contract(self):
        entry = (ZERO_UI / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("](references/admin.md)", entry)
        self.assertIn("存量维护", entry)
        self.assertIn("原生 HTML/CSS/JS", entry)
        admin = ADMIN.read_text(encoding="utf-8")
        self.assertIn("](../assets/business-controls.yaml)", admin)
        skill_text = entry + admin
        yaml_text = (ZERO_UI / "agents/openai.yaml").read_text(encoding="utf-8")
        readme_text = (WORKSPACE / "README.md").read_text(encoding="utf-8")
        global_text = (WORKSPACE / "global/AGENTS.md").read_text(encoding="utf-8")
        guide_text = (WORKSPACE / "skills/0-docs/references/guide.md").read_text(encoding="utf-8")

        for token in (
            "Avlonjune7/ui-sdk-admin", "~/project/ui-sdk-admin", "--base ui-sdk",
            "@ui-sdk/core/layer.css", "node_modules/@ui-sdk/*/docs/llms.txt",
            "shadcn info --json", "config.base", "@ui-sdk/web", "data-agent-confirm",
            "src/styles/theme.css", "语义变量", "圆角", "字体", "间距", "pnpm check", "AGENTS.md", "DESIGN.md",
            "lockfile", "已有布局", "公共组件及其变体", "完整 SHA", "验收依据", "隔离副本",
            "radix-ui", "@radix-ui/*", "@base-ui/*", "react-aria", "react-aria-components", "@react-aria/*", "reka-ui",
            "cmdk", "sonner", "react-day-picker", "input-otp",
            "官方 registry", "查询失败不算缺失", "shadcn add <name> --dry-run", "pnpm ui:add <name>",
        ):
            self.assertIn(token, skill_text)
        self.assertNotIn(r"D:\project", skill_text)
        self.assertNotIn("shadcn/tailwind.css", skill_text)

        self.assertIn("ui-sdk-admin", yaml_text)
        self.assertIn("](skills/0-ui/SKILL.md)", readme_text)
        for doc in (readme_text, guide_text):
            self.assertNotIn("ui-sdk-admin", doc)
        for leaked in ("0-ui", "0-audit", "ui-sdk-admin", "ui-sdk"):
            self.assertNotIn(leaked, global_text)
        self.assertIn("`DESIGN.md`", guide_text)
        self.assertNotIn("designmd", skill_text)
        self.assertNotIn("designmd", guide_text)

    def test_new_project_exports_only_verified_commit_to_fresh_directory(self):
        command = bash_example(" archive ")
        root = Path(self.enterContext(tempfile.TemporaryDirectory(prefix="ui archive ")))
        source, target = root / "source", root / "new project"
        source.mkdir()
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", template=str(source), target=str(target))

        def git(*args):
            return subprocess.check_output(["git", "-c", "user.name=Test", "-c", "user.email=test@example.org", *args],
                                           cwd=source, env=env, text=True, timeout=10).strip()

        def export(commit):
            return subprocess.run(["bash", "-c", command], cwd=root, env={**env, "commit": commit},
                                  capture_output=True, check=False, timeout=10)

        git("init", "-q")
        (source / "app").write_text("verified")
        git("add", "app")
        git("commit", "-qm", "verified")
        pinned = git("rev-parse", "HEAD")
        (source / "app").write_text("later")
        git("commit", "-qam", "later")
        (source / "app").write_text("uncommitted")
        (source / "private").touch()

        for ref in ("HEAD", "", pinned[:8]):
            self.assertNotEqual(export(ref).returncode, 0)
            self.assertFalse(target.exists())
        result = export(pinned)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(list(target.iterdir()), [target / "app"])
        self.assertEqual((target / "app").read_text(), "verified")
        (target / "app").write_text("existing")
        self.assertNotEqual(export(pinned).returncode, 0)
        self.assertEqual((target / "app").read_text(), "existing")

    def test_business_controls_in_tsx(self):
        rule = ZERO_UI / "assets/business-controls.yaml"
        invalid = [
            "<button>保存</button>", "<input />", '<input type="file" />', "<label />",
            "<dialog />", "<progress />", "<meter />", "<table />", '<input data-type="hidden" />',
            '<select name="size"><option>10</option></select>', "<textarea />",
            '<input disabled type="checkbox" />', "<input type = {'radio'} />",
            '<div role="switch" />', "<button role='combobox'>选择</button>",
            '<ul role={"listbox"}></ul>', '<div role="dialog" />', '<div role="menu" />',
            '<input {...props} type="CHECKBOX" />', '<button disabled role="switch" />',
            '<div id="choices" role={"listbox"}></div>',
        ]
        allowed = [
            "<Select />", "<UI.Checkbox />", '<Trigger role="combobox" />',
            "<Button />", "<Table />", '<input type="hidden" />', '<div role="status" />',
            '<div data-role="menu" />', "{/* <select /> */}", "{'<textarea />'}",
            "<input type={'hidden'} />", '<div><Trigger role="menu" /></div>',
        ]
        with tempfile.TemporaryDirectory(prefix="ui controls ") as tmp:
            root = Path(tmp)
            (root / "checks").mkdir()
            (root / "checks" / rule.name).write_bytes(rule.read_bytes())
            command = shlex.split(bash_example("ast-grep scan"))
            pages = ["src/features/page.tsx", "src/routes/page.tsx"]
            for file in (*pages, "src/components/ui/select.tsx"):
                path = root / file
                path.parent.mkdir(parents=True)
                path.write_text("const page = <select />", encoding="utf-8")

            def scan(controls, status):
                for page in pages:
                    (root / page).write_text("const page = <>\n" + "\n".join(controls) + "\n</>", encoding="utf-8")
                result = subprocess.run(
                    [*command, "--json=compact"],
                    cwd=tmp, capture_output=True, encoding="utf-8", timeout=10, check=False,
                )
                self.assertEqual(result.returncode, status, result.stderr)
                self.assertTrue(result.stdout, result.stderr)
                return [(hit["ruleId"], hit["file"], hit["range"]["start"]["line"]) for hit in json.loads(result.stdout)]

            self.assertCountEqual(
                scan(invalid + allowed, 1),
                [("business-controls", page, line) for page in pages for line in range(1, len(invalid) + 1)],
            )
            self.assertEqual(scan(allowed, 0), [])


if __name__ == "__main__":
    unittest.main()
