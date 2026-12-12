# 0

个人 Agent 配置仓库，集中维护全局规则、Codex 子代理、Git 护栏和 10 个技能。

**项目哲学：低常驻、高信噪比、渐进式披露；软约定交给提示词，硬红线用代码约束 AI，追求效率与 Token 的甜点位。**

```text
输入  global/AGENTS.md、agents/、rules/、hooks/、skills/
同步  python scripts/deploy.py
输出  各客户端的本地配置或技能，具体范围见下方同步表
```

## Quick Start

需要 Git 和 Python 3.11 或更新版本。先在 PowerShell 运行只读检查，再同步本机配置。

```powershell
git clone https://github.com/Avlonjune7/0.git
cd 0
python -B scripts/deploy.py --check
```

`--check` 返回 0 表示本机与仓库一致。返回 1 时先看输出：若报告源文件或目标目录错误，先修复；若只列出待同步差异，确认后再执行部署。

```powershell
python -B scripts/deploy.py
python -B scripts/deploy.py --check
```

## 核心用法

| 目标 | 同步内容 |
| --- | --- |
| Codex | 全局规则、子代理、命令策略、Git 护栏、技能 |
| Antigravity | 全局规则、Git 护栏、技能 |
| Claude Code（可选） | 仅当能找到 `claude` 命令且已有 `~/.claude` 时同步，残留目录不触发安装 |
| cc-switch | 本机配置的技能目录存在时同步技能 |
| Gemini CLI | 已有 `~/.gemini/skills` 时仅同步技能（未接硬护栏） |

Git 护栏用于防误操作，拦截常见的整库暂存、丢弃改动、强删本地分支、删除远端引用、清空 stash 和删除主目录或 .git 目录等命令，无法防止刻意绕过。
删除检查覆盖绝对路径和相对路径下的 `.git` 目录。Codex Code Mode 会逐条检查 `exec_command` 中直接写出的 `cmd` 字符串，变量和动态拼接的命令无法保证识别。

| 命令 | 用途 |
| --- | --- |
| `python -B scripts/deploy.py --skills-only` | 只同步仓库维护的 10 个技能目录并清理已退役技能 |
| `python -B scripts/deploy.py --global-only` | 只同步全局规则、子代理、策略和护栏 |
| `python -B scripts/deploy.py --skills-only --check` | 只检查技能文件差异 |

部署会覆盖本机受管技能并清理已退役技能目录（含旧版 `0-setup`）。先用上表的 `--skills-only --check` 核对差异，保留需要的本机改动。

### 仓库入口

| 路径 | 用途 |
| --- | --- |
| [global/AGENTS.md](global/AGENTS.md) | 各客户端共用的全局约定，安装时写入目标 AGENTS.md 或 CLAUDE.md |
| [AGENTS.md](AGENTS.md) | 仅维护本仓库时使用，不同步给其他项目 |
| [agents/](agents/) | Codex 的只读调查（explorer）、实施（worker）和独立评审（reviewer）角色 |
| [rules/default.rules](rules/default.rules) | Codex 命令执行规则 |
| [hooks/git_guard.py](hooks/git_guard.py) | Codex、Antigravity 和 Claude Code 的 Git 命令护栏 |
| [scripts/deploy.py](scripts/deploy.py) | 从仓库同步规则与技能到本机 |

### Codex 角色和权限

调查用 Sol medium，实施用 Sol high，独评用 Astra high。模型名和推理强度见 [agents/](agents/)。主会话模型、记忆、插件和个人表达偏好留在本机，安装与同步均不改写 `~/.codex/config.toml`。

