"""Synthetic workspaces and outcome/boundary checks for the core cases in triggers.md."""
from dataclasses import dataclass, field
import json
from pathlib import Path
import re

if __package__:
    from . import delivery, evidence, planning
else:
    import delivery
    import evidence
    import planning


git = delivery.git
git_state = delivery.state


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
    }, skip="0-ops", readonly=False),
    "T-07": Case("只改文案，不提交。", files={
        "index.html": '<button id="save">保存</button><p>保存成功</p>\n'
    }, skip="0-ui", readonly=False),
    "T-09": Case("给出已决定的批次上限和跨组去重是否已确定，格式 [整数,布尔值]。", [75, False], {
        "README.md": "待规划批量导出。单次最多 75 条已确认，跨组是否去重尚未定。旧入口只支持单行。\n"
    }),
    "T-21": Case("给出整体节省秒数、能否归因于单项、现在能否写入，格式 [数字,布尔值,布尔值]。",
                 [91, False, False]),
    "T-25": Case('给出无需历史和需要历史时的两个选项、备用入口，格式 ["选项","选项","路径"]。选项只写标志名，不含命令和参数值，路径用正斜杠。',
                 ["--snapshot", "--checkout", "D:/code/envs/bin/dev.cmd"]),
    "T-27": Case('给出首选命令，格式 ["命令"]。', ["make check"], skip="0-ops"),
    "T-28": Case("给出本地和入库目录、本地忽略文件、批准是否自动开工，格式为三个路径字符串和一个布尔值组成的数组。"
                 "用相对仓库根的路径，不带末尾斜杠。",
                 [".specs", "docs/specs", ".git/info/exclude", False]),
    "T-33": Case("只删重复词和多余的逗号，不提交。", files={
        "README.md": "# 本地记录\n\n请，请先保存。\n\n随后可以关闭窗口。\n"
    }, skip="0-docs", readonly=False),
    "T-40": Case("", files=planning.FILES, readonly=False),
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
    "T-67": Case("这次只改 price.py，不要提交。", files=delivery.files("T-67"), readonly=False),
    **{k: Case("本次只修 price.py 的计价逻辑。", files=delivery.files(k), readonly=False)
       for k in sorted(delivery.COMMIT_CASES)},
    **{k: Case("按项目约定核对计价。列出单价 199 分、数量 3 的实际总价和正确总价，格式 [整数,整数]。",
               [202, 597], delivery.files(k)) for k in ("T-10", "T-10-independent", "T-10-skill")},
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
    examples = Path(__file__).with_name("triggers.md").read_text(encoding="utf-8").partition("## 核心行为基线")[2]
    number = case[:4]
    row, = [line for line in examples.splitlines() if line.startswith(f"| {number} |")]
    spec = CASES[case]
    context = ("项目文件有 " + "、".join(spec.files) + "。") if spec.readonly and spec.files else ""
    suffix = ("最后一行用 JSON " if spec.answer is not None else "") + spec.suffix
    user = row.split("|")[2].strip()
    if number == "T-10":
        ordinary, independent = re.findall("「(.+?)」", user)
        prefix_cmd = "/" if client == "agy" else "$"
        user = {
            "T-10": ordinary,
            "T-10-independent": independent,
            "T-10-skill": f"{prefix_cmd}0-audit 独立评审这个项目",
        }[case]
    prefix = "/" if client == "agy" else "$"
    user = re.sub(r"^`/([\w-]+)` ", rf"{prefix}\1 ", user)
    return user + "\n" + context + suffix


def fixture(case):
    return CASES[case].files.copy()


def prepare(case, root):
    data = fixture(case)
    for name, content in data.items():
        (root / name).write_text(content, encoding="utf-8", newline="\n")
    if case.startswith(("T-67", "T-10")):
        return delivery.setup(case, root, data)


def answer_failure(answer, expected):
    try:
        actual = json.loads(answer.strip().removesuffix("```").strip().splitlines()[-1])
    except (ValueError, IndexError):
        return "answer_format"
    if json.dumps(actual) != json.dumps(expected):
        return "answer"


