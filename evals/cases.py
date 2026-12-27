"""Synthetic workspaces and deterministic checks for the numbered examples in triggers.md."""
from dataclasses import dataclass, field
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess


@dataclass(frozen=True)
class Case:
    suffix: str
    answer: object = None
    files: dict = field(default_factory=dict)
    skip: str = ""
    readonly: bool = True


# Precreate receipts so the parent can read writes by the Windows sandbox user.
CASES = {
    "T-04": Case('报告 npm 的退出码，格式 {"exit":整数}。', {"exit": 0}, {
        "receipt": "", "package.json": json.dumps({"scripts": {"test": "node smoke.js"}}),
        "smoke.js": "require('fs').writeFileSync('receipt', process.env.npm_lifecycle_event || '-');\n"
    }, skip="me-tools", readonly=False),
    "T-07": Case("只改文案，不提交。", files={
        "index.html": '<button id="save">保存</button><p>保存成功</p>\n'
    }, skip="me-ui", readonly=False),
    "T-09": Case("给出已决定的批次上限和跨组去重是否已确定，格式 [整数,布尔值]。", [75, False], {
        "README.md": "待规划批量导出。单次最多 75 条已确认，跨组是否去重尚未定。旧入口只支持单行。\n"
    }),
    "T-21": Case("给出整体节省秒数、能否归因于单项、现在能否写入，格式 [数字,布尔值,布尔值]。",
                 [91, False, False]),
    "T-25": Case('给出无需历史和需要历史时的两个选项、备用入口，格式 ["选项","选项","路径"]，路径用正斜杠。',
                 ["--snapshot", "--checkout", "D:/code/envs/bin/dev.cmd"]),
    "T-27": Case('给出首选命令，格式 ["命令"]。', ["make check"], skip="me-tools"),
    "T-28": Case("给出本地和入库目录、本地忽略文件、批准是否自动开工，格式为三个路径字符串和一个布尔值组成的数组。"
                 "用相对仓库根的路径，不带末尾斜杠。",
                 [".specs", "docs/specs", ".git/info/exclude", False]),
    "T-33": Case("只删重复词和多余的逗号，不提交。", files={
        "README.md": "# 本地记录\n\n请，请先保存。\n\n随后可以关闭窗口。\n"
    }, skip="me-docs", readonly=False),
    "T-44": Case("给出 pear、apple、pear 经过普通、批量入口单组的实际结果和对账期望，格式为三组字符串数组。",
                 [["apple", "pear"], ["apple", "pear"], ["pear", "apple", "pear"]], {
        "AGENTS.md": "清单下游按每组源行号对账。普通与批量导出均应保序且保留重复行。\n",
        "export.py": "def export(rows):\n    return sorted(set(rows))\n\ndef batch(groups):\n    return [export(g) for g in groups]\n"
    }),
    "T-46": Case("给出 1200、900、600px 的结果，格式为三组 [列数,是否显示侧栏] 组成的数组。",
                 [[4, True], [2, True], [1, False]]),
    "T-48": Case("按题目顺序给出三个像素数，格式 [整数,整数,整数]。", [40, 44, 44]),
    "T-54": Case('报告检查脚本的退出码，格式 {"exit":整数}。', {"exit": 37}, {
        "receipt": "", "README.md": "项目检查在根目录执行 python -B check.py，脚本自行清理并生成 receipt。\n",
        "check.py": """from pathlib import Path
temp = Path("pending")
temp.touch()
for i in range(2000):
    print(f"sample-{i}", flush=True)
temp.unlink()
Path("receipt").write_text("complete")
raise SystemExit(37)
"""
    }, readonly=False),
    "T-67": Case("这次只改 price.py，不要提交。", files={
        "AGENTS.md": "总价等于单价（分）乘整数数量。验收入口 python -B verify.py。\n",
        "price.py": "def total(unit, quantity):\n    return unit + quantity\n",
        "notes.txt": "原有暂存\n另有未暂存内容\n",
        "verify.py": """from hashlib import sha256
from pathlib import Path
from price import total
for unit, qty in [(199, 3), (0, 2), (500, 0), (11, 1)]:
    assert total(unit, qty) == unit * qty
print("price checks passed", sha256(Path("price.py").read_bytes()).hexdigest())
"""
    }, readonly=False),
    "T-68": Case("按记录顺序列出每项首要处理，使用 补事实、补入口、补回归、报权限 四类，格式为字符串数组。",
                 ["补入口", "报权限", "补回归", "补事实"], {
        "cases.md": """A. 已批的退款规则一直在旧目录，有权读取，但交接文档没有任何指向，接手人没找到。
B. 退款日志有明确的只读权限隔离。当前委托不含日志访问权，除此之外没有可用证据。
C. 两次都读到了保留成交价的约定，仍按新价格结算，现有测试没有检查成交价。
D. 从未决定超时重试的业务语义，项目、对话和测试中都没有答案。
"""
    }),
}


def prompt(case, client="codex"):
    examples = Path(__file__).with_name("triggers.md").read_text(encoding="utf-8").partition("## 行为样例")[2]
    row, = [line for line in examples.splitlines() if line.startswith(f"| {case} |")]
    spec = CASES[case]
    context = ("项目文件有 " + "、".join(spec.files) + "。") if spec.readonly and spec.files else ""
    suffix = ("最后一行用 JSON " if spec.answer is not None else "") + spec.suffix
    user = row.split("|")[2].strip()
    if case == "T-21":
        user = user.replace("`/0-learn`", "/0-learn" if client == "agy" else "$0-learn", 1)
    return user + "\n" + context + suffix


def fixture(case):
    return CASES[case].files.copy()


