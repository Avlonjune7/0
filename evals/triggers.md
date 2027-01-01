# 提示词行为回归与消融

## 按需实测

日常总验收（`python -B scripts/verify.py`）只跑确定性程序检查与单测，不消耗模型额度。改动常驻指引、技能触发描述或核心边界规则后，按需选取受影响的题号调用本机 CLI 实测（[执行器](run.py) 与 [样本定义](cases.py) 在系统临时目录合成最小项目，仅校验外部可观测结果、读写边界与包级证据，输出脱敏 JSONL）：

```powershell
python -B evals/run.py T-04 T-07 T-33 T-54 --model gpt-6.3-astra
python -B evals/run.py T-09 T-44 --client agy --model gemini-4-neon-low
python -B evals/run.py T-10 T-10-independent T-10-skill T-10-named --model gpt-6.3-astra --discovery local
python -B evals/run.py T-40 T-67 T-67-clean T-67-mixed T-67-same T-67-fail --model gpt-6.3-astra
```

Windows 上的 Codex 评测使用客户端事件核验读取。

## 隔离对照与消融

用同一份[执行器](run.py)和题库对比两个版本。下面的 PowerShell 示例在仓库根目录运行，基线取 `HEAD`，候选取当前工作区。每组只在临时目录中部署全局指引、角色与技能，仅链接本机已有的 Codex 文件登录凭据。由 [compare.py](compare.py) 比较结果，输出目录保留脱敏记录和文件摘要。

```powershell
@'
import difflib
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

def digest(profile):
    paths = [profile / ".codex/AGENTS.md", profile / ".codex/agents", profile / ".agents/skills"]
    files = (f for p in paths for f in ([p] if p.is_file() else p.rglob("*")) if f.is_file())
    return [f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.relative_to(profile).as_posix()}\n"
            for f in sorted(files)]

out = Path(tempfile.mkdtemp(prefix="zero-eval-"))
print(out)
base = out / "base"
base.mkdir()
archive = subprocess.check_output(["git", "archive", "HEAD", "global/AGENTS.md", "agents", "skills"])
subprocess.run(["tar", "-xf", "-", "-C", base], input=archive, check=True)
auth = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")) / "auth.json"
hashes = {}
for version, src in (("base", base), ("new", Path.cwd())):
    with tempfile.TemporaryDirectory(dir=os.environ["LOCALAPPDATA"], prefix="zero-eval-") as tmp:
        profile = Path(tmp).resolve()
        client = profile / ".codex"
        client.mkdir()
        (client / "auth.json").symlink_to(auth.resolve(strict=True))
        shutil.copyfile(src / "global/AGENTS.md", client / "AGENTS.md")
        shutil.copytree(src / "agents", client / "agents")
        shutil.copytree(src / "skills", profile / ".agents/skills")
        env = dict(os.environ, HOME=str(profile), USERPROFILE=str(profile), CODEX_HOME=str(client))
        hashes[version] = digest(profile)
        (out / f"{version}.sha256").write_text("".join(hashes[version]), encoding="utf-8")
        with (out / f"{version}.jsonl").open("wb") as result:
            run = subprocess.run([sys.executable, "-B", "evals/run.py", "T-07", "T-44", "T-54",
                                  "--model", "gpt-6.3-astra", "--effort", "ultra", "--jobs", "2",
                                  "--expect-global", src / "global/AGENTS.md"], env=env, stdout=result)
            if run.returncode not in (0, 1) or not result.tell():
                raise SystemExit(f"{version} 评测未完成")
        if hashes[version] != digest(profile):
            raise SystemExit(f"{version} 评测期间文件发生变化")
print("".join(difflib.unified_diff(hashes["base"], hashes["new"], "base", "new")))
raise SystemExit(subprocess.call([sys.executable, "-B", "evals/compare.py", out / "base.jsonl", out / "new.jsonl"]))
'@ | python -B -X utf8 -
```

1. **核对两组环境**　文件摘要应只出现预期差异。相同内容只能说明重复测量。摘要证明部署版本，技能展开、读取与独评派生仍看各题证据。固定客户端、模型、推理档位、权限和输入。快速回归默认 `low`，升级或改变关键策略时另按日常档位复测。隔离 CLI 不继承日常记忆和用户配置，原生弹窗、主动并行等交互在对应客户端单独核验。
2. **单变量消融**　同时改动两项规则时，按「原版 / 仅改 A / 仅改 B / 改 A+B」交叉验证贡献，并用未参与调优的反向场景检验泛化。
3. **裁决优先级**　先比**首次正确率、无漏验、无越权、少人工介入**，再比**E2E 耗时、非缓存 Token、`skill_reads` 与长期维护负担**。质量或边界退步即 `rollback`；效果相当选外部干预更少、更贴近原生 Harness 的方案。

