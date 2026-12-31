import json
import subprocess
import tempfile
import unittest
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parents[1]
ZERO_UI = WORKSPACE / "skills" / "0-ui"


class ZeroUiSourceTest(unittest.TestCase):
    def test_0_ui_is_lean_package_without_legacy_blueprints(self):
        for retired in ("brands", "styles", "layouts", "references", "catalog.md", "assets/design-template.md"):
            self.assertFalse((ZERO_UI / retired).exists(), f"unexpected legacy asset: {retired}")
        self.assertTrue((ZERO_UI / "assets/business-controls.yaml").is_file())

    def test_ui_sdk_sole_base_and_admin_unification_contract(self):
        skill_text = (ZERO_UI / "SKILL.md").read_text(encoding="utf-8")
        yaml_text = (ZERO_UI / "agents/openai.yaml").read_text(encoding="utf-8")
        readme_text = (WORKSPACE / "README.md").read_text(encoding="utf-8")
        global_text = (WORKSPACE / "global/AGENTS.md").read_text(encoding="utf-8")
        guide_text = (WORKSPACE / "skills/0-docs/references/guide.md").read_text(encoding="utf-8")

        for token in (
            "Avlonjune7/ui-sdk-admin", "~/project/ui-sdk-admin", "--base ui-sdk",
            '@import "@ui-sdk/core/layer.css";', '@import "shadcn/tailwind.css";',
            "shadcn info --json", "config.base", "@ui-sdk/web", "data-agent-confirm",
            "src/styles/theme.css", "pnpm knip", "pnpm check", "DESIGN.md", "](assets/business-controls.yaml)",
            "完整继承框架层", "严禁通过零散挑组件",
            "radix-ui", "@radix-ui/*", "@base-ui/*", "react-aria", "reka-ui",
            "cmdk", "sonner", "react-day-picker", "input-otp",
        ):
            self.assertIn(token, skill_text)
        self.assertNotIn(r"D:\project", skill_text)

        self.assertIn("ui-sdk-admin", yaml_text)
        self.assertIn("](skills/0-ui/SKILL.md)", readme_text)
        for doc in (readme_text, guide_text):
            self.assertNotIn("ui-sdk-admin", doc)
        for leaked in ("0-ui", "0-audit", "ui-sdk-admin", "ui-sdk"):
            self.assertNotIn(leaked, global_text)
        self.assertIn("| `DESIGN.md` |", guide_text)
        self.assertNotIn("designmd", skill_text)
        self.assertNotIn("designmd", guide_text)

    def test_business_controls_in_tsx(self):
        rule = ZERO_UI / "assets/business-controls.yaml"
        invalid = [
            '<select name="size"><option>10</option></select>', "<textarea />",
            '<input disabled type="checkbox" />', "<input type = {'radio'} />",
            '<div role="switch" />', "<button role='combobox'>选择</button>",
            '<ul role={"listbox"}></ul>', '<div role="dialog" />', '<div role="menu" />',
            '<input {...props} type="CHECKBOX" />', '<button disabled role="switch" />',
            '<div id="choices" role={"listbox"}></div>',
        ]
        allowed = [
            "<Select />", "<UI.Checkbox />", '<Trigger role="combobox" />',
            '<input type="file" />', '<input type="hidden" />', '<div role="status" />',
            '<div data-role="menu" />', "<table />", "{/* <select /> */}", "{'<textarea />'}",
            '<input data-type="checkbox" />', '<div><Trigger role="menu" /></div>',
        ]
        with tempfile.TemporaryDirectory(prefix="ui controls ") as tmp:
            page = Path(tmp) / "page.tsx"

            def scan(controls, status):
                page.write_text("const page = <>\n" + "\n".join(controls) + "\n</>", encoding="utf-8")
                result = subprocess.run(
                    ["ast-grep", "scan", "--rule", rule, "--json=compact", page],
                    cwd=tmp, capture_output=True, encoding="utf-8", timeout=10, check=False,
                )
                self.assertEqual(result.returncode, status, result.stderr)
                self.assertTrue(result.stdout, result.stderr)
                return [(hit["ruleId"], hit["range"]["start"]["line"]) for hit in json.loads(result.stdout)]

            self.assertCountEqual(
                scan(invalid + allowed, 1),
                [("business-controls", line) for line in range(1, len(invalid) + 1)],
            )
            self.assertEqual(scan(allowed, 0), [])


if __name__ == "__main__":
    unittest.main()
