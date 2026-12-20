# 0 · 个人 SDD Agent 系统

把同一套开发规则和技能同步到本机 AI 客户端，用已批准的规格（Spec）定义预期，用验收条件（AC）核对交付。

[快速安装](#快速安装) · [日常工作流](#日常工作流) · [技能导航](#技能导航) · [代码裁判](#代码裁判) · [安全与授权](#安全与授权) · [持续进化](#持续进化) · [命令速查](#命令速查)

- <a id="设计哲学"></a>**分工哲学**：**把简单留给人，把复杂交给程序和 AI。** 明确的小改直接做；复杂任务由你决定范围和取舍，AI 实施、验证并按授权交付，生产更新由你执行。
- **本机算力**：大批量工作优先交给本机程序，根据实际负载选择[并行、缓存与硬件加速](skills/me-tools/references/windows-and-cli.md#windows-批处理与硬件加速)，以验收结果一致、整体等待缩短且不影响日常操作为目标。
- <a id="系统架构"></a>**架构分层**：[全局规则](global/AGENTS.md)随客户端分发，[仓库约定](AGENTS.md)只管这里；技能按需读取，能自动判定的要求交给脚本和测试。

---

<a id="首次安装"></a>
## 快速安装

准备 Git、Python 3.11+ 和至少一个目标技能目录。首次在 PowerShell 中克隆仓库，先预览本机差异：

```powershell
git clone https://github.com/Avlonjune7/0.git
Set-Location 0
$revision = git rev-parse --verify HEAD
python -B scripts/deploy.py --revision "$revision" --check
```

退出码 `0` 表示一致；返回 `1` 时加 `--verbose` 区分待同步项和错误，遇到错误先解决。

> [!WARNING]
> **技能与全局配置从同一个提交快照分发。** 核对 `$revision` 和目标后，写入时沿用预览的完整提交哈希。省略 `--revision` 时，每次调用各自读取当时的 `HEAD`。出现 `CONFLICT` 时保留冲突项，其他安全项仍可同步，命令返回非零。若 `git_guard.py` 冲突，该客户端的 `hooks.json` 保持原样。

```powershell
python -B scripts/deploy.py --revision "$revision"
```

仅同步技能时，脚本写入后回读一次。技能和全局项一起同步时，先确认技能回读通过再写全局项，全局项回读通过后再检查原客户端的技能，防止漏掉期间的修改。成功后无需另跑命令。遇到冲突、部分失败、外部修改或需要独立复查时，按原提交和范围加 `--check` 复查。

---

## 日常工作流

```mermaid
flowchart LR
    A["讨论想法 / 写 Spec · 0-plan"] --> B{"人工批准"}
    B --> C["实施与验收 · 0-build"]
    C --> D["默认本地交付"]
    C -->|"按一次授权"| E["推送 GitHub / 发布正式版"]
    E --> F["生产更新由你执行"]
    C -.->|"按需手动"| G["只读评审 · 0-review"]
    C -.->|"按需复盘"| H["沉淀规则 · 0-learn"]
```

| 任务 | 操作 | 停止位置 |
| --- | --- | --- |
| 讨论想法 | `$0-plan 只聊退款流程的取舍` | 不写文件 |
| 制定方案 | `$0-plan 为退款功能写规格和验收条件` | 草案等你批准，批准后仍不改业务代码 |
| 实施与验证 | `$0-build 按已批准的退款规格实施并验收` | 默认本地交付 |
| 仅推送 | 在开工指令后加「通过后推送 GitHub」 | 核对远端提交，不发版 |
| 交付正式版 | 改为「通过后推送 GitHub 并发布正式版」 | 验证发行包，给出 Release 链接和适用的更新命令 |

> [!IMPORTANT]
> 私有服务按[部署规范](skills/me-tools/references/server-deploy.md)在隔离环境验证。生产安装、迁移、更新和回滚由你操作。若推送或发版会自动改动生产，操作前停止。**版本已发布不代表生产已更新。**

---

## 技能导航

> [!NOTE]
> Codex 用 `$技能名`，Antigravity 用 `/技能名`。六个 `0-*` 工作流按需点名，三个 `me-*` 技能可自动触发。

| 入口 | 触发方式 | 适用场景 |
| --- | --- | --- |
| [0-plan](skills/0-plan/SKILL.md) | 手动点名 | 讨论目标，确定规格、边界和验收条件 |
| [0-build](skills/0-build/SKILL.md) | 手动点名 | 实施、验收，按授权推送和发版 |
| [0-review](skills/0-review/SKILL.md) | 手动点名 | 默认只读，未指定对象时做[全项目收尾评审](skills/0-review/references/project.md)，指定对象时只审对应范围。按 [P0–P2 分级](skills/0-review/SKILL.md#分级与汇报)，「只看 P0」仅筛选报告，不缩小评审范围 |
| [0-optimize](skills/0-optimize/SKILL.md) | 手动点名 | 排查开销、简化架构或[只读扫描工作区](skills/0-optimize/references/workspace.md) |
| [0-handoff](skills/0-handoff/SKILL.md) | 手动点名 | 换工具、工作目录或任务分支时交接 |
| [0-learn](skills/0-learn/SKILL.md) | 手动点名 | 复盘当前会话或按[项目](skills/0-learn/references/project.md)跨会话复盘，提炼可复用经验 |
| [me-docs](skills/me-docs/SKILL.md) | 自动触发 | 文档建设（轻量接入、深度建档、[根 README](skills/me-docs/assets/root-readme.md)）与文档维护（[源码同步验收](skills/me-docs/references/sync.md)、漂移核对、整理）。完整接入项目时自动联动 [Git 接入](skills/me-tools/references/git-setup.md) |
| [me-ui](skills/me-ui/SKILL.md) | 自动触发 | 视觉选型、组件与页面验收，按需查品牌和风格参考 |
| [me-tools](skills/me-tools/SKILL.md) | 自动触发 | Git 接入、工具排障、构建打包与私有服务发版 |

---

## 代码裁判

按[全局 SDD 约定](global/AGENTS.md#执行)，改源码必用 `me-docs` 同步所有受影响文档，纯重构也要更新验收记录。提交或交付前逐项核对已批 Spec（无 Spec 时用明确需求）、实现、测试与文档。未实现、未验证、未发布分别标明。README 只介绍对应版本可用的功能，证据留在原记录。

- **项目验收与排障**：按影响选择[验证范围](skills/0-build/references/verify.md)，复用有效结果。同类错误两轮未解时重新核实原因，换可行路径继续。发版遇到临时故障先核对远端，只重试可安全恢复的步骤。
- **本仓库总验收**：[总验收](scripts/verify.py)先检查工作区和暂存区的源码、契约与配置变更是否带文档，再运行 Ruff，用独立进程并行分桶执行部署与技能审计、文档同步、限定范围分发、安装、会话复盘和其余单测。空测试集、全跳过、缺必验项或任何失败均无法通过，推送不会代跑验收。
- **文档验收**。总入口的差异检查只守住最低要求。按[同步验收](skills/me-docs/references/sync.md)优先复用已批规格预设的文档断言（无预设时按 AC 反查），用 `--expect` 和 `--forbid` 检查新旧事实，再核对语义与引用。其他项目按技能指引调用。检查失败不得交付，脚本不安装 Git 钩子。
- **运行态核实**：运行效果单独核实（例如保存设置后重新进入页面，确认值仍在）。禁止通过删用例、放宽断言或缩小范围换取通过。

## 安全与授权

- **私有资料边界**：只暂存授权路径。根 `PRIVATE.md` 或已有 `ssh.md` 留在本机，默认不读、不提交、不打包、不发布。
- **双层命令护栏**：[命令策略](rules/default.rules)和 [Git 护栏](hooks/git_guard.py)限制常见高风险操作。Codex Code Mode 仅检查 `exec_command` 的直接 `cmd` 字符串，动态命令可能漏检。
- **只读隔离**：角色只读属于行为约定；需要文件系统级强制隔离时，见 [Windows MXC 示例](skills/0-review/references/git-scope.md#windows-只读隔离)。

## 上下文与效率

- **分工与并行**：简单任务直接处理。优先启动耗时且影响交付的工作，独立任务并行，遇到阻塞继续推进不受影响的部分。
- **角色协作**：按实际收益决定是否委派给 [Explorer](agents/explorer.toml) 和 [Worker](agents/worker.toml)，需要长期独立上下文时使用关联目标项目目录的独立会话。主会话按依赖和资源占用调整并发，负责公共契约、集成和最终验收。
- **手动独评边界**：调查只读，委派不扩大授权。仅在用户主动调用 `0-review` 或明确要求独立评审时，才由无历史只读 [Reviewer](agents/reviewer.toml) 执行，其他工作流不自动触发。

## 持续进化

- **复盘与一次授权闭环**：`$0-learn` 默认复盘当前会话全程及可归属的子代理；`$0-learn 复盘整个项目` 或 `$0-learn 复盘最近一周` 按项目跨会话查证。先给报告，值得沉淀时再列提案和交付范围。确认提案后，验收通过即提交、推送 `Avlonjune7/0` 的 `main` 并同步本机受影响范围（冲突项保留并报告），不再二次询问。业务仓库默认仅本地修改和验证，推送和发版另需明确授权。
- <a id="新模型发布后"></a>**新模型对照评估**：新模型发布后，固定客户端、模型、起点和任务，只替换待测规则。先比首轮完成、返工和越权，再用[统计脚本](skills/0-learn/scripts/stats.py)比较耗时、非缓存输入和工具次数。
- **回放与触发校验**：[场景回放](evals/run_replay.py)按实际观察证据判分，支持按范围或用例筛选；[触发评估](evals/triggers.md)只测描述分类，客户端是否加载需另验；`--dry-run` 仅检查清单。

---

## 安装与维护

[分发脚本](scripts/deploy.py)从仓库同步到本机，[安装脚本](scripts/install.py)保留个人 `config.toml` 和无关钩子。支持范围如下：

| 客户端 | 同步内容 |
| --- | --- |
| Codex | 全局规则、子代理、命令策略、Git 护栏和技能 |
| Antigravity | 全局规则、Git 护栏和技能 |
| cc-switch | 仅同步已有技能目录 |

- **限定范围同步**：Codex 和 Antigravity 也只向已有技能目录分发。仅传 `--skill` 时每个技能名传一次，不改全局配置、不清理退役技能；限定全局项时可传 `--global-item`（类别如 `agents-md`、`roles`、`git-guard`、`rules`，或相对路径如 `agents/worker.toml`）。两者可组合，如 `--skill me-tools --global-item agents-md`。预览通过后只去掉 `--check`，保持提交和范围不变。
- **跨技能验收**。单个 `--skill` 只检查该技能。跨技能引用变更时，对引用方和直接依赖分别传 `--skill`，用同一提交联合预览。全部在授权范围内时按原范围同步并回读。若依赖仅获准检查，先确认它与该提交一致，只对授权项单独预览和写入，再按联合范围加 `--check` 复核。缺失或不一致的只读依赖保留现场，报告缺口。
- **本机修改保护**。成功同步后，脚本在每个实体技能目录旁记录 `.<技能名>.sync.sha256`，在每个受管全局文件旁记录 `.<文件名>.sync.sha256`。新安装或内容已一致时可自动建立基线，预览不写入。客户端与来源有差异时，只更新仍匹配上次记录的项。本机新增、修改或删除文件时保留现场，先核实并合并差异。
- **旧客户端首次迁移**。若缺少基线且本机内容不同，先核实上次安装的提交。预览和同步（含 `--global-only` / `--global-item`）都可附加 `--base <上次安装的完整提交哈希>`，仅在本机内容与该提交一致时采用，不能覆盖已有基线。无法确认时保留现场。
- **联接与现场保护**：共享联接只能指向本次选中的同名实体目录。遇到错指、断链或受管技能遗留的 `.bak`、`.tmp` 时先保留现场。同步逐目录替换，已成功的目录不会整批回滚。
- **退役目录审计**：技能审计允许退役目录仅残留 Python 字节码缓存，发现源码、未知文件或联接仍会报错。审计不会删文件。全量技能同步仅移除空的退役目录及空的退役备份、暂存目录，有内容或为联接时保留并报告。

### 命令速查

在仓库根目录执行。总验收需要 [uv](https://docs.astral.sh/uv/)，首次运行会下载 Ruff。

| 目的 | 命令 |
| --- | --- |
| 总验收 | `python -B scripts/verify.py` |
| 只读巡检（状态与同步预览） | `python -B scripts/maintain.py`（可加 `--verify`、`--remote`、`--verbose`） |
| 联合预览文档技能与 Git 接入指引 | `python -B scripts/deploy.py --revision "$revision" --skill me-docs --skill me-tools --check --verbose` |
| 只预览技能差异和退役目录 | `python -B scripts/deploy.py --skills-only --check` |
| 只预览全局规则、角色与护栏 | `python -B scripts/deploy.py --global-only --check`（可用 `--global-item` 限定单类或单文件） |
| 审计技能与字符统计 | `python -B skills/0-learn/scripts/audit_skills.py --repo-root . --stats` |
| 校验回放清单 | `python -B evals/run_replay.py --dry-run`（可加 `--scope` / `--case`） |

---

[MIT License](LICENSE)