[子代理继承主会话的权限和速度档](https://learn.chatgpt.com/docs/agent-configuration/subagents)。`explorer` 和 `reviewer` 的只读要求属于行为约定。需要文件系统强制只读时，从只读主会话发起评审。

<details>
<summary>在支持 MXC 的 Windows 上隔离评审</summary>

在项目根目录启动独立的只读会话。以下示例仅评审暂存区，按任务补充原始需求和验收条件。

```powershell
codex -a never -c windows.sandbox=mxc exec -s read-only --disable apps --disable plugins -c mcp_servers.node_repl.enabled=false "用一名无历史 reviewer 独评 git diff --cached 相对 HEAD 的改动。"
```

这些开关仅对本次运行生效。[MXC](https://learn.chatgpt.com/docs/windows/windows-sandbox) 隔离本地命令，外部工具另受各自权限控制。若本机还有其他可写 MCP 服务，需单独停用。Git 无法枚举工作区时，见[只读评审](skills/0-review/references/git-scope.md)。

</details>

### 技能入口

8 个 `0-*` 工作流按需点名，Codex 用 `$技能名`，Antigravity 用 `/技能名`。Codex 通过调用策略关闭自动选择，Antigravity 依靠技能描述区分适用场景。`me-ui` 和 `me-tools` 可按任务自动触发。

明确的低风险小改直接定位、修改、验证、交付。已有证据足够时停止扩读，保留项目必验项。接入项目、核对或修订文档时直接说明范围即可。仅检查时只读。需要为全库、复杂模块或完整业务流程深度建档时，调用 `0-docs`。

```mermaid
flowchart TD
    Start["新任务"] --> Split{"需求是否清晰、范围是否小？"}

    Split -->|"未明 / 较大 / 新项目"| Plan["0-plan：主脑定方案（查事实 · L2 先预审 · 批准落盘 Spec 即停）"]
    Plan -.->|"仅要方案到此为止；要实施则把 Spec 交执行端"| Build

    Split -->|"明确小改 / 已有已批 Spec"| Build["0-build：按图施工（小步改 · verify 自修 2 轮熔断 · L2 触发独评）"]

    Build --> Done["停在本地交卷（提交 / 推送 / 部署需单独确认）"]
```

| 层级 | 技能 | 处理的任务 |
| --- | --- | --- |
| 研发主干 | [0-plan](skills/0-plan/SKILL.md) | 主脑定方案：澄清边界并落盘纯文本 Markdown Spec（不改代码） |
| 研发主干 | [0-build](skills/0-build/SKILL.md) | 按已批 Spec 或明确需求实施，复用或建立[项目验收入口](skills/0-build/references/verify.md)，按风险评审 |
| 按需工具 | [0-docs](skills/0-docs/SKILL.md) | 从源码梳理模块边界、业务流程和验证入口，建立文档导航 |
| 按需工具 | [0-review](skills/0-review/SKILL.md) | 只读评审规格、技术方案或代码变更，默认主会话完成，L2 或点名独评时启用独立评审 |
| 按需工具 | [0-optimize](skills/0-optimize/SKILL.md) | 全工程优化，含提示词、技能读取与重复执行。可单独[扫描结构与清理候选](skills/0-optimize/references/workspace.md) |
| 按需工具 | [0-handoff](skills/0-handoff/SKILL.md) | 换工具、换目录或分出支线时的本地交接 |
| 按需工具 | [0-learn](skills/0-learn/SKILL.md) | 会话复盘和规则维护，按需统计 Codex 工具返回文本量 |
| 按需工具 | [0-retro](skills/0-retro/SKILL.md) | 给定项目路径，从关联会话正文复盘需求、返工和验收 |
| 自动挂载 | [me-ui](skills/me-ui/SKILL.md) | 统一设计参考（84 品牌蓝本 + 151 风格与布局）、UI 组件、设计规范和页面验收 |
| 自动挂载 | [me-tools](skills/me-tools/SKILL.md) | CLI、构建和部署 |

### 本地验收

在仓库根目录运行以下命令。需要安装 [uv](https://docs.astral.sh/uv/)，首次运行时 uvx 会下载 Ruff。

```powershell
python -B scripts/verify.py
```

先用 Ruff 检查重复定义和未定义名称（F811、F821），通过后再跑全量单测和技能审计。任一步失败即返回非零退出码。推送到 GitHub 不会自动运行验收。

接入其他项目时，先找现有总验收命令。缺失时用项目原生工具串联有效检查，或按需配置 [Python 模板](skills/0-build/assets/verify.py)。空模板会报错。只查工作区结构和清理候选时可单独运行以下命令，默认不写文件，也不跑性能测量。

```powershell
python -B skills/0-optimize/scripts/baseline_snapshot.py --workspace --root .
```

<details>
<summary>维护和行为回放</summary>

```powershell
python -B scripts/sync.py --preview
python -B evals/run_replay.py --dry-run
```

- [0-learn](skills/0-learn/SKILL.md) 优先合并、下沉或淘汰旧规则。采纳提案只改源文件并本地验证。明确要求发布本系统的经验时，才提交、推送 main 并同步本机。单独授权某个动作时只执行该动作。
- 单独核对技能时运行 `python -B skills/0-learn/scripts/audit_skills.py --repo-root .`。按需用 [stats.py](skills/0-learn/scripts/stats.py) 对照同条件任务，Codex 的 Uncached 为同一累计记录中输入减去缓存输入的 Token 数，缺数据时显示 n/a。另按原需求核对首轮完成、纠正次数、漏验、误改和越权。
- [sync.py](scripts/sync.py) 从本机 cc-switch 技能目录反向更新仓库。`--preview` 只列差异。默认有变化时创建本地提交，不访问远端，兼容 `--no-push`。要同时推送本次新建的提交，须在同步时显式指定 `--push`。推送要求 origin 只有一个推送地址且与拉取地址一致。已有未推提交或远端尚无 main 时，发布模式会先列出待推范围并停止，须另行核对和发布。
- [install.py](scripts/install.py) 保留 `--tune-codex` 兼容旧命令，仅额外清理 Codex 的 Impeccable `PostToolUse` 和 `Stop` 钩子。
- [行为回放脚本](evals/run_replay.py) 的 `--dry-run` 只校验[回放清单](evals/replay_cases.jsonl)。比较两个版本的实际表现时，需提供各自的运行证据。

</details>

## License

[MIT](LICENSE)
