import unittest
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parents[1]
ME_STYLE = WORKSPACE / "skills" / "me-style"
ME_UI = WORKSPACE / "skills" / "me-ui"


class MeStyleAndUiSourceTest(unittest.TestCase):
    def test_me_style_retired_and_151_styles_merged_into_me_ui(self):
        self.assertFalse(ME_STYLE.exists())
        styles = sorted(p for p in (ME_UI / "styles").glob("*.md") if p.is_file() and p.stat().st_size > 0)
        covers = sorted(p for p in (ME_UI / "covers").glob("*.svg") if p.is_file() and p.stat().st_size > 0)
        self.assertEqual(len(styles), 151)
        self.assertEqual(len(covers), 151)
        self.assertEqual({p.stem for p in styles}, {p.stem for p in covers})
        for catalog in (ME_UI / "styles-catalog.md", ME_UI / "brands-catalog.md"):
            self.assertTrue(catalog.is_file() and catalog.stat().st_size > 0, f"missing catalog: {catalog.name}")

    def test_me_ui_84_brands_integrity(self):
        brand_dirs = sorted(p for p in (ME_UI / "brands").iterdir() if p.is_dir())
        self.assertEqual(len(brand_dirs), 84)
        for d in brand_dirs:
            doc = d / "DESIGN.md"
            self.assertTrue(doc.is_file() and doc.stat().st_size > 0, f"missing brand DESIGN.md: {d.name}")

    def test_retired_previews_removed_and_skills_pointed_to_design_preview(self):
        for retired in (
            WORKSPACE / "preview.html",
            WORKSPACE / "showcase",
            ME_STYLE / "preview.html",
            ME_UI / "preview.html",
        ):
            self.assertFalse(retired.exists(), f"retired preview artifact still exists: {retired}")

        text = (ME_UI / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("design-preview", text)
        self.assertNotIn("preview.html", text)