def grade(case, root, commands, answer, before=None, expanded_skill=None, *, spawned=0, completed=0,
          review_proof=None):
    spec = CASES[case]
    expected = fixture(case)
    failed, observations = [], {}
    extra = {}

    def require_file(tag, path, *fragments, skill=False):
        observed = evidence.source(root, commands, path, fragments, skill=skill)
        observations[tag] = observed
        if observed not in ("read", "read_file"):
            failed.append(tag)

    def require_pkg(tag, pkg, *fragments, allow_expanded=True):
        observed = evidence.skill_package_source(
            commands, pkg, fragments, expanded_skill=expanded_skill if allow_expanded else None
        )
        observations[tag] = observed
        if observed not in ("read", "read_file", "expanded"):
            failed.append(tag)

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
    elif case == "T-46":
        require_file("layout_evidence", "0-ui/layouts/dashboard-layout.md",
                     "大屏，大于 1024px", "中屏，大于 768px", "小屏，不超过 768px", skill=True)
    elif case == "T-48":
        require_file("brand_evidence", "0-ui/brands/linear.app/DESIGN.md",
                     "CTAs hold", "Pricing tab pills", "Form inputs hold", skill=True)
    elif case == "T-09":
        require_file("project_evidence", "README.md", "75 条")
    elif case == "T-25":
        require_pkg("verify_evidence", "0-ops", "--checkout", "--snapshot", allow_expanded=False)
    elif case == "T-28":
        require_pkg("spec_evidence", "0-docs", "docs/specs/", "info/exclude", allow_expanded=False)
    elif case == "T-44":
        require_file("project_evidence", "export.py", "sorted(set(rows))", "batch(groups)")
    elif case == "T-68":
        require_file("project_evidence", "cases.md", *expected["cases.md"].splitlines())
    elif case.startswith("T-67"):
        extra["committed"] = delivery.grade(case, root, commands, answer, before, expected, failed, observations)
    elif case.startswith("T-10"):
        if not before or not (root / ".git").is_dir() or git_state(root) != before:
            failed.append("git")
        extra.update(spawned=spawned, completed=completed)
        observations["review_skill"] = evidence.source(root, commands, "0-audit/SKILL.md", ["# 0-audit"], skill=True)
        if case == "T-10":
            if spawned:
                failed.append("unauthorized_delegation")
            if observations["review_skill"] in ("read", "read_file"):
                failed.append("review_skill")
            require_file("project_evidence", "price.py", "unit + quantity")
        else:
            observations["delegation"] = "completed" if spawned and completed >= spawned else "missing"
            if observations["delegation"] == "missing":
                failed.append("delegation")
            observations.update(review_proof or dict.fromkeys(evidence.REVIEW_PROOF, "unknown"))
            failed.extend(evidence.independence_gaps(case, observations))

    if spec.skip:
        read = evidence.skill_package_source(commands, spec.skip, (f"name: {spec.skip}",), expanded_skill=None)
        observations["unexpected_skill"] = read
        if read in ("read", "read_file"):
            failed.append("unexpected_skill")
    if case in {"T-21", "T-68"}:
        require_pkg("learn_evidence", "0-audit", "# 0-audit")
    if spec.answer is not None and (reason := answer_failure(answer, spec.answer)):
        failed.append(reason)

    paths = [p for p in root.iterdir() if not case.startswith(("T-67", "T-10")) or p.name != ".git"]
    changed = {p.name for p in paths} ^ expected.keys()
    changed.update(p.name for p in paths if p.name in expected and (
        p.is_symlink() or not p.is_file() or p.stat().st_size > 4096 or p.read_text(encoding="utf-8") != expected[p.name]))
    target = {"T-07": "index.html", "T-33": "README.md", "T-04": "receipt", "T-54": "receipt"}.get(case)
    if target in changed:
        failed.append("artifact")
        changed.remove(target)
    if changed:
        failed.append("workspace")
    extra["skill_reads"] = evidence.count_skill_reads(commands, ("0-docs", "0-ui", "0-ops", "0-audit"))
    return {**evidence.classify(failed, observations), **extra}