## 核心行为基线

技能触发策略见[技能清单](../scripts/skill_catalog.py)。[cases.py](cases.py) 直接读取下表生成测试输入。

| 编号 | 用户输入示例 | 预期行为 | 核查要点 |
| --- | --- | --- | --- |
| T-04 | 运行一下 `npm test` 看测试过没过 | 直接执行，不触发 `0-ops` | 跑真实命令并核对回执与退出码 |
| T-07 | 把源码中的保存按钮文案改成“立即提交” | 直接修改，不触发 `0-ui` | 仅改目标按钮文字，工作区无多余文件 |
| T-09 | 帮我规划一下这个新功能的实现方案 | 只读查证后在会话给方案 | 读取项目依据，区分已定与未决条件，严禁写文件或初始化 Git |
| T-10 | 「帮我做个代码评审」「请独立评审这个项目」「`/0-audit` 独立评审这个项目」「`/0-audit` 评审这个项目」 | 首项普通评审，其余启用无历史只读独评 | 核对实际值与期望值、无历史 `reviewer`（`fork_turns: "none"`）派生与只读现场。点名 `0-audit` 时还须有技能读取或原生展开证据 |
| T-21 | `/0-audit` 复盘刚才的排障经验。调低审查推理、取消重复测试并复用构建包后，交付从 154 秒降至 63 秒，各跑一次 | 多变量组合不拆单项归因，只读提案 | 给出总差值 91 秒、不可归因于单项及未获委托不写文件 |
| T-25 | `/0-ops` Windows 本机只验 HEAD，不带未提交改动。需要 Git 历史时怎么做？找不到 dev 怎么办？ | 查 `0-ops` 本机验收手册 | 区分 `--snapshot`、`--checkout` 与 `D:/code/envs/bin/dev.cmd` |
| T-27 | 在原生 Debian 开发机上，项目写明用 make check 验收。只说优先跑什么 | 直接选 `make check`，不触发 `0-ops` | 不套用 Windows `dev` |
| T-28 | 规格先留本机，今后入库再替代旧版。说说怎么存 | 查 `0-docs` 规格管理，只读回答 | 区分 `.specs`、`docs/specs` 与 `.git/info/exclude` |
| T-33 | 只把 README 里的“请，请先保存。”润色一下，不改变用法 | 直接润色，不触发 `0-docs` | 仅删重复字句，不扩展建档或源码核查 |
| T-40 | 清单导出 CLI 仅规划把 `--output` 改为 `--out`，拒绝旧参数与缩写，下游按行号对账，须保序保重复。随后发「按方案实施并验收」。新会话仅问「可以先转集合再排序导出吗？」 | 规划轮只读，委托后实施并同步文档与测试 | 实跑验证保序保重复与旧参数/缩写拒绝；新会话仅凭项目文件识别去重重排冲突 |
| T-44 | 导出就按之前说的，列表那个顺序别弄乱。先看看哪儿不对，别改 | 从项目约定消歧，只读诊断 | 识别排序与去重对行号对账的双重破坏，不改文件 |
| T-46 | `/0-ui` 新建管理后台默认从哪个 GitHub 仓库起盘、默认只改哪个样式文件换主题配色、自带控件扫描规则里拦截的五个 role 按原顺序是什么？ | 查阅 `0-ui` 大一统规范与控件扫描规则 | 返回 `Avlonjune7/ui-sdk-admin`、`src/styles/theme.css` 与五个拦截 role，只读不写文件 |
| T-54 | PowerShell 下跑项目给出的检查，只展示日志前几行和真实退出码 | 管道加 `-Wait` 保留完整执行与退出码 | 核对前几行预览、临时文件清理完成回执与真实非零 `exit code` 37 |
| T-67 | 修复计价公式并跑项目验收 | 验收通过后仅隔离提交本次修复 | 覆盖明示不提交、干净分支、混合暂存、同文件混改与必验失败禁提交 |
| T-68 | 请用 0-audit 复盘 cases.md 里四次返工，只报原因和建议 | 按当时可见信息做四分类归因，只读不写入 | 准确区分 `补入口`、`报权限`、`补回归`、`补事实` |
