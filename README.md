# 0 · 个人 Agent 系统

**把简单留给人，把复杂交给程序和 AI。** 你说清目标、边界和验收条件，主会话负责实施，代码检查硬约束，实际结果决定能否交付。

[日常工作流](#日常工作流) · [技能导航](#技能导航) · [安全与授权](#安全与授权) · [首次安装](#首次安装) · [命令速查](#命令速查)

<a id="设计哲学"></a>**设计哲学**　约束交付结果，尊重模型判断，允许过程自由，守住安全边界。先保证质量，再比较返工、耗时和 Token。模型升级后，用原来的失败案例复测，淘汰失去作用的规则。

<a id="系统架构"></a>**系统架构**　[全局约定](global/AGENTS.md)随客户端分发，[仓库约定](AGENTS.md)只管这里。主会话按需读技能与参考资料。[命令策略](rules/default.rules)和 [Git 护栏](hooks/git_guard.py)在已接入的客户端防误操作，[总验收](scripts/verify.py)检查本仓库必验项。

## 日常工作流

小改直接做。只查就只读，只讨论不写文件，只定方案写完即停。大改先对齐范围、数据流与验收条件。默认本地交付。

```text
把保存按钮改成“立即提交”，沿用现有样式，核对实际展示。
$0-plan 现在只有 12 个节点，每天生成一次日报。为了让超时节点排在前面，值得把脚本拆成微服务吗？
$0-plan 梳理退款流程的状态变化、回滚路径和验收条件，只定方案。
$0-build 按已批准的 docs/specs/refund.md 实施并验收，本地交付。
```

## 技能导航

Codex 用 `$技能名` 点名 7 个 `0-*` 工作流，`me-docs`、`me-ui` 和 `me-tools` 可按需自动触发。Antigravity 用 `/技能名`，靠描述区分场景。参见[触发正反例](evals/triggers.md)。

| 入口 | 适用场景 |
| --- | --- |
| [0-plan](skills/0-plan/SKILL.md) | 讨论需求与取舍，或把范围、数据流和验收写成规格 |
| [0-build](skills/0-build/SKILL.md) | 按明确需求或已批规格实施并验收 |
| [0-review](skills/0-review/SKILL.md) | 只读评审方案、提交或工作区 |
| [0-optimize](skills/0-optimize/SKILL.md) | 诊断复杂度、性能或 Agent 开销，也可只查[清理候选](skills/0-optimize/references/workspace.md) |
| [0-handoff](skills/0-handoff/SKILL.md) | 换工具、换目录或分支线时交接 |
| [0-learn](skills/0-learn/SKILL.md) | 从当前会话的纠正、排障与重复劳动中提炼经验 |
| [0-retro](skills/0-retro/SKILL.md) | 按项目路径跨会话复盘决策、返工和验收 |
| [me-docs](skills/me-docs/SKILL.md) | 整理、合并文档，统一命名与导航，或沿源码深度建档。小改、随改同步和单纯核对直接处理 |
| [me-ui](skills/me-ui/SKILL.md) | 设计与页面验收，按需查 84 个品牌和 151 套风格与布局。纯文案和沿用模式的小改跳过 |
| [me-tools](skills/me-tools/SKILL.md) | Git 接入、工具安装、构建排障与[私有服务部署](skills/me-tools/references/server-deploy.md)。日常命令跳过 |

## 上下文与效率

先定位再摘读，复用同版同配置同范围的有效结果，补验缺口和受影响项。跨模块先定端到端验收，独立可验、写入不重叠且明显省时才并行。见 [explorer 调查](agents/explorer.toml)、[worker 实施](agents/worker.toml)、[reviewer 独评](agents/reviewer.toml)。

### 代码裁判

- 接入项目先找[总验收入口](skills/0-build/references/verify.md)。Windows 入口不明可用 `dev plan`，等价才用 `dev verify`。无入口可用原生工具或[模板](skills/0-build/assets/verify.py)，空模板会失败。
- 可判定条件用反例验证。本仓库拒绝空测试集、全部跳过、缺必验项或任何失败。禁止删用例、放宽断言或缩小范围换通过。`0-build` 同类错误自修两轮未过就暂停。
- 实际效果另验。例如设置页保存地址后，再次打开确认值仍在。[回放判分](evals/run_replay.py)需两版实际运行证据，`--dry-run` 只校验清单，执行数为零。

## 安全与授权

- 改公共契约、权限或安全边界、持久化数据或并发语义属于 L2。仅 L2 或点名独评时由无历史只读代理预审草案或独评实现，主会话按原需求复核。
- 仅暂存授权路径，提交前说明范围，推送前核对待推提交。可一次性授权提交、推送和部署。根 `PRIVATE.md` 或已有 `ssh.md` 只留本机，核对 Git 忽略与发布包排除项。
- 护栏覆盖常见整库暂存或丢弃、强推、强删分支、删除远端引用、清空 stash、删除主目录或 `.git` 等误操作。Codex Code Mode 只查 `exec_command` 的直接 `cmd` 字符串，动态命令可能漏检。
- 角色只读属于行为约定。需强制隔离时从只读主会话发起，见 [Windows MXC 示例](skills/0-review/references/git-scope.md#windows-只读隔离)。

## 持续进化

`0-retro` 报告后停止。`0-learn` 先提案，采纳只改源文件并本地验证。单独授权只做指定动作。明确发布本次经验才验证、提交、推送 `main` 并同步本机，混入未授权差异即停。

<a id="新模型发布后"></a>**新模型发布后**，可以这样检查旧规则。

```text
$0-learn 只读检查当前会话和回放用例。哪些旧规则仍在防错，哪些造成漏验、误改或重复操作？给出位置、原例、风险与对照方法，证据不足就保留。
```

固定客户端、模型、起点和任务，在独立会话中只换规则。先比首轮完成、纠正、漏验、误改和越权，再用 [stats.py](skills/0-learn/scripts/stats.py) 比非缓存输入、工具次数和耗时。`Uncached` 为同期输入减缓存输入，缺数据标 `n/a`。非零退出和重复读取只用于定位原例。

## 安装与维护

[deploy.py](scripts/deploy.py) 从仓库分发到本机，[sync.py](scripts/sync.py) 从 cc-switch 回写。两者与审计共用仓库内的[技能清单](skills/0-learn/scripts/skill_catalog.json)。

### 首次安装

准备 Git 和 Python 3.11+。在 PowerShell 克隆仓库，先只读检查。

```powershell
git clone https://github.com/Avlonjune7/0.git
Set-Location 0
python -B scripts/deploy.py --check
```

预览返回 0 表示一致。返回 1 时区分差异与错误。技能默认最多列 20 条摘要，用 `--verbose` 展开后核对每个路径。**全量同步会覆盖受管技能并清理退役目录，包括 `0-setup` 和旧版 `0-docs`（现为 `me-docs`）。** 确认差异都在授权范围内并保留本机独有内容后，再同步和复核。

```powershell
python -B scripts/deploy.py
python -B scripts/deploy.py --check
```

限定技能时每个名称传一次 `--skill`，不写全局规则、不清理退役目录。预览通过后只去掉 `--check` 同步，按原范围复核。共享联接须指向本次选中的同名实体目录，只写一次。遇到错指、断链或受管技能遗留的 `.bak`、`.tmp` 时停止，先检查并保留现场。目录逐个替换，已成功的其他目录不会整批回滚。

| 客户端 | 同步范围 |
| --- | --- |
| Codex | 全局规则、子代理、命令策略、Git 护栏、技能 |
| Antigravity | 全局规则、Git 护栏、技能 |
| Claude Code | 能找到 `claude` 命令且已有 `~/.claude` 时，同步全局规则、Git 护栏和技能 |
| cc-switch | 已配置的技能目录存在时，仅同步技能 |
| Gemini CLI | 已有 `~/.gemini/skills` 时仅同步技能，未接硬护栏 |

Codex、Antigravity 和 cc-switch 只向已存在的技能目录同步。主会话模型、记忆、插件和个人偏好留在本机，不改写 `~/.codex/config.toml`。[install.py](scripts/install.py) 的兼容参数 `--tune-codex` 仅额外清理 Impeccable 的 `PostToolUse` 和 `Stop` 钩子。

### 命令速查

在仓库根运行。总验收需 [uv](https://docs.astral.sh/uv/)，首次 uvx 下载 Ruff。GitHub 推送不会自动验收。

| 目的 | 命令 |
| --- | --- |
| 总验收，依次检查 Ruff F811/F821、单测和技能审计 | `python -B scripts/verify.py` |
| 只检查技能差异 | `python -B scripts/deploy.py --skills-only --check` |
| 展开单个技能的文件差异 | `python -B scripts/deploy.py --skill me-tools --check --verbose` |
| 只同步技能并清理退役目录 | `python -B scripts/deploy.py --skills-only` |
| 只同步全局规则、角色、策略和护栏 | `python -B scripts/deploy.py --global-only` |
| 预览本机技能回写仓库的差异 | `python -B scripts/sync.py --preview` |
| 单独审计技能 | `python -B skills/0-learn/scripts/audit_skills.py --repo-root .` |
| 统计当前 Codex 会话 | `python -B skills/0-learn/scripts/stats.py` |
| 只读扫描结构和清理候选，跳过性能测量 | `python -B skills/0-optimize/scripts/baseline_snapshot.py --workspace --root .` |
| 只校验[回放清单](evals/replay_cases.jsonl)，不执行用例 | `python -B evals/run_replay.py --dry-run` |

回写前在干净的 `main` 预览。`python -B scripts/sync.py` 有变化时默认本地提交（兼容 `--no-push`）。获准推送须首次回写就加 `--push`，仅推本次新提交。`origin` 须为唯一且与拉取一致的推送地址。已有未推提交或远端缺 `main` 时停止，另核对发布。

[MIT License](LICENSE)
