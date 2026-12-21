import json
import subprocess
import unittest
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parents[1]
ME_STYLE = WORKSPACE / "skills" / "me-style"
ME_UI = WORKSPACE / "skills" / "me-ui"


class MeUiSelectionTest(unittest.TestCase):
    def select(self, *args):
        output = subprocess.check_output(
            ["node", str(ME_UI / "scripts" / "select.mjs"), *args], encoding="utf-8"
        )
        return json.loads(output)

    def test_complete_ranking_with_optional_details(self):
        requested = {"Airbnb", "Apple", "Claude", "Linear", "Stripe"}
        brief = "，".join(sorted(requested))
        summary = self.select(brief)["candidates"]
        details = self.select("--details", brief)["candidates"]
        self.assertCountEqual([c["name"] for c in summary], requested)
        self.assertEqual(summary, [dict(name=c["name"], path=c["path"]) for c in details])
        self.assertTrue(all(c["reasons"] and c["caution"] and c["effort"] for c in details))

    def test_negative_and_positive_clauses(self):
        for brief in ("不能用渐变", "不能使用渐变", "不要渐变且要深色", "不要渐变 要深色", "禁止 使用渐变且要深色"):
            with self.subTest(brief=brief):
                result = self.select("订阅商城，" + brief)
                self.assertIn("排除渐变", result["constraints"])
                self.assertNotIn("渐变", result["constraints"])
                self.assertTrue(result["candidates"])
                if "深色" in brief:
                    self.assertIn("深色", result["constraints"])
                    self.assertNotIn("排除深色", result["constraints"])

    def test_context_required_for_theme_density_or_layout(self):
        for brief in ("双主题", "紧凑", "浅色仪表盘布局", "深色固定侧边栏布局", "紧凑，双主题，仪表盘布局",
                      "新项目，浅色仪表盘布局", "做一个紧凑的页面"):
            with self.subTest(brief=brief):
                result = self.select(brief)
                self.assertEqual(result["candidates"], [])
                self.assertIn("补充", result["message"])
        for brief in ("极简", "深色监控后台", "节点列表", "Linear"):
            self.assertTrue(self.select(brief)["candidates"], brief)

    def test_exclude_brand_family_or_specific_entry(self):
        for brief, name in (("订阅商城，不要 Stripe 风格", "Stripe"), ("监控后台，禁止 Linear", "Linear")):
            result = self.select(brief)
            self.assertTrue(result["candidates"])
            for label in (name, name + " 风格"):
                self.assertIn("排除" + label, result["constraints"])
                self.assertNotIn(label, [c["name"] for c in result["candidates"]])
        self.assertEqual(self.select("Linear，排除 styles:linear-style")["candidates"][0]["name"], "Linear")
        self.assertEqual(self.select("Linear 风格，排除 brands:linear")["candidates"][0]["name"], "Linear 风格")


class MeStyleAndUiSourceTest(unittest.TestCase):
    def test_me_style_retired_and_151_styles_merged_into_me_ui(self):
        # The mandatory skill audit checks retired directories, including cache-only remnants.
        catalog = json.loads((WORKSPACE / "skills/0-learn/scripts/skill_catalog.json").read_text(encoding="utf-8"))
        self.assertIn(ME_STYLE.name, catalog["retired"])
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
