import re
import unittest
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parents[1]
ME_UI = WORKSPACE / "skills" / "me-ui"


class MeUiSourceTest(unittest.TestCase):
    def test_me_ui_84_brands_and_catalog_integrity(self):
        brand_dirs = sorted(p for p in (ME_UI / "brands").iterdir() if p.is_dir())
        self.assertEqual(len(brand_dirs), 84)
        catalog = (ME_UI / "brands-catalog.md").read_text(encoding="utf-8")
        self.assertNotIn("— |", catalog)
        self.assertIn("双主题｜密度", catalog)
        for d in brand_dirs:
            doc = d / "DESIGN.md"
            self.assertTrue(doc.is_file() and doc.stat().st_size > 0, f"missing brand DESIGN.md: {d.name}")
            rel = f"brands/{d.name}/DESIGN.md"
            self.assertIn(f"[{rel}]({rel})", catalog)

    def test_me_ui_151_styles_and_catalog_integrity(self):
        styles = sorted(p for p in (ME_UI / "styles").glob("*.md") if p.is_file() and p.stat().st_size > 0)
        self.assertEqual(len(styles), 151)
        catalog = (ME_UI / "styles-catalog.md").read_text(encoding="utf-8")
        linked = set(re.findall(r"\[(styles/[a-z0-9-]+\.md)\]\(\1\)", catalog))
        self.assertEqual(linked, {f"styles/{p.name}" for p in styles})
        self.assertIn("浅色｜密度", catalog)
        self.assertIn("深色｜密度", catalog)
        self.assertIn("注意：", catalog)

    def test_me_ui_decoupled_from_workbench_assets_and_regex_ranker(self):
        self.assertFalse((ME_UI / "covers").exists())
        self.assertFalse((ME_UI / "scripts").exists())
        self.assertFalse((ME_UI / "selection.json").exists())
        skill_text = (ME_UI / "SKILL.md").read_text(encoding="utf-8")
        workflow_text = (ME_UI / "references" / "workflow.md").read_text(encoding="utf-8")
        self.assertIn("design-preview", skill_text)
        self.assertNotIn("preview.html", skill_text)
        for text in (skill_text, workflow_text):
            self.assertNotIn("select.mjs", text)
            self.assertNotIn("covers/", text)

    def test_me_ui_enforces_single_ui_sdk_stack(self):
        skill_text = (ME_UI / "SKILL.md").read_text(encoding="utf-8")
        yaml_text = (ME_UI / "agents" / "openai.yaml").read_text(encoding="utf-8")
        comp_text = (ME_UI / "references" / "components.md").read_text(encoding="utf-8")
        verify_text = (ME_UI / "references" / "verification.md").read_text(encoding="utf-8")
        review_text = (WORKSPACE / "skills" / "0-review" / "SKILL.md").read_text(encoding="utf-8")

        self.assertIn("--base ui-sdk", skill_text)
        self.assertIn("ui-sdk", yaml_text)
        self.assertIn("shadcn info --json", comp_text)
        self.assertIn("config.base", comp_text)
        self.assertIn("直接依赖", comp_text)
        self.assertIn("间接依赖", comp_text)
        self.assertIn("`radix-ui`", comp_text)
        self.assertIn("`@radix-ui/*`", comp_text)
        self.assertIn("源码导入", comp_text)
        self.assertIn("位于 Tailwind 导入之前", comp_text)
        self.assertIn("官方 `shadcn`、`ui-sdk` Skill", comp_text)
        self.assertIn("唯一技术体系与强制门禁", verify_text)
        self.assertIn("UI 对照 `DESIGN.md` 与 `me-ui`。", review_text)

        for text in (skill_text, yaml_text, comp_text):
            self.assertNotIn("shadcn-vue", text)
            self.assertNotIn("Reka UI", text)
            self.assertNotIn("Base UI", text)
            self.assertNotIn("Radix UI", text)
            self.assertNotIn("既有项目沿用现有底座", text)

    def test_shadcn_commands_use_global_cli_and_powershell_literals(self):
        docs = [ME_UI / "SKILL.md", *sorted((ME_UI / "references").glob("*.md")), WORKSPACE / "README.md"]
        examples = (code for doc in docs for code in re.findall(r"`([^`\n]+)`", doc.read_text(encoding="utf-8")))
        commands = [code for code in examples if re.search(r"\bshadcn(?:@\S+)?\s+", code)]
        self.assertTrue(any(cmd.startswith("shadcn init ") for cmd in commands))
        self.assertTrue(any(cmd.startswith("shadcn search '@shadcn' ") for cmd in commands))
        for cmd in commands:
            with self.subTest(cmd=cmd):
                self.assertTrue(cmd.startswith("shadcn "))
                self.assertNotRegex(cmd, r"\s@")
                if cmd.startswith("shadcn init "):
                    self.assertEqual(re.findall(r"--base[= ](\S+)", cmd), ["ui-sdk"])


if __name__ == "__main__":
    unittest.main()
