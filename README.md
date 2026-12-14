# 0 · 个人 Agent 系统

> **Plan**，帮我把事情想对。<br>
> **Build**，帮我把事情做对。<br>
> **Review**，帮我发现遗漏。<br>
> **Learn**，让下一次做得更好。<br>
> **代码裁判**，守住不可妥协的底线。

[设计哲学](#设计哲学) · [系统架构](#系统架构) · [日常工作流](#日常工作流) · [新模型发布后](#新模型发布后) · [技能导航](#技能导航) · [上下文与效率](#上下文与效率) · [代码裁判](#代码裁判) · [安全与授权](#安全与授权) · [持续进化](#持续进化) · [安装与维护](#安装与维护) · [命令速查](#命令速查)

## 设计哲学

**约束交付结果，尊重模型判断，允许过程自由，守住安全边界。**

我定目标、划边界、保留最终决策权。模型自主选择做法，代码检查硬约束。

- **相信模型的能力。** 说清目标、边界和验收标准，给模型留下自主判断与创造的空间。
- **软约定交给提示词，硬约束交给代码。** 偏好和取舍用文字说清楚，能稳定判定的要求由程序检查。
- **低常驻、高信噪比、渐进式披露。** 只有每次都需要的约定才放进全局规则。具体做法留在技能里，用到再读。
- **按需执行。** 简单任务直接完成，复杂任务留足推理、调查和独立验证的空间。
- **以实际结果为准。** 模型的自信不能替代证据，测试通过也不能替代真实场景验收。
- **优先做减法。** 每条规则都要说得清它还在防什么错。模型升级后，用原来的失败案例复测，淘汰失去价值的约束。
- **追求效率与 Token 的甜点位。** 先保证交付质量、守住安全边界，再把返工、耗时和 Token 一起算进完成任务的总成本。

**我希望模型越强，这套系统就可以越简单。**

## 系统架构

**你定目标和边界，模型选择做法，代码检查硬约束，实际结果决定能否交付。**

| 谁负责 | 解决什么问题 |
| --- | --- |
| 你与项目约定 | 确定目标、范围、验收条件和授权。[全局约定](global/AGENTS.md) 同步到客户端的 `AGENTS.md` 或 `CLAUDE.md`，[仓库约定](AGENTS.md) 只管本仓库。 |
| 主会话与[技能](#技能导航) | 模型根据任务选择做法。8 个工作流按需点名，2 个通用技能可自动触发。细节用到再读。 |
| [代码裁判](#代码裁判) | 执行前，[命令策略](rules/default.rules)和 [Git 护栏](hooks/git_guard.py)在已接入的客户端拦截高风险操作。交付前，本仓库的[总验收](scripts/verify.py)检查必验项是否实际通过。 |
| 实测与[独立评审](#安全与授权) | 主会话按原需求核对用户能看到的结果。涉及 L2 风险或你点名独评时，再由[只读评审代理](agents/reviewer.toml)独立检查，主会话复核。 |
| [复盘](#持续进化) | 从漏项、误改和重复劳动中找原因。优先修正已有规则，能稳定自动判断的要求交给代码。 |

例如，给已有后台加一个连接设置页。你要求能保存地址，模型就沿用现有组件，不顺带加版本展示或配置导入导出。自动测试检查地址校验和保存逻辑，浏览器里再实际保存、重新打开，确认地址仍在、弹窗文字清晰可读。

## 日常工作流

日常直接说要做什么、哪些地方不能动、怎样算做好。明确的小改由主会话直接完成，复杂任务先对齐范围和验收条件。需要固定流程时再点名技能。默认本地交付。

```mermaid
flowchart TD
    Task{"本次要交付什么？"}
    Task -->|只查| Read["只读核对，报告依据和缺口"]
    Task -->|只聊需求| Discuss["讨论目标与取舍，不写文件"]
    Task -->|只定方案| Plan["交付方案即停"]
    Task -->|实施| Scope{"改动范围"}
    Scope -->|低风险小改| Small["直接定位和修改"]
    Scope -->|已对齐需求或已批规格| Build["按约定实施"]
    Scope -->|需求未明或大改缺规格| Align["对齐范围、数据流和验收"]
    Align --> Build
    Small --> Verify["验证效果和项目必验项"]
    Build --> Verify
    Verify -->|失败| Fix["修复并复测"]
    Fix -->|仍有缺口| Stop["说明原因，不报完成"]
    Fix -->|通过| Review{"L2 或点名独评？"}
    Verify -->|通过| Review
    Review -->|是| Check["独立评审，主会话复核"]
    Review -->|否| Done["本地交付"]
    Check -->|复核通过| Done
    Done -.->|按需| Learn["交接或复盘"]
```

**常用说法**（以 Codex 为例）

```text
把保存按钮改成“立即提交”，沿用现有样式，核对实际展示。
只查订单模块 README 与实现的差异，先别改。
$0-plan 现在只有 12 个节点，每天生成一次日报。为了让超时节点排在前面，值得把脚本拆成微服务吗？
$0-plan 梳理退款流程的状态变化、回滚路径和验收条件，只定方案。
$0-build 按已批准的 docs/specs/refund.md 实施并验收，本地交付。
```

## 新模型发布后

先切到新模型，照常做一两个熟悉的任务。想检查旧规则是否还管用时，在本仓库的会话里复制下面这段。遇到返工或漏项，可以在末尾附上原例。

```text
请读取并执行 0-learn，只读检查这套工作流。换用新模型后，哪些规则仍在防错，哪些反而会让你漏报问题、多做功能或重复操作？
结合本次会话和仓库已有的回放用例，优先找可以删除、合并或缩小适用范围的规则。保留业务约束、个人偏好、授权边界、代码裁判和独立验证。
每项建议给出规则位置、具体例子、改动风险和前后对照方法。区分实测与推测，证据不足就保留原状。只给建议，不修改文件。
```

**怎么判断值不值得改？** 用同一个新模型，开两个独立会话，从相同的项目状态出发，只换规则，做同一个任务。先看有没有漏做、多做、越权或漏验，再比较返工、耗时和 Token。没有可靠收益就维持现状。

## 技能导航

Codex 用 `$技能名`，Antigravity 用 `/技能名`。Codex 对 `0-*` 关闭自动选择，Antigravity 依靠技能描述区分场景。[触发清单](evals/triggers.md)收录了正反例。

| 按需点名 | 什么时候用 | 什么时候可以跳过 |
| --- | --- | --- |
| [0-plan](skills/0-plan/SKILL.md) | 只聊需求时，讨论目标、场景和取舍，不改文件。确定要写方案时，再把范围、数据流和验收条件写成 Markdown 规格 | 需求明确的小改，或已有可执行的已批规格 |
| [0-build](skills/0-build/SKILL.md) | 按规格或明确需求实施、验证和交付 | 只查原因、只定方案，或直接能完成的小改 |
| [0-review](skills/0-review/SKILL.md) | 对照需求只读评审方案、提交或工作区 | 普通自查由主会话完成 |
| [0-docs](skills/0-docs/SKILL.md) | 从源码为全库、复杂模块或完整业务流程深度建档 | 项目接入、日常文档核对和随改动更新 |
| [0-optimize](skills/0-optimize/SKILL.md) | 诊断性能、复杂度或 Agent 开销，也可只查[清理候选](skills/0-optimize/references/workspace.md) | 单点修复 |
| [0-handoff](skills/0-handoff/SKILL.md) | 换工具、换目录或拆分任务时交接进度 | 当前会话能继续或只需压缩上下文 |
| [0-learn](skills/0-learn/SKILL.md) | 从本次纠正、排障或重复劳动中提炼可复用经验 | 偶发且无法复用，或只想听原因 |
| [0-retro](skills/0-retro/SKILL.md) | 按项目路径跨会话复盘决策、返工和验收 | 只复盘当前会话 |

| 可自动触发 | 适用场景 | 通常跳过 |
| --- | --- | --- |
| [me-ui](skills/me-ui/SKILL.md) | 视觉定调、组件选择、页面验收与前端排障。按需检索 84 个品牌蓝本和 151 套风格与布局 | 纯文案或沿用现成模式的小改 |
| [me-tools](skills/me-tools/SKILL.md) | Git 接入、CLI 安装、构建排障、打包、部署与发布 | 日常项目命令，如运行已有测试 |

## 上下文与效率

- **按需读。** 先看路径、关键片段和失败摘要，证据足够就停，依赖或语义不清再展开。
- **按需验。** 复用同版本、同配置、同范围的结果，补验受影响部分和缺口，保留运行态等独立验证。`0-build` 同类报错自修两轮仍失败时暂停并报告。
- **按需分工。** 跨模块先定端到端验收条件。能独立验收、写入不重叠且明显省时才并行。角色配置见 [explorer 调查](agents/explorer.toml)、[worker 实施](agents/worker.toml)、[reviewer 独评](agents/reviewer.toml)。

接入其他项目时，先找已有[总验收入口](skills/0-build/references/verify.md)。缺失时用原生工具串联有效检查，或配置 [Python 模板](skills/0-build/assets/verify.py)。空模板会报错。

Windows 本机已知验收命令就直接跑。装有 `dev` 且入口不明时，`dev plan` 可只读查看映射，覆盖范围一致再用 `dev verify`。环境自检和专项检查各自只证明检查过的内容。

### 代码裁判

把可判定的验收条件写进检查，用能触发失败的反例校验它。修复后复测原场景。总验收失败时保留失败项，禁止删用例、放宽断言或缩小范围换取通过。

- [总验收](scripts/verify.py) 拒绝空测试集、全部跳过、必验项缺失和任一检查失败。必验项包括 Git 护栏正反例、技能审计、同步范围和回放判分。新增必验项在同一处登记。
- [回放判分](evals/run_replay.py) 核对提交、用例清单、观测来源和结果。`--dry-run` 只校验清单，执行数为零，不能同时提交评分参数。真实客户端行为、运行效果和人工判断须另有证据。

## 安全与授权

**独评条件。** 改变公共契约、权限或安全边界、持久化数据或并发语义属于 L2。仅 L2 或用户点名独评时，由无会话历史的只读代理按原需求评审，主会话按原验收条件复核。`0-plan` 在这两种情况下先独立预审草案。

**发布范围。** 只暂存授权路径，提交前说明范围，推送前核对待推提交。提交、推送和部署可一次性授权。

**护栏用于防误操作。** 拦截常见的整库暂存或丢弃、强推、强删分支、删除远端引用、清空 stash、删除主目录或 `.git` 目录（含相对路径）。Codex Code Mode 检查 `exec_command` 中直接写出的 `cmd` 字符串，变量、动态拼接或刻意绕过可能漏检。

<details>
<summary>需要强制只读时，如何隔离 Codex 评审</summary>

[子代理继承主会话的权限和速度档](https://learn.chatgpt.com/docs/agent-configuration/subagents)。调查和评审角色的只读要求属于行为约定。需要文件系统强制只读时，从只读主会话发起评审。

在支持 [MXC](https://learn.chatgpt.com/docs/windows/windows-sandbox) 的 Windows 上，可在项目根目录单独启动以下会话。示例只查暂存区，使用时补充原始需求和验收条件。

```powershell
codex -a never -c windows.sandbox=mxc exec -s read-only --disable apps --disable plugins -c mcp_servers.node_repl.enabled=false "用一名无历史 reviewer 独评 git diff --cached 相对 HEAD 的改动。"
```

开关仅对本次运行生效。MXC 隔离本地命令，其他可写 MCP 服务需单独停用。Git 无法枚举工作区时见[只读评审](skills/0-review/references/git-scope.md)。

</details>

## 持续进化

`0-retro` 从历史会话找返工原因，交付复盘后停止。`0-learn` 先查已有规则为何没生效，优先合并、下沉或淘汰。低频细节放参考资料，高频决策放技能入口，几乎每次都用的偏好才进全局约定。

| 对本系统的经验提案说 | 执行范围 |
| --- | --- |
| “同意采纳” | 修改源文件并本地验证，到此停止 |
| “只同步本机” | 核对并同步授权的本机差异，不提交、不推送 |
| “采纳并发布这次经验” | 验证、提交、推送 `main`、同步本机并复核。混入其他改动或未授权差异时停止 |

评估效率时固定客户端、模型、起点和任务。先核对首轮完成率、用户纠正次数、漏验、误改和越权，再用 [stats.py](skills/0-learn/scripts/stats.py) 对比非缓存输入、工具次数和耗时。Codex 的 `Uncached` 取同一累计记录的输入减缓存输入，缺数据时显示 `n/a`。工具返回字符数只用于定位长输出。

`Cmd/Fail` 中的 `Fail` 统计已记录的非零退出。Codex 诊断将其分为可识别的环境错误、已知状态（如搜索无匹配）和未知。相同目录、命令和退出码的重复非零排除已知状态。重复读还要求有单次读取标记且记录的非空输出一致。计数用于定位原例，不能直接认定浪费。Antigravity 缺少同等信息时显示 `n/a`。

## 安装与维护

- **仓库 → 本机** 用 [deploy.py](scripts/deploy.py) 分发规则与技能。
- **本机 → 仓库** 用 [sync.py](scripts/sync.py) 回写 cc-switch 技能，有变化时默认创建本地提交。
- 审计、分发和回写共用[技能清单](skills/0-learn/scripts/skill_catalog.json)。清单及其校验脚本仅在仓库维护。

### 首次安装

准备 Git 和 Python 3.11+。在 PowerShell 克隆仓库，先只读检查。

```powershell
git clone https://github.com/Avlonjune7/0.git
Set-Location 0
python -B scripts/deploy.py --check
```

预览返回 0 表示一致。返回 1 时区分差异与错误。技能默认最多列 20 条摘要，用 `--verbose` 展开后核对每个路径。**全量同步会覆盖受管技能并清理退役目录，包括旧版 `0-setup`。** 确认差异都在授权范围内并保留本机独有内容后，再同步和复核。

```powershell
python -B scripts/deploy.py
python -B scripts/deploy.py --check
```

只授权部分技能时，每个名称用一次 `--skill`，不写全局规则、不清理退役目录。下例只预览 `me-tools`，获准后去掉 `--check` 执行，再按原范围预览复核。

```powershell
python -B scripts/deploy.py --skill me-tools --check --verbose
```

共享联接须指向本次选中的同名实体目录，只写一次。遇到错指、断链或受管技能遗留的 `.bak`、`.tmp` 时停止，先检查并保留现场。目录逐个替换，已成功的其他目录不会整批回滚。

<details>
<summary>各客户端同步范围与本机偏好</summary>

| 客户端 | 同步范围 |
| --- | --- |
| Codex | 全局规则、子代理、命令策略、Git 护栏、技能 |
| Antigravity | 全局规则、Git 护栏、技能 |
| Claude Code | 能找到 `claude` 命令且已有 `~/.claude` 时，同步全局规则、Git 护栏和技能 |
| cc-switch | 已配置的技能目录存在时，仅同步技能 |
| Gemini CLI | 已有 `~/.gemini/skills` 时仅同步技能，未接硬护栏 |

Codex、Antigravity 和 cc-switch 只向已存在的技能目录同步。主会话模型、记忆、插件和个人偏好留在本机，不改写 `~/.codex/config.toml`。[install.py](scripts/install.py) 的兼容参数 `--tune-codex` 仅额外清理 Impeccable 的 `PostToolUse` 和 `Stop` 钩子。

</details>

### 命令速查

以下命令在仓库根目录运行。总验收需要 [uv](https://docs.astral.sh/uv/)，首次运行时 uvx 会下载 Ruff。

| 目的 | 命令 |
| --- | --- |
| 总验收，依次检查 Ruff F811/F821、单测和技能审计 | `python -B scripts/verify.py` |
| 只检查本机差异 | `python -B scripts/deploy.py --check` |
| 只检查技能差异 | `python -B scripts/deploy.py --skills-only --check` |
| 展开单个技能的文件差异 | `python -B scripts/deploy.py --skill me-tools --check --verbose` |
| 只同步技能并清理退役目录 | `python -B scripts/deploy.py --skills-only` |
| 只同步全局规则、角色、策略和护栏 | `python -B scripts/deploy.py --global-only` |
| 预览本机技能回写仓库的差异 | `python -B scripts/sync.py --preview` |
| 单独审计技能 | `python -B skills/0-learn/scripts/audit_skills.py --repo-root .` |
| 统计当前 Codex 会话 | `python -B skills/0-learn/scripts/stats.py` |
| 只读扫描结构和清理候选，跳过性能测量 | `python -B skills/0-optimize/scripts/baseline_snapshot.py --workspace --root .` |
| 只校验[回放清单](evals/replay_cases.jsonl)，不执行用例 | `python -B evals/run_replay.py --dry-run` |

总验收任一步失败即返回非零退出码。推送到 GitHub 不会自动运行验收。用[行为回放脚本](evals/run_replay.py)比较版本时，需提供两版各自的实际运行证据。

<details>
<summary>从 cc-switch 回写仓库并按需推送</summary>

在干净的 `main` 工作树中先运行预览。确认后运行以下命令，有变化时只创建本地提交，不访问远端，兼容 `--no-push`。

```powershell
python -B scripts/sync.py
```

若已授权同步并推送，在首次回写时直接选择以下命令。它只推送本次新建的提交。

```powershell
python -B scripts/sync.py --push
```

`origin` 必须只有一个推送地址且与拉取地址一致。已有未推提交或远端尚无 `main` 时，发布模式会列出待推范围并停止，需另行核对和发布。

</details>

[MIT License](LICENSE)
