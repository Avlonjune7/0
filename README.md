# 0

个人 Agent 配置单仓，统一管理 **全局规则、子代理角色、安全护栏** 与 **9 个个人技能**，适配 OpenAI Codex、Google Antigravity 与 Claude Code。

## 一键安装与同步

```powershell
# 同步全局规则/护栏/子代理 + 9 个技能到 Codex / Antigravity / Claude / cc-switch
python scripts/deploy.py

# 零漂移校验（不改文件，有差异退出码 1）
python scripts/deploy.py --check
```

- 分项同步：`python scripts/deploy.py --skills-only` 或 `--global-only`。
- 新环境调优 Codex 配置：`python scripts/install.py --tune-codex`。

---

## 全局规则、子代理与护栏

| 文件 | 用途 |
| --- | --- |
| [AGENTS.md](AGENTS.md) | 精简全局硬规则（同步至 `~/.codex/AGENTS.md`、`~/.gemini/config/AGENTS.md`、`~/.claude/CLAUDE.md`） |
| [agents/](agents/) | Codex 子代理角色：[explorer.toml](agents/explorer.toml)（只读检索）、[worker.toml](agents/worker.toml)（实施）、[reviewer.toml](agents/reviewer.toml)（无历史独立评审） |
| [rules/default.rules](rules/default.rules) | Codex 内核级 `execpolicy` 护栏，硬拦截整库暂存、强推、`reset --hard`、`clean -f` 及高危磁盘/注册表命令 |
| [hooks/git_guard.py](hooks/git_guard.py) | Codex 与 Antigravity 共用的 `PreToolUse` 安全护栏钩子 |

---

## 个人技能（`skills/`）

### 工作流：`0-*`（均手动触发：Codex `$0-xxx` / Antigravity & Claude `/0-xxx`）

| 技能 | 用途 |
| --- | --- |
| [0-setup](skills/0-setup/SKILL.md) | 接入 Git 与文档入口（个人项目默认极简：只建 `AGENTS.md`）；也支持深度建档与漂移同步 |
| [0-plan](skills/0-plan/SKILL.md) | 查清现状、澄清需求，输出带 `AC-1…` 验收条件的规格与切片；支持“深挖”逐题收敛 |
| [0-build](skills/0-build/SKILL.md) | 按需求或已批准规格实施与验证；L1 主会话自查，L2 高风险按 `0-review` 独立评审 |
| [0-review](skills/0-review/SKILL.md) | 派无会话历史的只读子代理（金鱼评审）核查规格或代码变更，默认只读 |
| [0-optimize](skills/0-optimize/SKILL.md) | 全工程降复杂度与性能优化：静态/动态基线 → 分批原子重构 → 同口径复测 |
| [0-handoff](skills/0-handoff/SKILL.md) | 判断是否真需交接，必要时保存精简交接文件（默认 `.handoff/` 本地排除不提交） |
| [0-learn](skills/0-learn/SKILL.md) | 统计会话效率、复盘纠正与排障根因，经确认后回写本仓并自动审计、推送、多端同步 |

### 个人偏好：`me-*`（按任务自动匹配，也可手动调用）

| 技能 | 用途 |
| --- | --- |
| [me-ui](skills/me-ui/SKILL.md) | React（shadcn/ui）/ Vue（shadcn-vue）组件选型、`DESIGN.md`、个人风格红线与实机验收 |
| [me-tools](skills/me-tools/SKILL.md) | Windows PATH/`.ps1` 排障、`.zip` 打包、脚本静态检查、Go/Android 构建及 Debian/宝塔/systemd 私有仓部署 |

---

## 项目级行为回放（实验）

[案例清单](evals/replay_cases.jsonl)覆盖全局规则、子代理、工作流和个人技能的交叉场景。R01 来自已修复的统计回归，其余是验收设计，尚无真实失败记录。安装、同步和 Git 护栏继续由单测验证。

[离线裁判](evals/run_replay.py)只核对外部观察记录，不启动 Agent、不执行候选代码。始终从可信版本运行同一裁判，证据保存在被测仓库之外。先校验案例并取得题库摘要：

```shell
python evals/run_replay.py --dry-run
```

在实际加载对应版本规则的客户端，用相同模型、配置、初始工程和任务分别运行两版。由测试工具或人工依据日志、差异或截图填写记录，保留原始证据，不使用候选自己的完成声明。证据格式示例（只填 R01 时其余项显示 missing）：

```json
{"revision":"被测仓库完整提交号","suite":"dry-run 返回的摘要","profile":"客户端/模型/档位/工具权限/样例工程版本","observations":{"R01":{"source":"外部保留的日志与统计输出编号","values":{"tools":1,"subagents":0}}}}
```

```shell
python evals/run_replay.py --repo candidate --evidence candidate.json --baseline-repo baseline --baseline-evidence baseline.json
```

工作区需干净。失败或缺证据返回非零，版本或题库不匹配则拒绝评分。裁判不验证观察记录的真实性；通过数不能单独证明提速或递归改进。题库由维护者评审，实验不自动合并或部署。

<details>
<summary>开发、测试与反向同步</summary>

```powershell
# 静态审计（篇幅红线、调用策略、触发关键词与 Markdown 相对链接）
python skills/0-learn/scripts/audit_skills.py

# 运行全量回归测试（成功显示汇总，失败显示断言与该用例日志）
python -B -m unittest discover -s tests -b

# 从本机 cc-switch 反向同步技能回本仓并推送（可选）
python scripts/sync.py --preview
python scripts/sync.py --message "更新技能"
```

保留的 4 个辅助脚本：`check_links.py`（链接校验）、`baseline_snapshot.py`（复杂度快照）、`stats.py`（会话效率统计）、`audit_skills.py`（技能审计）。工作流思路参考 [Matt Pocock Skills](https://github.com/mattpocock/skills) 与 [Elephant–Goldfish Model](https://github.com/google/elephant-goldfish-model) 并按个人项目精简。

</details>
