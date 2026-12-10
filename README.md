# 0

个人 Agent 配置仓库，集中维护全局规则、Codex 子代理、Git 护栏和 9 个技能。

**项目哲学：低常驻、高信噪比、渐进式披露；软约定交给提示词，硬红线用代码约束 AI，追求效率与 Token 的甜点位。**

```text
输入  AGENTS.md、agents/、rules/、hooks/、skills/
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
| Claude Code | 已有 `~/.claude` 时同步 `CLAUDE.md`、Git 护栏和技能 |
| cc-switch | 本机配置的技能目录存在时同步技能 |
| Gemini CLI | 已有 `~/.gemini/skills` 时仅同步技能（未接硬护栏） |

| 命令 | 用途 |
| --- | --- |
| `python -B scripts/deploy.py --skills-only` | 只同步仓库维护的 9 个技能目录并清理已退役技能 |
| `python -B scripts/deploy.py --global-only` | 只同步全局规则、子代理、策略和护栏 |
| `python -B scripts/deploy.py --skills-only --check` | 只检查技能文件差异 |

部署会覆盖本机受管技能并清理已退役技能目录。先用上表的 `--skills-only --check` 核对差异。

### 仓库入口

| 路径 | 用途 |
| --- | --- |
| [AGENTS.md](AGENTS.md) | 各 Agent 共用的工作约定 |
| [agents/](agents/) | Codex 的只读调查（explorer）、实施（worker）和独立评审（reviewer）角色 |
| [rules/default.rules](rules/default.rules) | Codex 命令执行规则 |
| [hooks/git_guard.py](hooks/git_guard.py) | Codex、Antigravity 和 Claude Code 的 Git 命令护栏 |
| [scripts/deploy.py](scripts/deploy.py) | 从仓库同步规则与技能到本机 |

### 技能入口

7 个 `0-*` 工作流由用户显式调用。Codex 用 `$技能名`，Antigravity 和 Claude Code 用 `/技能名`。`me-ui` 和 `me-tools` 可按任务自动触发。

```mermaid
flowchart TD
    Start["新任务"] --> Triage{"任务分流"}
    Triage -->|"独立维护 / 重构 / 单审"| Side["旁路直达：0-optimize / 0-review / 0-setup"]

    subgraph Core ["核心研发流（中途随时可用 0-handoff 交接）"]
        direction TB
        Plan["0-plan：定方案并落盘 Spec"] <-.->|"未接 Git 或 AGENTS.md"| SetupSub["顺手 0-setup"]
        Plan -->|"仅定方案"| SpecDone["交付 Spec，任务结束"]
        Plan -->|"人工拍板实施"| Build["0-build：按图施工 + verify 自修"]
    end

    Triage -->|"较大需求 / 边界未明 / 新项目"| Plan
    Triage -->|"明确小改 / 已有已批 Spec"| Build
    Build -->|"同类失败超 2 轮"| Stop["熔断停下交回人工"]
    Build -->|"验证通过，L2 或多方写入"| Review["0-review：独立只读评审"]
    Review -->|"发现问题"| Build
    Review -->|"通过"| Done["同步索引文档并本地交卷"]
    Build -->|"验证通过，L0/L1 且仅一方写入"| Done

    Core -.->|"涉及 UI / 工具避坑"| Auto["自动挂载：me-ui / me-tools"]
    Done -.->|"按需收尾"| Learn["0-learn 复盘 / 0-setup 校漂移"]
```

| 技能 | 处理的任务 |
| --- | --- |
| [0-setup](skills/0-setup/SKILL.md) | 项目接入、文档漂移核对与工作区清理 |
| [0-plan](skills/0-plan/SKILL.md) | 主脑定方案：澄清边界并落盘纯文本 Markdown Spec（不改代码） |
| [0-build](skills/0-build/SKILL.md) | 执行端施工：按已批 Spec 或明确需求小步实施、验证与按级评审 |
| [0-review](skills/0-review/SKILL.md) | 独立只读评审规格、技术方案或代码变更 |
| [0-optimize](skills/0-optimize/SKILL.md) | 全工程降复杂度和性能优化 |
| [0-handoff](skills/0-handoff/SKILL.md) | 换工具、换目录或分出支线时的本地交接 |
| [0-learn](skills/0-learn/SKILL.md) | 会话复盘和规则维护 |
| [me-ui](skills/me-ui/SKILL.md) | UI 组件、设计规范和页面验收 |
| [me-tools](skills/me-tools/SKILL.md) | CLI、构建和部署 |

<details>
<summary>维护、测试和行为回放</summary>

```powershell
python -B scripts/sync.py --preview
python -B skills/0-learn/scripts/audit_skills.py --repo-root .
python -B -m unittest discover -s tests -b
python -B evals/run_replay.py --dry-run
```

- [sync.py](scripts/sync.py) 从本机 cc-switch 技能目录反向更新仓库。预览只列文件差异。正式同步默认只推本次新建的提交；若本地已有未推提交或远端尚无 main，会先列出待推范围并停止。核对并单独发布后可重试。仅需本地提交时用 `--no-push`。
- [install.py](scripts/install.py) 的 `--tune-codex` 用于另外应用 Codex 设置和 hook 调优。
- [行为回放脚本](evals/run_replay.py) 的 `--dry-run` 只校验[回放清单](evals/replay_cases.jsonl)。比较两个版本的实际表现时，需提供各自的运行证据。

</details>

## License

[MIT](LICENSE)
