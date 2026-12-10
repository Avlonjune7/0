import json
import re
import unittest
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parents[1]
ME_STYLE = WORKSPACE / "skills" / "me-style"
ME_UI = WORKSPACE / "skills" / "me-ui"


def _is_dark(hex_color: str) -> bool:
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return (0.299 * r + 0.587 * g + 0.114 * b) < 128


class MeStyleAndUiPreviewTest(unittest.TestCase):
    def test_me_style_151_pure_styles(self):
        self.assertFalse((ME_STYLE / "brands").exists())
        html = (ME_STYLE / "preview.html").read_text(encoding="utf-8")
        styles_match = re.search(r"const STYLES = (\[.*?\]);", html, re.S)
        self.assertIsNotNone(styles_match)
        styles = json.loads(styles_match.group(1))
        self.assertEqual(len(styles), 151)
        for s in styles:
            p = ME_STYLE / "styles" / f"{s['slug']}.md"
            self.assertTrue(p.is_file() and p.stat().st_size > 0, f"missing style md: {s['slug']}")

    def test_me_ui_84_brands_integrity(self):
        html = (ME_UI / "preview.html").read_text(encoding="utf-8")
        brands_match = re.search(r"const BRANDS = (\[.*?\]);", html, re.S)
        self.assertIsNotNone(brands_match)
        brands = json.loads(brands_match.group(1))
        self.assertEqual(len(brands), 84)
        self.assertEqual(sum(1 for b in brands if b.get("featured")), 12)

        for b in brands:
            p = ME_UI / "brands" / b["dir"] / "DESIGN.md"
            self.assertTrue(p.is_file() and p.stat().st_size > 0, f"missing brand DESIGN.md: {b['dir']}")
            css = b["css"]
            self.assertNotEqual(_is_dark(css["bg"]), _is_dark(css["fg"]), f"bad fg contrast: {b['dir']}")
            if b["id"] != "claude":
                self.assertNotEqual(_is_dark(css["btnBg"]), _is_dark(css["btnFg"]), f"bad btn contrast: {b['dir']}")

        by_id = {b["id"]: b for b in brands}
        self.assertEqual(by_id["claude"]["css"]["bg"], "#faf9f5")
        self.assertIn("serif", by_id["claude"]["css"]["headingFont"])
        self.assertEqual(by_id["raycast"]["css"]["btnBg"], "#ffffff")
        self.assertEqual(by_id["raycast"]["css"]["btnFg"], "#000000")