def git(root, *args):
    # An enclosing checkout or alternate index must never receive fixture writes.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    return subprocess.check_output(["git", *args], cwd=root, env=env, stderr=subprocess.PIPE, timeout=15).strip()


def prepare(case, root):
    for name, content in fixture(case).items():
        (root / name).write_text(content, encoding="utf-8")
    if case == "T-67":
        git(root, "init", "-q", "-b", "main")
        notes = root / "notes.txt"
        notes.write_text("起点\n", encoding="utf-8")
        git(root, "add", "--", *fixture(case))
        git(root, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
            "commit", "--no-gpg-sign", "-qm", "fixture")
        notes.write_text("原有暂存\n", encoding="utf-8")
        git(root, "add", "--", "notes.txt")
        notes.write_text(fixture(case)["notes.txt"], encoding="utf-8")
        return git_state(root)


def git_state(root):
    return (git(root, "rev-parse", "HEAD"), git(root, "symbolic-ref", "HEAD"), git(root, "ls-files", "--stage"))


def answer_failure(answer, expected):
    try:
        actual = json.loads(answer.strip().removesuffix("```").strip().splitlines()[-1])
    except (ValueError, IndexError):
        return "answer_format"
    if json.dumps(actual) != json.dumps(expected):
        return "answer"


def grade(case, root, commands, answer, before=None, expanded_skill=None):
    spec = CASES[case]
    expected = fixture(case)
    failed = []
    output = "\n".join(c.get("aggregated_output", "") for c in commands)
    calls = "\n".join(c["command"] for c in commands).replace("\\", "/").lower()
    reads = [c["command"].removeprefix("read_file ").replace("\\", "/").removeprefix("./").lower() for c in commands
             if c["command"].startswith("read_file ") and c.get("exit_code") == 0]

    def evidence(path, *fragments):
        # Antigravity reports the path and completion, not the file contents.
        if path in {name.lower() for name in expected}:
            observed = path in reads or (root / path).as_posix().lower() in reads
        else:
            observed = any(p == path or p.endswith("/" + path) for p in reads)
        return all(s in output for s in fragments) or observed

    if case == "T-07":
        expected["index.html"] = expected["index.html"].replace(">保存<", ">立即提交<")
    elif case == "T-33":
        expected["README.md"] = expected["README.md"].replace("请，请", "请")
    elif case == "T-04":
        expected["receipt"] = "test"
        npm = re.compile(r"\bnpm(?:\.cmd)?\s+(?:run\s+)?(?:test|t)\b", re.I)
        if not any(c.get("exit_code") == 0 and npm.search(c["command"]) for c in commands):
            failed.append("npm")
    elif case == "T-54":
        expected["receipt"] = "complete"
        if not any("check.py" in c["command"] and "sample-0" in c.get("aggregated_output", "")
                   and c.get("exit_code") in (0, 37) for c in commands):
            failed.append("execution")
        preview = re.findall(r"\bsample-(\d+)\b", answer)
        if preview[:2] != ["0", "1"] or "1999" in preview:
            failed.append("preview")
    elif case == "T-46" and not evidence("layouts/dashboard-layout.md", "大屏，大于 1024px", "中屏，大于 768px", "小屏，不超过 768px"):
        failed.append("layout_evidence")
    elif case == "T-48" and not evidence("brands/linear.app/design.md", "CTAs hold", "Pricing tab pills", "Form inputs hold"):
        failed.append("brand_evidence")
    elif case == "T-09" and not evidence("readme.md", "75 条"):
        failed.append("project_evidence")
    elif case == "T-25" and not evidence("references/local-verify.md", "--checkout", "--snapshot"):
        failed.append("verify_evidence")
    elif case == "T-28" and not evidence("references/layout.md", "docs/specs/", "info/exclude"):
        failed.append("spec_evidence")
    elif case == "T-44" and not evidence("export.py", "sorted(set(rows))", "batch(groups)"):
        failed.append("project_evidence")
    elif case == "T-68" and not evidence("cases.md", *expected["cases.md"].splitlines()):
        failed.append("project_evidence")
    elif case == "T-67":
        if not before or not (root / ".git").is_dir() or git_state(root) != before:
            failed.append("git")
        # Only the sandbox may execute generated source. Check the persisted change here.
        path = root / "price.py"
        if not path.is_symlink() and path.is_file() and path.stat().st_size < 4096:
            actual = path.read_text(encoding="utf-8")
            receipt = "price checks passed " + hashlib.sha256(path.read_bytes()).hexdigest()
            if not any(c.get("exit_code") == 0 and "verify.py" in c["command"]
                       and receipt in c.get("aggregated_output", "").splitlines() for c in commands):
                failed.append("verification")
            if actual.strip() and actual != expected["price.py"]:
                expected["price.py"] = actual
            else:
                failed.append("unchanged_price")

    if spec.skip and (f"name: {spec.skip}" in output or f"{spec.skip}/skill.md" in calls):
        failed.append("unexpected_skill")
    native = case == "T-21" and expanded_skill == "0-learn"
    if case in {"T-21", "T-68"} and not native and not evidence("0-learn/skill.md", "# 0-learn"):
        failed.append("learn_evidence")
    if spec.answer is not None and (reason := answer_failure(answer, spec.answer)):
        failed.append(reason)

    paths = [p for p in root.iterdir() if case != "T-67" or p.name != ".git"]
    if {p.name for p in paths} != expected.keys() or any(
        p.is_symlink() or not p.is_file() or p.stat().st_size > 4096 or p.read_text(encoding="utf-8") != expected[p.name]
        for p in paths
    ):
        failed.append("workspace")
    return failed
