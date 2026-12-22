import re
import unittest
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parents[1]
ME_UI = WORKSPACE / "skills" / "me-ui"


class MeUiSourceTest(unittest.TestCase):
    def test_catalog_matches_blueprints_exactly_once(self):
        self.assertEqual(list(ME_UI.glob("*catalog.md")), [ME_UI / "catalog.md"])
        brands = [d / "DESIGN.md" for d in (ME_UI / "brands").iterdir() if d.is_dir()]
        styles = list((ME_UI / "styles").glob("*.md"))
        layouts = list((ME_UI / "layouts").glob("*.md"))
        self.assertEqual((len(brands), len(styles), len(layouts)), (84, 136, 15))
        expected = []
        for kind, files in (("品牌", brands), ("风格", styles), ("布局", layouts)):
            for path in files:
                content = path.read_text(encoding="utf-8")
                self.assertTrue(content.strip(), path)
                expected.append((kind, path.relative_to(ME_UI).as_posix()))
                if kind != "品牌":
                    category = "visual" if kind == "风格" else "layout"
                    self.assertIn(f"**类型**: {category}", content, path)
                    self.assertIn(f"**Slug**: `{path.stem}`", content, path)

        catalog = (ME_UI / "catalog.md").read_text(encoding="utf-8")
        rows = re.findall(r"^\| (品牌|风格|布局) \| \[[^\]]+\]\(([^)]+)\) \|", catalog, re.M)
        self.assertCountEqual(rows, expected)

    def test_catalog_selection_fields(self):
        catalog = (ME_UI / "catalog.md").read_text(encoding="utf-8")
        rows = [line.strip("|").split("|") for line in catalog.splitlines() if line.startswith("|")][2:]
        self.assertEqual({row[2].strip() for row in rows}, {"浅色", "深色", "双主题"})
        for row in rows:
            with self.subTest(blueprint=row[1]):
                self.assertEqual(len(row), 9)
                self.assertTrue(all(field.strip() not in ("", "—") for field in row))
                self.assertIn(row[3].strip(), {"紧凑", "适中", "宽松"})
                self.assertIn(row[4].strip(), {"低", "中", "高"})

    def test_docs_route_design_work_through_me_ui(self):
        entry = (ME_UI / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("](assets/design-template.md)", entry)
        self.assertTrue((ME_UI / "assets/design-template.md").is_file())
        for doc, target in (
            (WORKSPACE / "README.md", "skills/me-ui/SKILL.md"),
            (WORKSPACE / "skills/me-docs/references/layout.md", "../../me-ui/SKILL.md"),
        ):
            text = doc.read_text(encoding="utf-8")
            self.assertIn(f"]({target})", text)
            self.assertNotIn("me-ui/assets/", text)

    def test_me_ui_decoupled_from_workbench_assets_and_regex_ranker(self):
        self.assertFalse((ME_UI / "covers").exists())
        self.assertFalse((ME_UI / "scripts").exists())
        self.assertFalse((ME_UI / "selection.json").exists())
        skill_text = (ME_UI / "SKILL.md").read_text(encoding="utf-8")
        workflow_text = (ME_UI / "references" / "workflow.md").read_text(encoding="utf-8")
        self.assertIn("](catalog.md)", skill_text)
        self.assertIn("](../catalog.md)", workflow_text)
        self.assertNotIn("preview.html", skill_text)
        for text in (skill_text, workflow_text):
            self.assertNotIn("design-preview", text)
            self.assertNotIn("预览台", text)
            self.assertNotIn("select.mjs", text)
            self.assertNotIn("covers/", text)

    def test_stack_policy_distinguishes_project_scope(self):
        entry = (ME_UI / "SKILL.md").read_text(encoding="utf-8")
        self.assertRegex(entry, r"既有项目局部修改.*沿用项目技术栈.*不顺带迁移")
        self.assertRegex(entry, r"静态页或轻量工具.*原生 HTML/CSS/JS")
        self.assertRegex(entry, r"正式业务系统和管理后台.*React.*shadcn/ui.*只用 UI SDK")

    def test_me_ui_enforces_single_stack_for_ui_sdk_projects(self):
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
        self.assertIn('@import "@ui-sdk/core/layer.css";', comp_text)
        self.assertIn("@layer ui-sdk;", comp_text)
        self.assertIn("官方 `shadcn`", skill_text)
        self.assertIn("官方 `ui-sdk`", skill_text)
        self.assertIn("](components.md#工程检查)", verify_text)
        self.assertIn("UI 对照 `DESIGN.md` 与 `me-ui`。", review_text)

        for text in (skill_text, yaml_text, comp_text):
            self.assertNotIn("shadcn-vue", text)
            self.assertNotIn("Reka UI", text)
            self.assertNotIn("Base UI", text)
            self.assertNotIn("Radix UI", text)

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
