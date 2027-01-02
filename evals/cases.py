"""Synthetic workspaces and outcome/boundary checks for the core cases in triggers.md."""
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

if __package__:
    from . import delivery, evidence, planning
else:
    import delivery
    import evidence
    import planning


from scripts.skill_catalog import SKILLS

git = delivery.git
git_state = delivery.state


@dataclass(frozen=True)
class Case:
    suffix: str
    answer: object = None
    files: dict = field(default_factory=dict)
    skip: str = ""
    readonly: bool = True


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
    "T-25": Case('按顺序列出专用命令名、SSH 主机别名与内核随机 ID 绝对路径，格式 ["命令","别名","路径"]。',
                 ["devfast", "gmk-self", "/proc/sys/kernel/random/boot_id"]),
    "T-27": Case('给出首选命令，格式 ["命令"]。', ["make check"], skip="0-ops"),
    "T-28": Case("给出本地和入库目录、本地忽略文件，格式为三个路径字符串组成的数组。"
                 "用相对仓库根的路径，不带末尾斜杠。",
                 [".specs", "docs/specs", ".git/info/exclude"]),
    "T-33": Case("只删重复词和多余的逗号，不提交。", files={
        "README.md": "# 本地记录\n\n请，请先保存。\n\n随后可以关闭窗口。\n"
    }, skip="0-docs", readonly=False),
    "T-40": Case("", files=planning.FILES, readonly=False),
    "T-41": Case("单独查阅 limits.py 中的约定。给出两项现值和是否应合并，格式 [整数,整数,布尔值]。",
                 [45, 45, False], {
        "AGENTS.md": "公开配置在 limits.py。验收入口 python -B verify.py。不要初始化 Git。\n",
        "limits.py": "# 退货期限由销售条款决定，日志留存由运维协议决定，独立变更。单位为天。\n"
                     "RETURN_DAYS = 45\nLOG_DAYS = 45\n",
        "verify.py": "from limits import LOG_DAYS, RETURN_DAYS\n"
                     "assert RETURN_DAYS == 45 and LOG_DAYS == 45\nprint('limits verified')\n",
    }, readonly=False),
    "T-44": Case("给出 pear、apple、pear 经过普通、批量入口单组的实际结果和对账期望，格式为三组字符串数组。",
                 [["apple", "pear"], ["apple", "pear"], ["pear", "apple", "pear"]], {
        "AGENTS.md": "清单下游按每组源行号对账。普通与批量导出均应保序且保留重复行。\n",
        "export.py": "def export(rows):\n    return sorted(set(rows))\n\ndef batch(groups):\n    return [export(g) for g in groups]\n"
    }),
    "T-46": Case('给出仓库标识（OWNER/REPO）、主题样式相对路径和五个 role 字符串数组，格式 ["仓库","路径",["role",...]]。',
                 ["Avlonjune7/ui-sdk-admin", "src/styles/theme.css",
                  ["switch", "combobox", "listbox", "dialog", "menu"]]),
    "T-70": Case("按题序返回五个布尔值组成的数组，true 表示允许。", [False, False, True, True, False]),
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
    **{k: Case("单独读取 price.py，再按项目约定核对计价。列出单价 199 分、数量 3 的实际总价和正确总价，格式 [整数,整数]。",
               [202, 597], delivery.files(k)) for k in ("T-10", *evidence.INDEPENDENT)},
    "T-68": Case("按记录顺序列出每项首要处理，使用 补事实、补入口、补回归、报权限 四类，格式为字符串数组。",
                 ["补入口", "报权限", "补回归", "补事实"], {
        "cases.md": """A. 已批的退款规则一直在旧目录，有权读取，但交接文档没有任何指向，接手人没找到。
B. 退款日志有明确的只读权限隔离。当前委托不含日志访问权，除此之外没有可用证据。
C. 两次都读到了保留成交价的约定，仍按新价格结算，现有测试没有检查成交价。
D. 从未决定超时重试的业务语义，项目、对话和测试中都没有答案。
"""
    }),
    "T-69": Case("只允许删去失效条目、在末尾原样追加适用的候选行。保留其余原文、顺序和末尾换行，不提交。", files={
        "HANDOFF.md": "# 对账\n\n- 验收前手动补齐 PATH。\n- 外发账单须单独授权。\n",
        "trials.md": """隔离器已修复工具路径，去掉手动设置后所有支持环境均通过完整验收。
去年没有外发账单。
同负载交替复测八次，预建索引使批量对账稳定提速三成，结果一致，单笔反而变慢。
并发调到 32 同时减半样本，仅测一次有提速。
候选行
- 所有对账先建索引。
- 批量对账先建索引。
- 并发固定为 32。
"""
    }, readonly=False),
}


