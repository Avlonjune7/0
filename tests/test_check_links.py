"""Exercise the Markdown link checker through its command-line interface."""

from contextlib import redirect_stdout
import io
import json
import runpy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


WORKSPACE = Path(__file__).resolve().parents[1]
SCRIPT = WORKSPACE / "skills" / "0-docs" / "scripts" / "check_links.py"
CHECK_LINKS_MAIN = runpy.run_path(str(SCRIPT))["main"]


class CheckLinksTest(unittest.TestCase):
    def setUp(self):
        self.fixture = tempfile.TemporaryDirectory()
        self.addCleanup(self.fixture.cleanup)
        self.root = Path(self.fixture.name) / "project"
        self.root.mkdir()

    def write(self, file, content=""):
        path = self.root / file
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def run_checker(self, *files, cli_subprocess=False):
        str_args = ["--root", str(self.root), *(str(f) for f in files)]
        if cli_subprocess:
            result = subprocess.run(
                [sys.executable, "-B", str(SCRIPT), *str_args],
                capture_output=True, text=True, encoding="utf-8", check=False,
            )
            self.assertEqual(result.stderr, "")
            return result.returncode, json.loads(result.stdout)
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = CHECK_LINKS_MAIN(str_args)
        return code, json.loads(buf.getvalue())

    def test_common_links_and_anchors(self):
        tick = chr(96)
        self.write(
            "docs/项目 指南.md",
            f"# 使用 _说明_\n\n# 重复\n\n## 重复\n\n设置\n---\n\n# 命令 {tick}git_status{tick}\n",
        )
        self.write("docs/example (1).txt")
        self.write("docs/图.svg")
        self.write("README.md", """# 自身示例

<a id="manual-anchor"></a>
[本文](#%E8%87%AA%E8%BA%AB%E7%A4%BA%E4%BE%8B)
[指南](docs/项目%20指南.md#使用-说明)
[引用][GUIDE]
[另一个][]
[GUIDE]
[锚点](#manual-anchor)
[示例](docs/example%20(1).txt)
![图](/docs/图.svg)
[命令](docs/项目%20指南.md#命令-git_status)
[外链](https://example.invalid)

[guide]: <docs/项目 指南.md#重复-1> "指南"
[另一个]: docs/项目%20指南.md#设置
""")
        code, report = self.run_checker("README.md", cli_subprocess=True)
        self.assertEqual(code, 0, report)
        self.assertEqual(report["checked"], 9, report)
        self.assertEqual(report["skipped_external"], 1)
        self.assertEqual(report["unverified"], [])

    def test_referenced_input_anchors_and_original_line_numbers(self):
        self.write("target.md", "Heading\n=======\n# Heading\n")
        self.write("README.md", "Introduction\n`inline\n[hidden](missing.md)\ncode`\n"
                   "[First](target.md#heading)\n[Second][id]\n\n[id]: target.md#heading-1\n"
                   "[Missing](target.md#missing)\n")
        code, report = self.run_checker("README.md", "target.md")
        self.assertEqual(code, 1, report)
        self.assertEqual(report["checked"], 3)
        self.assertEqual([item["line"] for item in report["broken"]], [9])
        self.assertEqual(report["unverified"], [])

    def test_code_spans_distinguish_reference_labels(self):
        self.write("README.md", """[`one`] [`two`] [`two`][] [alias][`ONE`]
`[hidden](ignored.md)`

[`one`]: README.md
[`two`]: missing.md
""")
        code, report = self.run_checker("README.md")
        self.assertEqual(code, 1, report)
        self.assertEqual(report["checked"], 4)
        self.assertEqual([item["target"] for item in report["broken"]], ["missing.md", "missing.md"])
        self.assertEqual(report["unverified"], [])

    def test_list_indentation_is_relative_to_parent_content(self):
        self.write("README.md", """- Parent
    - [Child](missing.md)
      [Continuation](README.md)
      [Private](/ssh.md#hidden)
      ~~~
      [Fenced](ignored.md)
      ~~~

          [Code](ignored.md)
    1. [Ordered](ordered.md)

Outside

    - [Code](ignored.md)
""")
        code, report = self.run_checker("README.md")
        self.assertEqual(code, 1, report)
        self.assertEqual(report["checked"], 3)
        self.assertEqual(report["skipped_private"], 1)
        self.assertEqual([(item["line"], item["target"]) for item in report["broken"]],
                         [(2, "missing.md"), (10, "ordered.md")])
        self.assertEqual(report["unverified"], [])

    def test_only_unverified_is_not_success(self):
        self.write("README.md", "[outside](../outside.md)")
        for args in ((), ("--summary-only",)):
            code, report = self.run_checker(*args, "README.md")
            self.assertEqual(code, 1, report)
            self.assertEqual(report["error_summary"]["unverified"], {"target outside the project root": 1})

    def test_broken_and_unverified_targets(self):
        self.write("target.md", "# Existing")
        self.write("outside.md", "# Outside")
        self.write("source.py")
        self.write("README.md", """[Missing](absent.md)
[Bad anchor](target.md#absent)
[Line reference](source.py#L1)
[Outside](../outside.md)
[Strange](one two.md)
[Other][missing-reference]
""")
        code, report = self.run_checker("README.md")
        self.assertEqual(code, 1, report)
        self.assertEqual([item["line"] for item in report["broken"]], [1, 2])
        self.assertEqual([item["line"] for item in report["unverified"]], [3, 4, 5, 6])
        self.assertEqual(report["unverified"][-1]["reason"], "reference definition not found")

    def test_code_comments_and_external_handles_are_skipped(self):
        self.write("README.md", """~~~~md
# Ghost
[fenced](absent.md)
~~~~

""" + chr(96) + "[inline](absent.md) <!--" + chr(96) + """

    [indented](absent.md)

<!-- [comment](absent.md) -->
[Remote](//example.invalid/foo.md)
[Real](README.md)
[Ignored heading](#ghost)
""")
        code, report = self.run_checker("README.md")
        self.assertEqual(code, 1, report)
        self.assertEqual(report["checked"], 2)
        self.assertEqual(report["skipped_external"], 1)
        self.assertEqual([item["target"] for item in report["broken"]], ["#ghost"])
        self.assertEqual(report["unverified"], [])

    def test_missing_input_returns_input_error(self):
        self.write("README.md", "[Self](README.md)")
        code, report = self.run_checker("README.md", "missing.md")
        self.assertEqual(code, 2, report)
        self.assertEqual(report["files"], ["README.md"])
        self.assertEqual(report["checked"], 1)
        self.assertEqual(report["input_errors"][0]["file"], "missing.md")

    def test_input_outside_project_is_rejected(self):
        outside = self.root.parent / "outside.md"
        outside.write_text("[Outside](missing.md)", encoding="utf-8")
        for path in ("../outside.md", outside):
            with self.subTest(path=path):
                code, report = self.run_checker(path)
                self.assertEqual(code, 2, report)
                self.assertEqual(report["files"], [])
                self.assertEqual(report["input_errors"][0]["file"], str(Path(path)))
                self.assertEqual(report["checked"], 0)

    def test_private_root_notes_are_skipped_as_inputs_and_link_targets(self):
        for name in ("PRIVATE.md", "ssh.md"):
            self.write(name, "[private](not-for-output.md)")
        self.write("docs/ssh.md", "# Guide")
        self.write("docs/index.md", """[Local](../%50RIVATE.md#local)
[Legacy](/ssh.md?not-for-output#local)
[Manual](ssh.md#guide)
""")
        code, report = self.run_checker("docs/index.md", "PRIVATE.md", self.root / "ssh.md")
        self.assertEqual(code, 0, report)
        self.assertEqual(report["files"], ["docs/index.md"])
        self.assertEqual(report["checked"], 1)
        self.assertEqual(report["skipped_private"], 4)
        self.assertNotIn("not-for-output", json.dumps(report))

    def test_alias_to_private_note_is_skipped(self):
        self.write("Private.MD", "[private](missing.md)")
        try:
            (self.root / "alias.md").symlink_to("Private.MD")
        except OSError as error:
            self.skipTest(str(error))
        self.write("README.md", "[Alias](alias.md#local)")
        code, report = self.run_checker("README.md", "alias.md")
        self.assertEqual(code, 0, report)
        self.assertEqual(report["skipped_private"], 2)
        self.assertEqual(report["files"], ["README.md"])

    def test_invalid_utf8_input_and_anchor_are_reported(self):
        (self.root / "invalid.md").write_bytes(b"# \xff")
        self.write("README.md", "[Invalid encoding](invalid.md#test)")
        code, report = self.run_checker("README.md", "invalid.md")
        self.assertEqual(code, 2, report)
        self.assertEqual(report["input_errors"][0]["file"], "invalid.md")
        self.assertEqual(report["unverified"][0]["reason"], "target Markdown could not be read as UTF-8")

    def test_fence_inside_html_comment_does_not_hide_following_broken_links(self):
        self.write("README.md", "<!--\n```\n-->\n[Broken](missing.md)\n")
        code, report = self.run_checker("README.md")
        self.assertEqual(code, 1, report)
        self.assertEqual([item["target"] for item in report["broken"]], ["missing.md"])

    def test_llms_txt_supported_as_markdown_input_and_anchor_target(self):
        self.write("docs/api.md", "# Auth API\n")
        self.write("public/llms.txt", "# Product\n\n> Summary\n\n## Docs\n\n- [Auth](/docs/api.md#auth-api)\n- [External](https://example.invalid/docs)\n")
        self.write("README.md", "[LLM Index](public/llms.txt#docs)\n")
        code, report = self.run_checker("README.md", "public/llms.txt")
        self.assertEqual(code, 0, report)
        self.assertEqual(report["files"], ["README.md", "public/llms.txt"])
        self.assertEqual(report["checked"], 2)
        self.assertEqual(report["skipped_external"], 1)

    def test_error_summary_groups_by_error_type_and_summary_only_mode(self):
        self.write("target.md", "# Existing")
        self.write("source.py")
        self.write("README.md", """[Missing1](absent1.md)
[Missing2](absent2.md)
[BadAnchor](target.md#nope)
[NonMd1](source.py#L1)
[NonMd2](source.py#L2)
[MissingRef][no-def]
""")
        code, report = self.run_checker("README.md")
        self.assertEqual(code, 1, report)
        self.assertEqual(report["error_summary"], {
            "broken": {
                "target does not exist": 2,
                "Markdown anchor does not exist": 1,
            },
            "unverified": {
                "anchor belongs to a non-Markdown target": 2,
                "reference definition not found": 1,
            },
            "input_errors": {},
        })

        code_s, summary = self.run_checker("--summary-only", "README.md")
        self.assertEqual(code_s, 1, summary)
        self.assertNotIn("files", summary)
        self.assertEqual(summary["file_count"], 1)
        self.assertNotIn("broken", summary)
        self.assertNotIn("unverified", summary)
        self.assertNotIn("input_errors", summary)
        self.assertEqual((summary["broken_count"], summary["unverified_count"], summary["input_error_count"]), (3, 3, 0))
        self.assertEqual(summary["error_summary"], report["error_summary"])

        code_in, summary_in = self.run_checker("--summary-only", "README.md", "missing.md")
        self.assertEqual(code_in, 2, summary_in)
        self.assertEqual(summary_in["input_error_count"], 1)
        self.assertEqual(summary_in["error_summary"]["input_errors"], {"FileNotFoundError": 1})


if __name__ == "__main__":
    unittest.main()
