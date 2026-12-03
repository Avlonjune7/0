# 0

个人 Agent 配置单仓：用 1 份配置统一管理全局规则、子代理角色、安全护栏与 9 个技能，零漂移同步到 OpenAI Codex、Google Antigravity、Claude Code 与 cc-switch。

```text
0/ (AGENTS.md + agents/ + rules/ + hooks/ + skills/)
  └─ python scripts/deploy.py
       ├─ ~/.codex/            (规则 / 子代理 / execpolicy / 护栏 / 技能)
       ├─ ~/.gemini/config/    (规则 / 护栏 / 技能)
       ├─ ~/.claude/           (CLAUDE.md / 技能)
       └─ cc-switch            (技能同步)
```

## Quick Start

```powershell
git clone https://github.com/Avlonjune7/0.git
cd 0

# 全量同步到 4 个目标端
python scripts/deploy.py

# 零漂移校验（只检查不改文件，有差异退出码 1）
python scripts/deploy.py --check
```

| 命令 | 说明 |
| --- | --- |
| `python scripts/deploy.py --skills-only` | 仅同步 9 个技能 |
| `python scripts/deploy.py --global-only` | 仅同步全局规则、子代理与护栏 |
| `python scripts/install.py --tune-codex` | 新环境调优 Codex 配置 |

## 结构与技能

### 核心配置

| 路径 | 用途 |
| --- | --- |
| [AGENTS.md](AGENTS.md) | 全局规则（同步至 Codex / Antigravity / Claude） |
| [agents/](agents/) | Codex 子代理：[explorer](agents/explorer.toml)（只读检索）、[worker](agents/worker.toml)（实施）、[reviewer](agents/reviewer.toml)（无历史独立评审） |
| [rules/default.rules](rules/default.rules) | Codex `execpolicy` 护栏：硬拦截整库暂存、强推、`reset --hard`、`clean -f` 及高危系统命令 |
| [hooks/git_guard.py](hooks/git_guard.py) | Codex 与 Antigravity 共用 `PreToolUse` 安全护栏 |

### 工作流技能（手动触发：Codex `$0-xxx` / Antigravity & Claude `/0-xxx`）

| 技能 | 用途 |
| --- | --- |
| [0-setup](skills/0-setup/SKILL.md) | 接入 Git 与文档入口（默认仅建 `AGENTS.md`），支持深度建档与漂移同步 |
| [0-plan](skills/0-plan/SKILL.md) | 澄清需求并输出带 `AC-*` 验收条件的规格与切片 |
| [0-build](skills/0-build/SKILL.md) | 按需求或规格实施与验证；高风险变更触发独立评审 |
| [0-review](skills/0-review/SKILL.md) | 派无会话历史的只读子代理核查规格或代码变更 |
| [0-optimize](skills/0-optimize/SKILL.md) | 复杂度与性能优化：基线快照 → 分批重构 → 同口径复测 |
| [0-handoff](skills/0-handoff/SKILL.md) | 评估交接必要性并生成 `.handoff/` 本地交接文件 |
| [0-learn](skills/0-learn/SKILL.md) | 统计会话效率、复盘纠正根因，确认后回写并多端同步 |

### 个人偏好技能（按任务自动匹配，也可手动调用）

| 技能 | 用途 |
| --- | --- |
| [me-ui](skills/me-ui/SKILL.md) | React（shadcn/ui）/ Vue（shadcn-vue）选型、`DESIGN.md` 与页面验收 |
| [me-tools](skills/me-tools/SKILL.md) | Windows PATH/`.ps1` 排障、脚本静态检查、Go/Android 构建与 Debian/宝塔部署 |

<details>
<summary>维护、测试与行为回放（低频）</summary>

```powershell
# 静态审计技能篇幅、触发词与相对链接
python skills/0-learn/scripts/audit_skills.py

# 全量回归测试
python -B -m unittest discover -s tests -b

# 从本机 cc-switch 反向同步回本仓
python scripts/sync.py --preview
python scripts/sync.py --message "更新技能"

# 实验性行为回放：校验案例清单（evals/replay_cases.jsonl）并离线对比外部证据
python evals/run_replay.py --dry-run
python evals/run_replay.py --repo candidate --evidence candidate.json --baseline-repo baseline --baseline-evidence baseline.json
```

行为回放详见 [evals/run_replay.py](evals/run_replay.py) 与 [evals/replay_cases.jsonl](evals/replay_cases.jsonl)。

</details>

## License

MIT
