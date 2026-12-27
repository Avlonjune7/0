from pathlib import Path
import runpy
import unittest


Scanner = runpy.run_path(
    Path(__file__).resolve().parents[1] / "skills/me-tools/scripts/delivery/documents.py"
)["Scanner"]


class DocumentScannerTest(unittest.TestCase):
    def setUp(self):
        self.scan = Scanner()

    def test_only_ui_blueprint_paths_skip_matching(self):
        text = "请先核实安装包的版本，然后备份已有的数据文件。"
        for name in ("skills/me-ui/brands/demo/DESIGN.md", "skills/me-ui/layouts/demo.md",
                     r"skills\me-ui\styles\demo.md"):
            self.scan.add(name, text)
        self.scan.add("README.md", text)
        self.assertEqual(self.scan.pairs, [])
        for name in ("docs/styles/demo.md", "skills/me-ui/brands/demo/setup.md",
                     "skills/me-ui/styles/docs/demo.md", "project/skills/me-ui/layouts/demo.md"):
            self.scan.add(name, text)
            self.assertIn(["README.md:1", f"{name}:1"], self.scan.pairs)

    def test_exact_wrapped_and_nearby_instructions(self):
        text = "部署步骤要求先核实本机的安装目录，确保已有数据库完成备份，然后运行更新脚本，等待自动检查完毕。"
        self.scan.add("a.md", text + "\n\n" + text)
        self.scan.add("b.md", "# 部署\n" + text.replace("本机", "本地"))
        self.assertEqual(self.scan.pairs, [["a.md:1", "a.md:3"], ["a.md:1", "b.md:2"]])
        self.scan.add("c.md", "Check the local installation\nthen verify the previous backup.")
        self.scan.add("d.md", "Check the local installation   then verify the previous backup.")
        self.assertIn(["c.md:1", "d.md:1"], self.scan.pairs)

    def test_commands_across_fences_and_inline(self):
        self.scan.add("a.md", "~~~sh\n$ npm run build\n~~~\n```sh\npython -B verify.py\n```")
        self.scan.add("b.md", "运行 `npm run build` 或 `npm run build`\n\n检查 `python -B verify.py`")
        self.assertEqual(self.scan.pairs, [["a.md:2", "b.md:1"], ["a.md:5", "b.md:3"]])

    def test_one_pair_for_both_command_and_prose(self):
        line = "发布之前需要执行 `python -B scripts/verify.py`。"
        self.scan.add("a.md", line)
        self.scan.add("b.md", line)
        self.assertEqual(self.scan.pairs, [["a.md:1", "b.md:1"]])

    def test_headings_short_templates_and_noncommands(self):
        text = ("# 常见问题和解答以及项目详细的安装说明\n\nOK\n\n| 字段 | 类型 | 说明 |\n\n"
                "```python\nprint('ignore this line of code in this example')\n```\n`git status`")
        self.scan.add("a.md", text)
        self.scan.add("b.md", text)
        self.assertEqual(self.scan.pairs, [])

    def test_exact_matches_survive_large_groups(self):
        text = "请先核实安装包的版本，然后备份已有的数据文件。"
        self.scan.add("a.md", "\n\n".join([text] * 200))
        self.assertEqual(len(self.scan.pairs), 199)
        self.assertEqual(self.scan.pairs[-1], ["a.md:1", "a.md:399"])

    def test_signatures_follow_both_blocks_across_line_moves(self):
        text = "部署步骤要求先核实本机的安装目录，确保已有数据库完成备份，然后运行更新脚本，等待自动检查完毕。"

        def signatures(prefix, change):
            scan = Scanner()
            scan.add("a.md", prefix + text)
            scan.add("b.md", text.replace("本机", change))
            self.assertEqual(len(scan.signatures), len(scan.pairs))
            self.assertEqual(len(scan.signatures), 1)
            return scan.signatures

        original = signatures("", "本地")
        self.assertEqual(original, signatures("\n\n", "本地"))
        self.assertNotEqual(original, signatures("", "本端"))
