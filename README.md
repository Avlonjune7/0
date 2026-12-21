# 0 · 个人 SDD Agent 系统

把同一套开发规则和技能同步到本机 AI 客户端，用已批准的规格（Spec）定义预期，用验收条件（AC）核对交付。

[快速安装](#快速安装) · [日常工作流](#日常工作流) · [技能导航](#技能导航) · [代码裁判](#代码裁判) · [安全与授权](#安全与授权) · [持续进化](#持续进化) · [命令速查](#命令速查)

<a id="设计哲学"></a><a id="系统架构"></a>
[全局规则](global/AGENTS.md)管跨项目决策，[仓库约定](AGENTS.md)管 0 的维护，操作细节按需读[对应技能](#技能导航)。[技能清单](skills/0-learn/scripts/skill_catalog.json)统一决定审计和分发范围。

---

<a id="首次安装"></a>
## 快速安装

使用本机 Windows、PowerShell 7、Git 和 Python 3.15。首次克隆仓库后，先预览已有客户端技能目录的差异。

```powershell
git clone https://github.com/Avlonjune7/0.git
Set-Location 0
$revision = git rev-parse --verify HEAD
python -B scripts/deploy.py --revision "$revision" --check --verbose
```

退出码 `0` 表示一致，`1` 可能是待同步、冲突或错误。先查明细，遇到 `CONFLICT` 或错误先处理。确认目标后，沿用预览的完整提交哈希与范围写入。省略 `--revision` 时每次调用会重新解析 `HEAD`。

```powershell
python -B scripts/deploy.py --revision "$revision" --verbose
```

同步自动回读。联合分发先回读技能，再写入并回读全局项，最后复查原客户端技能。发生冲突时保留本机内容，其他安全项可能已写入。异常时按原提交和范围加 `--check` 复核，详见[安装与维护](#安装与维护)。

---

## 日常工作流

以下为业务项目示例。本仓库日常发布按[仓库约定](AGENTS.md)推送 `main` 并同步本机。

| 任务 | 操作 | 停止位置 |
| --- | --- | --- |
| 讨论想法 | `$0-plan 只聊退款流程的取舍` | 不写文件 |
| 制定方案 | `$0-plan 为退款功能写规格和验收条件` | 草案等你批准，批准后仍不改业务代码 |
| 实施与验证 | `$0-build 按已批准的退款规格实施并验收` | 默认本地交付 |
| 仅推送 | 在开工指令后加「通过后推送 GitHub」 | 核对远端提交，不发版 |
| 交付正式版 | 改为「通过后推送 GitHub 并发布正式版」 | 验证发行包与安装入口，给出 Release 链接、首装和更新命令 |

私有服务按[发布与部署规范](skills/me-tools/references/server-deploy.md)交付。**发版和更新生产分开授权、分开验证。**

---

## 技能导航

Codex 用 `$技能名`，Antigravity 用 `/技能名`。手动点名 `0-*`，`me-*` 允许按需加载。Codex 的初始技能列表可能只有名称与路径，重要工作流可直接点名。

| 入口 | 适用场景 |
| --- | --- |
| [0-plan](skills/0-plan/SKILL.md) | 讨论目标，制定规格和验收条件 |
| [0-build](skills/0-build/SKILL.md) | 实施、[多会话并行](skills/0-build/SKILL.md#多会话并行)、验收与交付 |
| [0-review](skills/0-review/SKILL.md) | 只读评审，未指定对象时默认全项目。[汇报等级](skills/0-review/SKILL.md#分级与汇报)只筛选输出 |
| [0-optimize](skills/0-optimize/SKILL.md) | 排查性能、精简结构或[扫描工作区](skills/0-optimize/references/workspace.md) |
| [0-handoff](skills/0-handoff/SKILL.md) | 跨工具、工作目录或分支交接 |
| [0-learn](skills/0-learn/SKILL.md) | 复盘当前会话或[整个项目](skills/0-learn/references/project.md)，提出可复用改进 |
| [me-docs](skills/me-docs/SKILL.md) | 项目接入、建档、整理和[源码同步验收](skills/me-docs/references/sync.md) |
| [me-ui](skills/me-ui/SKILL.md) | 视觉选型、组件与页面验收 |
| [me-tools](skills/me-tools/SKILL.md) | [Git 接入](skills/me-tools/references/git-setup.md)、工具排障、构建、[安装工具](skills/me-tools/references/installer.md)与发版 |

---

## 代码裁判

业务项目按[全局 SDD 规则](global/AGENTS.md#执行)与[项目验收](skills/0-build/references/verify.md)执行。公开行为变化同步受影响说明和示例。内部改动验证行为不变，按项目或用户要求留档。

本仓库用 [verify.py](scripts/verify.py) 运行 Ruff、技能审计与测试。空测试集、全跳过、缺必验项或任何失败均不通过。推送不会代跑验收。

## 安全与授权

- **私有资料边界**：只暂存授权路径。根 `PRIVATE.md` 或已有 `ssh.md` 留在本机，默认不读、不提交、不打包、不发布。
- **原生命令限制**。Codex 使用[前缀规则](rules/default.rules)，Antigravity 桌面端与 CLI 使用各自的本机 Deny 设置。保留常见强推、硬重置、强制清理、整库丢弃和磁盘破坏命令的限制。只暂存授权路径由工作约定控制。原生匹配无法覆盖全部参数组合、动态命令或其他工具。
- **只读隔离**：角色只读属于行为约定；需要文件系统级强制隔离时，见 [Windows MXC 示例](skills/0-review/references/git-scope.md#windows-只读隔离)。

## 上下文与效率

本机用 `dev plan` 探测验收入口，`dev run -- <命令>` 提取诊断。批量工作见[并行与硬件加速](skills/me-tools/references/windows-and-cli.md#windows-批处理与硬件加速)。[Explorer](agents/explorer.toml) 只读调查，[Worker](agents/worker.toml) 实施验证。仅用户调用 `0-review` 或明确要求独立评审时启动无历史的 [Reviewer](agents/reviewer.toml)。

## 持续进化

- [复盘提案与交付](skills/0-learn/SKILL.md#提案与交付)按确认范围执行。0 的推送授权不扩展到业务仓库。

- <a id="新模型发布后"></a>**新模型对照评估**：新模型发布后，固定客户端、模型、权限、项目起点和任务，在隔离副本中只替换待测项。先查产物、返工、漏验、越权和人工介入，再用[统计脚本](skills/0-learn/scripts/stats.py)比较完整耗时、非缓存输入与输出 Token，考虑维护成本。
- **回放与触发校验**：[场景回放](evals/run_replay.py)按外部观察证据判分，`--scope global` 选择跨项目规则，`--scope repo` 选择本仓维护。每项 `values` 中的 `expect` 字段决定通过与否，`observe` 字段仅进诊断，缺失为 `null`。保留可追溯的产物、命令和客户端记录，评分器不执行任务或核实证据来源。按[触发清单](evals/triggers.md)在目标客户端实测，`--dry-run` 仅检查清单。

---

## 安装与维护

本机同步只用 [deploy.py](scripts/deploy.py)。[install.py](scripts/install.py) 是内部模块。不接管个人客户端设置和 `hooks.json`。旧安装升级时只移除原先的 Git Guard 注册和脚本，保留其他钩子。

| 客户端 | 同步内容 |
| --- | --- |
| Codex | 全局规则、子代理、命令策略和技能 |
| Antigravity | 全局规则和技能 |
| cc-switch | 仅同步已有技能目录 |

- 只向已有客户端技能根目录分发。按[快速安装](#快速安装)预览，写入时只去掉 `--check`，保持提交和范围一致。
- Codex 全局指令有意留空时，用 `--global-item antigravity-agents-md` 仅更新 Antigravity 的全局指令。不要同时选 `agents-md` 或 `global/AGENTS.md`，它们会选中两端。
- `--skill` 可重复，单用只同步所选技能，不清理退役目录。`--global-item` 选择 `agents-md`、`roles`、`rules` 或具体路径，可与技能组合。跨技能引用联合预览引用方和直接依赖。只读依赖须先确认一致，写入限授权项，完成后联合复查。
- 同步后在实体技能目录或全局文件旁保存 `.<名称>.sync.sha256`。预览不写。已有本机差异且缺少基线时，核实上次安装提交后，两步均可加 `--base <完整哈希>`。只接受与该提交相符的内容，不覆盖已有基线。
- 共享联接必须指向选中的同名实体目录。错指、断链、残留备份或暂存目录均保留现场。按目录替换，成功项不整批回滚。审计允许退役技能仅残留 Python 字节码，全量同步仅清理空的退役目录及其空备份和空暂存目录。

### 命令速查

在仓库根目录执行。总验收使用本机 [uv](https://docs.astral.sh/uv/)、Git Bash 和 Git 自带的 OpenSSL 3，首次运行会下载 Ruff。安装引导验签、私有包校验、重定向凭据保护和验活失败回切均为必验项。

| 目的 | 命令 |
| --- | --- |
| 总验收 | `python -B scripts/verify.py` |
| 只读巡检（状态与同步预览） | `python -B scripts/maintain.py`（可加 `--verify`、`--remote`、`--verbose`） |
| 联合预览文档技能与 Git 接入指引 | `python -B scripts/deploy.py --revision "$revision" --skill me-docs --skill me-tools --check --verbose` |
| 只预览技能差异和退役目录 | `python -B scripts/deploy.py --skills-only --check` |
| 只预览全局规则、角色与命令策略 | `python -B scripts/deploy.py --global-only --check`（可用 `--global-item` 限定单类或单文件） |
| 审计技能与字符统计 | `python -B skills/0-learn/scripts/audit_skills.py --repo-root . --stats` |
| 校验回放清单 | `python -B evals/run_replay.py --dry-run`（可加 `--scope` / `--case`） |

---

[MIT License](LICENSE)
