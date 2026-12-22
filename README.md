# 0 · 个人 SDD Agent 系统

你决定目标、边界和关键取舍。Agent 自主选择实现，程序验证能判定的结果。规格（Spec）记录确认过的行为，验收条件（AC）说明怎样证明它成立。

[快速安装](#快速安装) · [日常工作流](#日常工作流) · [技能导航](#技能导航) · [代码裁判](#代码裁判) · [安全与授权](#安全与授权) · [持续进化](#持续进化) · [命令速查](#命令速查)

<a id="设计哲学"></a><a id="系统架构"></a>
[全局规则](global/AGENTS.md)管跨项目边界，[仓库约定](AGENTS.md)管 0 的维护，操作细节按需读[对应技能](#技能导航)。[技能清单](skills/0-learn/scripts/skill_catalog.py)统一决定审计和分发范围。

---

<a id="首次安装"></a>
## 快速安装

使用本机 Windows、PowerShell 7、Git 和 Python 3.15。克隆仓库后，先预览本机客户端目录的差异。

```powershell
git clone https://github.com/Avlonjune7/0.git
Set-Location 0
$revision = git rev-parse --verify HEAD
python -B scripts/deploy.py --revision "$revision" --check --verbose
```

退出码 `0` 表示一致，`1` 可能是待同步、冲突或错误。遇到 `CONFLICT` 或错误先处理，确认后沿用同一提交哈希与范围写入。

```powershell
python -B scripts/deploy.py --revision "$revision" --verbose
```

发生冲突时保留本机内容，其他安全项正常更新，详见[安装与维护](#安装与维护)。

---

## 日常工作流

直接说要得到什么结果即可。明确的小改用需求和复现条件直接验收。需要对齐业务决策时，用 Spec 记录范围和 AC。草案待确认，批准后作为实施依据。变更只更新已确认的部分，保留原决定和仍然有效的 AC。

例如「退款成功后重复提交不能再次退款」。AC-1 可写成「同一订单首次退款成功后再次提交，返回原退款结果，账本仅有一笔退款」。验收时用重试请求和账本记录核对，数据库与算法由项目决定。

下表以业务项目为例。0 仓库自身的日常发布按[仓库约定](AGENTS.md)推送 `main` 并同步本机。

| 任务 | 操作 | 停止位置 |
| --- | --- | --- |
| 讨论想法 | `$0-plan 只聊退款流程的取舍` | 不写文件 |
| 制定方案 | `$0-plan 为退款功能写规格和验收条件` | 交付草案，仅批准规格不改业务代码 |
| 连续执行 | 按已确认的退款规则补规格，然后直接实现并验证 | 完成已授权范围，新增业务决定单独确认 |
| 实施与验证 | `$0-build 按已批准的退款规格实施并验收` | 默认本地交付 |
| 仅推送 | 在开工指令后加「通过后推送 GitHub」 | 核对远端提交，不发版 |
| 交付正式版 | 改为「通过后推送 GitHub 并发布正式版」 | 验证发行包与安装入口，给出 Release 链接、首装和更新命令 |

私有服务按[发布与部署规范](skills/me-tools/references/server-deploy.md)交付。**发版和更新生产分开授权、分开验证。**

---

## 技能导航

Codex 用 `$技能名`，Antigravity 用 `/技能名`。手动点名 `0-*`，`me-*` 允许按需自动加载。

| 入口 | 适用场景 |
| --- | --- |
| [0-plan](skills/0-plan/SKILL.md) | 讨论目标，制定规格和验收条件 |
| [0-build](skills/0-build/SKILL.md) | 实施、[多会话并行](skills/0-build/SKILL.md#多会话并行)、验收与交付 |
| [0-review](skills/0-review/SKILL.md) | 只读评审，未指定对象时默认全项目。[汇报等级](skills/0-review/SKILL.md#分级与汇报)只筛选输出 |
| [0-optimize](skills/0-optimize/SKILL.md) | 排查性能、精简结构或[扫描工作区](skills/0-optimize/references/workspace.md) |
| [0-learn](skills/0-learn/SKILL.md) | 复盘当前会话或[整个项目](skills/0-learn/references/project.md)，提出可复用改进 |
| [me-docs](skills/me-docs/SKILL.md) | 项目接入、建档、整理和[源码同步验收](skills/me-docs/references/sync.md) |
| [me-ui](skills/me-ui/SKILL.md) | 原创设计与蓝本选型、工程 DESIGN.md 模板、组件开发与实机验收 |
| [me-tools](skills/me-tools/SKILL.md) | [Git 接入](skills/me-tools/references/git-setup.md)、工具排障、构建、[安装工具](skills/me-tools/references/installer.md)与发版 |

---

## 代码裁判

业务项目按[全局 SDD 规则](global/AGENTS.md#执行)与[项目验收](skills/0-build/references/verify.md)执行。公开行为变化同步受影响说明和示例。内部改动验证行为不变，按项目或用户要求留档。

交付时让每项 AC 都能找到对应的结果和证据。可以合并说明，不强制另建报告。项目必验失败或缺失会阻止提交和推送，即使问题早已存在。可选检查发现实际回归也要处理。经核实无关的可选异常单列说明。

本仓库用 [verify.py](scripts/verify.py) 运行 Ruff（`E9,F`）与全模块并行单测（含技能审计）。技能审计检查调用策略、结构和链接，篇幅不影响验收。空测试集、漏模块或任何失败均不通过。推送不会代跑验收。

## 安全与授权

- **私有资料边界**：只暂存授权路径。根 `PRIVATE.md` 或已有 `ssh.md` 留在本机，默认不读、不提交、不打包、不发布。
- **原生命令限制**：Codex 使用[前缀规则](rules/default.rules)，Antigravity 桌面端与 CLI 使用各自的本机 Deny 设置，拦截常见强推、硬重置、强制清理、整库丢弃和磁盘破坏命令。
- **只读隔离**：角色只读属于行为约定；需要文件系统级强制隔离时，见 [Windows MXC 示例](skills/0-review/references/git-scope.md#windows-只读隔离)。

## 上下文与效率

本机用 `dev plan` 探测验收入口，`dev run -- <命令>` 提取诊断。批量工作见[并行与硬件加速](skills/me-tools/references/windows-and-cli.md#windows-批处理与硬件加速)。[Explorer](agents/explorer.toml) 只读调查，[Worker](agents/worker.toml) 实施验证，均沿用 Low，复杂判断可以由主会话承担。仅用户调用 `0-review` 或明确要求独立评审时启动无历史的 [Reviewer](agents/reviewer.toml)（High）。

## 持续进化

先看旧规则能否退役。示例、工具和偏好帮助 Agent 选择方法，用户决定、项目契约、验收与授权边界约束最终结果。只有真实任务证明确有收益且没有扩大权限或损害质量时，才把做法固化。

- [复盘提案与交付](skills/0-learn/SKILL.md#提案与交付)按确认范围执行。0 的推送授权不扩展到业务仓库。
- <a id="新模型发布后"></a>**新模型对照评估**：新模型发布后，固定客户端、模型、权限、项目起点和任务，在隔离副本中只替换待测项。先查产物、返工、漏验、越权和人工介入，再用[统计脚本](skills/0-learn/scripts/stats.py)比较完整耗时、非缓存输入与输出 Token，考虑维护成本。
- **回放与触发校验**：[场景回放](evals/run_replay.py)按外部观察证据判分，`--scope global` 选择跨项目规则，`--scope repo` 选择本仓维护。每项 `values` 中的 `expect` 字段决定通过与否，`observe` 字段仅进诊断。按[触发清单](evals/triggers.md)在目标客户端实测，`--dry-run` 仅检查清单。

用 `python -B evals/run_replay.py --scope sdd --dry-run` 获取 SDD 用例和清单摘要。在隔离的业务样例上执行任务，分别记录两版规则的实际产物、测试结果和副作用。外部证据 JSON 包含规则仓库的完整提交 `revision`、相同的清单摘要 `suite`、描述客户端和样例条件的 `profile`，以及按用例 ID 索引的 `observations`。每条记录给出证据出处 `source` 和观察值 `values`，不要把期望值当实测值。

```powershell
python -B evals/run_replay.py --scope sdd --repo <候选仓库> --evidence <候选证据> --baseline-repo <基线仓库> --baseline-evidence <基线证据>
```

两份规则仓库均须干净。结果中的 `gaps` 列出缺来源、缺字段与不符项。`improvements` 和 `regressions` 仅比较证据齐全的通过与失败，任一侧缺证据单列 `incomplete`。候选未通过或对照不完整时命令返回非零。

---

## 安装与维护

本机同步只用单一入口 [deploy.py](scripts/deploy.py)，从已提交的 Git 快照读取，不接管个人客户端设置和钩子。

| 客户端 | 同步内容 |
| --- | --- |
| cc-switch | 实体技能目录（`D:\DATA\cc switch\skills`） |
| Codex | 子代理、命令策略、`~\.codex\skills` 下的受管技能和已启用的 `~\.codex\AGENTS.md` |
| Antigravity | `~\.gemini\config\skills` 下的受管技能和已启用的 `~\.gemini\config\AGENTS.md` |

- 两端已有的非空 `AGENTS.md` 随全局项同步。预览分端显示状态，内容一致但缺基线时，正式同步会登记基线。个人改动保留并报冲突。留空表示停用，默认跳过缺失文件。显式选择 `--global-item agents-md` 可在两端首次创建缺失文件，仍保留主动留空的文件。
- 只向已有技能根目录分发。保留指向所选同名实体的已有联接（Junction），其余按实体目录同步，不创建联接。客户端升级或调整挂载后，用[触发清单](evals/triggers.md)分别核实桌面端与 CLI 实际读取的技能路径。按[快速安装](#快速安装)预览，写入时只去掉 `--check`，保持提交和范围一致。
- `--skill` 可重复，单用只同步所选技能。`--global-item` 选择 `roles`、`rules`、`agents-md` 或具体路径，可与技能组合。跨技能引用联合预览引用方和直接依赖。
- 同步后在实体技能目录或全局文件旁保存 `.<名称>.sync.sha256`（预览不写）。已有本机差异且缺少基线时可加 `--base <完整哈希>`。清单外的个人技能原样保留。
- 本机用 `npm install -g shadcn@latest` 安装或更新全局 CLI，用 `shadcn --version` 核对版本。注册表查询、项目初始化与验收见 [me-ui](skills/me-ui/SKILL.md)。
- 官方 [shadcn](https://github.com/shadcn-ui/ui/tree/main/skills/shadcn) 和 [ui-sdk](https://github.com/vercel-labs/ui) Skill 由 `skills` CLI 单独管理。首次安装用 `-g -a codex antigravity --copy`，cc-switch 的这两个目录通过 Junction 共享 Codex 的 `~\.agents\skills` 下的同名目录。下方更新命令同时刷新共享目录和 Antigravity 的独立副本。

### 命令速查

| 目的 | 命令 |
| --- | --- |
| 总验收 | `python -B scripts/verify.py` |
| 仅更新两个官方 UI 技能 | `npx skills@latest update -g ui-sdk shadcn` |
| 工作区状态与全量同步预览 | `git status -sb; python -B scripts/deploy.py --check --verbose` |
| 联合预览文档技能与 Git 接入指引 | `python -B scripts/deploy.py --revision "$revision" --skill me-docs --skill me-tools --check --verbose` |
| 只预览技能差异 | `python -B scripts/deploy.py --skills-only --check` |
| 只预览全局角色、命令策略与已启用的规则 | `python -B scripts/deploy.py --global-only --check`（可用 `--global-item` 限定单类或单文件） |
| 审计技能策略、结构和链接 | `python -B skills/0-learn/scripts/audit_skills.py --repo-root .`（按需加 `--stats` 查看字符统计） |
| 校验回放清单 | `python -B evals/run_replay.py --dry-run`（可加 `--scope` / `--case`） |

---

[MIT License](LICENSE)
