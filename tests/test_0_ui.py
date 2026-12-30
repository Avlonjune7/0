import json
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

WORKSPACE = Path(__file__).resolve().parents[1]
ZERO_UI = WORKSPACE / "skills" / "0-ui"


class ZeroUiSourceTest(unittest.TestCase):
    def test_blueprints_have_no_external_links(self):
        external = re.compile(
            r"""\b(?:https?://|mailto:|www\.)|(?:\]\(|url\(|(?:src|href)\s*=)\s*["']?//""", re.I
        )
        for folder in ("brands", "styles", "layouts"):
            for path in (ZERO_UI / folder).rglob("*.md"):
                content = path.read_text(encoding="utf-8")
                content = re.sub(r"""xmlns=(["'])http://www\.w3\.org/2000/svg\1""", "", content)
                for number, line in enumerate(content.splitlines(), 1):
                    if external.search(line):
                        self.fail(f"{path.relative_to(ZERO_UI)}:{number} external link: {line[:120]}")

    def test_catalog_matches_blueprints_exactly_once(self):
        self.assertEqual(list(ZERO_UI.glob("*catalog.md")), [ZERO_UI / "catalog.md"])
        brands = [d / "DESIGN.md" for d in (ZERO_UI / "brands").iterdir() if d.is_dir()]
        styles = list((ZERO_UI / "styles").glob("*.md"))
        layouts = list((ZERO_UI / "layouts").glob("*.md"))
        expected = []
        for kind, files in (("品牌", brands), ("风格", styles), ("布局", layouts)):
            self.assertTrue(files, f"empty blueprint category: {kind}")
            for path in files:
                content = path.read_text(encoding="utf-8")
                self.assertTrue(content.strip(), path)
                expected.append((kind, path.relative_to(ZERO_UI).as_posix()))
                if kind != "品牌":
                    category = "visual" if kind == "风格" else "layout"
                    self.assertIn(f"**类型**: {category}", content, path)
                    self.assertIn(f"**Slug**: `{path.stem}`", content, path)

        catalog = (ZERO_UI / "catalog.md").read_text(encoding="utf-8")
        rows = re.findall(r"^\| (品牌|风格|布局) \| \[[^\]]+\]\(([^)]+)\) \|", catalog, re.M)
        self.assertCountEqual(rows, expected)

    def test_catalog_selection_fields(self):
        catalog = (ZERO_UI / "catalog.md").read_text(encoding="utf-8")
        rows = [line.strip("|").split("|") for line in catalog.splitlines() if line.startswith("|")][2:]
        self.assertEqual({row[2].strip() for row in rows}, {"浅色", "深色", "双主题"})
        for name, theme in {
            "airbnb": "浅色", "supabase": "浅色", "apple": "浅色", "figma": "浅色",
            "linear.app": "深色", "raycast": "深色", "binance": "双主题",
        }.items():
            self.assertIn(f"](brands/{name}/DESIGN.md) | {theme} |", catalog)
        for row in rows:
            with self.subTest(blueprint=row[1]):
                self.assertEqual(len(row), 9)
                self.assertTrue(all(field.strip() not in ("", "—") for field in row))
                self.assertIn(row[3].strip(), {"紧凑", "适中", "宽松"})
                self.assertIn(row[4].strip(), {"低", "中", "高"})

    def test_readme_routes_design_work_through_0_ui(self):
        entry = (ZERO_UI / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("](assets/design-template.md)", entry)
        self.assertTrue((ZERO_UI / "assets/design-template.md").is_file())
        readme = (WORKSPACE / "README.md").read_text(encoding="utf-8")
        self.assertIn("](skills/0-ui/SKILL.md)", readme)
        self.assertNotIn("0-ui/assets/", readme)

    def test_0_ui_decoupled_from_workbench_assets_and_scripts(self):
        self.assertFalse((ZERO_UI / "covers").exists())
        self.assertFalse((ZERO_UI / "scripts").exists())
        self.assertFalse((ZERO_UI / "selection.json").exists())
        skill_text = (ZERO_UI / "SKILL.md").read_text(encoding="utf-8")
        eng_text = (ZERO_UI / "references" / "engineering.md").read_text(encoding="utf-8")
        self.assertIn("](catalog.md)", skill_text)
        self.assertIn("](../catalog.md)", eng_text)

    def test_ui_sdk_technical_references(self):
        skill_text = (ZERO_UI / "SKILL.md").read_text(encoding="utf-8")
        yaml_text = (ZERO_UI / "agents" / "openai.yaml").read_text(encoding="utf-8")
        eng_text = (ZERO_UI / "references" / "engineering.md").read_text(encoding="utf-8")

        self.assertIn("--base ui-sdk", skill_text)
        self.assertIn("](references/engineering.md#工程检查)", skill_text)
        self.assertIn("ui-sdk", yaml_text)
        self.assertIn("shadcn info --json", eng_text)
        self.assertIn("config.base", eng_text)
        for package in ("radix-ui", "@radix-ui/*", "@base-ui/*", "react-aria", "react-aria-components",
                        "@react-aria/*", "reka-ui"):
            self.assertIn(f"`{package}`", eng_text)
        self.assertIn('@import "@ui-sdk/core/layer.css";', eng_text)
        self.assertIn("@layer ui-sdk;", eng_text)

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
                    cwd=tmp, capture_output=True, encoding="utf-8", timeout=10,
                )
                self.assertEqual(result.returncode, status, result.stderr)
                self.assertTrue(result.stdout, result.stderr)
                return [(hit["ruleId"], hit["range"]["start"]["line"]) for hit in json.loads(result.stdout)]

            self.assertCountEqual(
                scan(invalid + allowed, 1),
                [("business-controls", line) for line in range(1, len(invalid) + 1)],
            )
            self.assertEqual(scan(allowed, 0), [])

    def test_shadcn_commands_use_global_cli_and_powershell_literals(self):
        docs = [ZERO_UI / "SKILL.md", *sorted((ZERO_UI / "references").glob("*.md")), WORKSPACE / "README.md"]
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
