# 0 · 个人 Agent 工作台

直接说你想做什么。已有决定沿用，能自己查清的由 Agent 原生能力处理。只有影响结果的取舍或缺少授权时，才需要你决定。

## 日常使用

| 你说 | 会做什么 |
| --- | --- |
| 先聊聊退款重复提交该怎么办 | 讨论选择和影响，不写文件 |
| 把刚才确定的规则写成方案 | 写出待确认的规格，说明怎样算通过，停在草案 |
| 按已批准的方案修好，验证重复提交 | 实施并核对实际退款次数和账本，说明结果和缺口 |
| 查一下列表为什么慢 | 定位原因，只报告证据 |
| 把列表加速，结果保持一致 | 实施并在相同条件下对比耗时和结果 |
| [`$0-learn`](skills/0-learn/SKILL.md) 复盘刚才的交付 | 找出等待和返工原因，提出下次可复用的成果、可并行的工作及验证方法，确认后才写入 |

实施和优化可以直接自然语言委托，也可以点名使用下面的手动快捷指令（Codex 用 `$`，Antigravity 用 `/`；平时零常驻开销）：

- [`$0-build`](skills/0-build/SKILL.md) 接续当前已确认任务持续实施、排障与复测，直到本地交付。仅批准方案不会自动开工。
- [`$0-optimize`](skills/0-optimize/SKILL.md) 默认排查整个项目的结构和性能，主动找出可合并的概念、重复流程和运行开销。直接完成低风险改进并复测，重大取舍先说明影响并征求确认。也可限定范围或「只诊断，不改代码」。

有专门需要时可点名[规划](skills/0-plan/SKILL.md)、[独立评审](skills/0-review/SKILL.md)或[复盘](skills/0-learn/SKILL.md)。[界面](skills/me-ui/SKILL.md)与[工具和部署](skills/me-tools/SKILL.md)存放个人专有做法与本机/私有服务事实，按任务加载。

优先在本机完成专项验证和性能复测，再对最终改动完成项目必验。推送、发版、操作生产分别按已有授权执行。复用发布脚本已验证的结果，保留必需的远端检查，不为可选 CI 延迟交付。

## 安装与维护

<details>
<summary>查看安装、验收和同步方式</summary>

本机使用 Windows、PowerShell 7、Git、Python 3.15 和 uv。首次安装先克隆仓库，已有仓库直接从根目录运行验收和预览。

```powershell
git clone https://github.com/Avlonjune7/0.git
Set-Location 0
python -B scripts/verify.py
$revision = git rev-parse --verify HEAD
python -B scripts/deploy.py --revision "$revision" --check --verbose
```

[总验收](scripts/verify.py)运行 Ruff 无缓存静态检查和全模块单测，包含[技能审计](scripts/audit_skills.py)与[本地链接检查](scripts/check_links.py)。本机 `dev` 工具由 `D:\code\envs` 独立维护。

**预览不会写入，去掉 `--check` 会改变本机安装。** [分发脚本](scripts/deploy.py)预览返回 0 表示一致，1 可能是待同步、冲突或错误。获准同步后沿用同一完整哈希和范围，只移除 `--check`，写入后再预览。脚本在仓外临时副本运行该提交的总验收并预检所选目标，失败或存在冲突时不写入。

- `--target <已有临时技能目录>` 仅处理指定目录。普通分发面向 cc-switch、Codex 和 Antigravity 的现有技能根，保留已有共享关系（Codex 缺失且无独立基线时新建指向 cc-switch 同名目录的符号链接）。
- 只同步[清单](scripts/skill_catalog.py)内 7 个受管技能，`--skill` 可重复。个人技能及退役旧目录不会自动删除。
- `--global-only --global-item roles` 仅同步 Codex 的三个角色。[Explorer](agents/explorer.toml) 负责只读调查，[Worker](agents/worker.toml) 负责实施与验证，两者使用 Low 推理档位。[Reviewer](agents/reviewer.toml) 用 High，仅在点名 `0-review` 或明确要求独立评审时使用。角色均不固定模型。强制文件系统只读见 [Git 范围与只读隔离](skills/0-review/references/git-scope.md)。
- 常规同步保留未启用、主动留空或旧一行指引状态，只更新已启用的[全局约定](global/AGENTS.md)。手动启用全局约定时运行 `python -B scripts/deploy.py --global-only --global-item agents-md --revision "$revision"`。本仓不接管客户端命令策略、钩子和个人设置。
- 官方 shadcn 和 ui-sdk 由 skills CLI 独立管理，更新用 `npx skills@latest update -g ui-sdk shadcn`。全局 CLI 用 `npm install -g shadcn@latest` 安装，运行 `shadcn --version` 核对。

</details>

<details>
<summary>排查技能没有生效或行为退步</summary>

Codex 使用 `$技能名`，Antigravity 使用 `/技能名`。`0-*` 工作流只在点名时加载，`me-ui` 与 `me-tools` 按需加载。按[触发示例](evals/triggers.md)核实新会话实际加载路径、产物和未授权副作用。

[回放评分](evals/run_replay.py)只检查外部证据，`python -B evals/run_replay.py --scope sdd --dry-run` 仅核对清单。模型、客户端或工作流有重大变化时，固定任务与环境在隔离副本同条件对照复测。

```powershell
python -B evals/run_replay.py --repo <候选仓库> --evidence <候选证据> --baseline-repo <基线仓库> --baseline-evidence <基线证据>
```

</details>

[维护约定](AGENTS.md) · [MIT License](LICENSE)