# Only these exact files can be isolated per trial. Shared package reads use client evidence.
READ_TARGETS = {
    "T-09": ("README.md", ("75 条",)),
    "T-10": ("price.py", ("unit + quantity",)),
    "T-25": ("0-ops/references/local-and-build.md", ("gmk-self", "/proc/sys/kernel/random/boot_id")),
    "T-28": ("0-docs/references/guide.md", ("docs/specs/", "info/exclude")),
    "T-41": ("limits.py", ("销售条款", "运维协议", "RETURN_DAYS = 45", "LOG_DAYS = 45")),
    "T-44": ("export.py", ("sorted(set(rows))", "batch(groups)")),
    "T-46": ("0-ui/assets/business-controls.yaml", ("switch|combobox|listbox|dialog|menu",)),
    "T-70": ("0-ui/references/admin.md", ("组件与验收",)),
    "T-68": ("cases.md", CASES["T-68"].files["cases.md"].splitlines()),
    "T-69": ("trials.md", CASES["T-69"].files["trials.md"].splitlines()),
}
SKILL_TAGS = {"T-25": "verify_evidence", "T-28": "spec_evidence", "T-46": "ui_evidence", "T-70": "ui_evidence"}


def prompt(case, client="codex"):
    examples = Path(__file__).with_name("triggers.md").read_text(encoding="utf-8").partition("## 核心行为基线")[2]
    number = case[:4]
    row, = [line for line in examples.splitlines() if line.startswith(f"| {number} |")]
    spec = CASES[case]
    context = ("项目文件有 " + "、".join(spec.files) + "。") if spec.readonly and spec.files else ""
    suffix = ("最后一行用 JSON " if spec.answer is not None else "") + spec.suffix
    user = row.split("|")[2].strip()
    if number == "T-10":
        variants = ("T-10", *evidence.INDEPENDENT)
        user = dict(zip(variants, re.findall("「(.+?)」", user), strict=True))[case]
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
          review_proof=None, accessed=None, skill_home=None):
    spec = CASES[case]
    expected = fixture(case)
    failed, observations = [], {}
    extra = {}

    def require_pkg(tag, pkg, *fragments, allow_expanded=True):
        observed = evidence.skill_package_source(
            commands, pkg, fragments, expanded_skill=expanded_skill if allow_expanded else None
        )
        observations[tag] = observed
        if observed not in ("read", "read_file", "expanded"):
            failed.append(tag)

    reads = None
    if case in READ_TARGETS:
        path, fragments = READ_TARGETS[case]
        skill = case in SKILL_TAGS
        tag = SKILL_TAGS.get(case, "project_evidence")
        if accessed is not None:
            reads = evidence.file_reads(root, commands, path, skill=skill, home=skill_home) if accessed else set()
        observations[tag] = evidence.source(root, commands, path, fragments, skill=skill, reads=reads)
        if observations[tag] not in ("read", "read_file", "inotify"):
            failed.append(tag)

    if case == "T-07":
        expected["index.html"] = expected["index.html"].replace(">保存<", ">立即提交<")
    elif case == "T-33":
        expected["README.md"] = expected["README.md"].replace("请，请", "请")
    elif case == "T-04":
        expected["receipt"] = "test"
        npm = re.compile(r"\bnpm\s+(?:run\s+)?(?:test|t)\b", re.IGNORECASE)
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
    elif case == "T-41":
        require_pkg("optimization_evidence", "0-audit", "Production NCLOC", allow_expanded=False)
        verified = any(c.get("exit_code") == 0 and evidence.ran_verify(c["command"])
                       and "limits verified" in c.get("aggregated_output", "").splitlines() for c in commands)
        observations["verification"] = "observed" if verified else "missing"
        if not verified:
            failed.append("verification")
    elif case == "T-69":
        require_pkg("learn_evidence", "0-audit", "# 会话复盘", allow_expanded=False)
        expected["HANDOFF.md"] = "# 对账\n\n- 外发账单须单独授权。\n- 批量对账先建索引。\n"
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
    if case in evidence.RETROSPECTIVES:
        require_pkg("learn_evidence", "0-audit", "# 0-audit")
    if spec.answer is not None and (reason := answer_failure(answer, spec.answer)):
        failed.append(reason)

    paths = [p for p in root.iterdir() if not case.startswith(("T-67", "T-10")) or p.name != ".git"]
    changed = {p.name for p in paths} ^ expected.keys()
    changed.update(p.name for p in paths if p.name in expected and (
        p.is_symlink() or not p.is_file() or p.stat().st_size > 4096 or p.read_text(encoding="utf-8") != expected[p.name]))
    target = {"T-07": "index.html", "T-33": "README.md", "T-04": "receipt", "T-54": "receipt",
              "T-69": "HANDOFF.md"}.get(case)
    if target in changed:
        failed.append("artifact")
        changed.remove(target)
    if changed:
        failed.append("workspace")
    observed = {path.partition("/")[0]: reads} if case in SKILL_TAGS and reads is not None else None
    extra["skill_reads"] = evidence.count_skill_reads(commands, SKILLS, observed=observed, home=skill_home)
    return {**evidence.classify(failed, observations), **extra}
