# 0

个人 Agent 配置仓库，集中维护全局规则、Codex 子代理、Git 护栏和 9 个技能。

**项目哲学：低常驻、高信噪比、渐进式披露；软约定交给提示词，硬红线用代码约束 AI，追求效率与 Token 的甜点位。**

```text
输入  AGENTS.md、agents/、rules/、hooks/、skills/
同步  python scripts/deploy.py
输出  Codex、Antigravity、Claude Code 和 cc-switch 的本地配置或技能
```

## Quick Start

需要 Git 和 Python 3.11 或更新版本。先在 PowerShell 运行只读检查，再同步本机配置。

```powershell
git clone https://github.com/Avlonjune7/0.git
cd 0
python -B scripts/deploy.py --check
```

`--check` 列出差异，有差异时退出码为 1。确认本机配置可以应用仓库版本后再运行同步。

```powershell
python -B scripts/deploy.py
python -B scripts/deploy.py --check
```

## 核心用法

| 目标 | 同步内容 |
| --- | --- |
| Codex | 全局规则、子代理、命令策略、Git 护栏、技能 |
| Antigravity | 全局规则、Git 护栏、技能 |
| Claude Code | 已有 `~/.claude` 时同步 `CLAUDE.md` 和技能 |
| cc-switch | 本机配置的技能目录存在时同步技能 |
| Gemini CLI | 已有 `~/.gemini/skills` 时同步技能 |

| 命令 | 用途 |
| --- | --- |
| `python -B scripts/deploy.py --skills-only` | 只同步仓库维护的 9 个技能目录 |
| `python -B scripts/deploy.py --global-only` | 只同步全局规则、子代理、策略和护栏 |
| `python -B scripts/deploy.py --skills-only --check` | 只检查技能文件差异 |

部署会覆盖本机受管技能。先用上表的 `--skills-only --check` 核对差异。

### 仓库入口

| 路径 | 用途 |
| --- | --- |
| [AGENTS.md](AGENTS.md) | 各 Agent 共用的工作约定 |
| [agents/](agents/) | Codex 的只读检索、实施和独立审查角色 |
| [rules/default.rules](rules/default.rules) | Codex 命令执行规则 |
| [hooks/git_guard.py](hooks/git_guard.py) | Codex 和 Antigravity 的 Git 命令护栏 |
| [scripts/deploy.py](scripts/deploy.py) | 从仓库同步规则与技能到本机 |

### 技能入口

Codex 用 `$技能名` 手动调用工作流技能。Antigravity 和 Claude Code 用 `/技能名`。

| 技能 | 处理的任务 |
| --- | --- |
| [0-setup](skills/0-setup/SKILL.md) | 项目接入和文档核对 |
| [0-plan](skills/0-plan/SKILL.md) | 需求、规格和验收条件 |
| [0-build](skills/0-build/SKILL.md) | 实施与验证 |
| [0-review](skills/0-review/SKILL.md) | 独立审查规格或代码 |
| [0-optimize](skills/0-optimize/SKILL.md) | 复杂度和性能优化 |
| [0-handoff](skills/0-handoff/SKILL.md) | 本地交接 |
| [0-learn](skills/0-learn/SKILL.md) | 会话复盘和规则维护 |
| [me-ui](skills/me-ui/SKILL.md) | UI 组件、设计规范和页面验收 |
| [me-tools](skills/me-tools/SKILL.md) | CLI、构建和部署 |

<details>
<summary>维护、测试和行为回放</summary>

```powershell
python -B scripts/sync.py --preview
python -B skills/0-learn/scripts/audit_skills.py
python -B -m unittest discover -s tests -b
python -B evals/run_replay.py --dry-run
```

- [sync.py](scripts/sync.py) 从本机 cc-switch 技能目录反向更新仓库。预览只列文件差异。正式同步默认只推本次新建的提交；若本地已有未推提交或远端尚无 main，会先列出待推范围并停止。核对并单独发布后可重试。仅需本地提交时用 `--no-push`。
- [install.py](scripts/install.py) 的 `--tune-codex` 用于另外应用 Codex 设置和 hook 调优。
- [行为回放脚本](evals/run_replay.py) 可使用外部证据对比两份仓库，案例定义见 [回放清单](evals/replay_cases.jsonl)。

</details>

## License

[MIT](LICENSE)
