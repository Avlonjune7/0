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


if __name__ == "__main__":
    unittest.main()
