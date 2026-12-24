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

### 从计划到交付

1. 需求有取舍时，在 Codex 用官方 `@Plan`，默认先调查再批量提问。计划写清可独立验收的业务路径、通过证据和交付范围。仅批准计划不会开工。
2. 明确委托实施。需要持续追踪时，在支持 Goal 的客户端使用 `/goal 按已确认的计划实施，完成全部必验并本地交付`。要推送、发版或部署时明确写入授权范围。以客户端显示的目标状态确认 Goal 已启用。

简单任务可直接用自然语言委托。没有对应原生能力的客户端按[全局约定](global/AGENTS.md)执行。普通消息不会自动创建 Goal。

### 专项技能

- [`$0-optimize`](skills/0-optimize/SKILL.md) 默认排查整个项目的结构和性能，主动找出可合并的概念、重复流程和运行开销。直接完成低风险改进并复测，重大取舍先说明影响并征求确认。也可限定范围或「只诊断，不改代码」。
- [`$0-review`](skills/0-review/SKILL.md) 用于独立评审，[`$0-learn`](skills/0-learn/SKILL.md) 用于复盘。两者按明确委托使用。
- [界面与用户体验](skills/me-ui/SKILL.md)和[工具与部署](skills/me-tools/SKILL.md)按需加载。已有验收命令直接运行，Windows 下的 `dev` 排障、临时产物、提交快照和 WSL2 验收见[本机验收](skills/me-tools/references/windows-and-cli.md#本机验收)。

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

[总验收](scripts/verify.py)运行 Ruff 无缓存静态检查和全模块单测，包含[技能审计](scripts/audit_skills.py)（校验策略、结构与本地相对链接）。本机 `dev` 工具由 `D:\code\envs` 独立维护。

**预览不会写入，去掉 `--check` 会改变本机安装。** [分发脚本](scripts/deploy.py)预览返回 0 表示一致，1 可能是待同步、冲突或错误。获准同步后沿用同一完整哈希和范围，只移除 `--check`，写入后再预览。脚本在仓外临时副本运行该提交的总验收并预检所选目标，失败或存在冲突时不写入。

- `--target <已有临时技能目录>` 仅处理指定目录。普通分发面向 cc-switch、Codex 和 Antigravity 的现有技能根，保留已有共享关系（Codex 缺失且无独立基线时新建指向 cc-switch 同名目录的符号链接）。
- 只同步[清单](scripts/skill_catalog.py)内的受管技能，`--skill` 可重复。个人技能及退役旧目录不会自动删除。
- 明确要清理已退役的本机副本时，用 `--retire-skill <旧技能名> --base <旧版完整提交哈希>`（可重复指定技能），仍用新版 `--revision` 先预览再写入。仅当新版已移除技能、旧版内容与本机副本及同步基线一致时才清理。共享副本先解除对应链接。缺少基线、存在本地修改或链接指向未选目录时停止。只清退时不会安装其他技能，可同时指定 `--global-item agents-md` 更新全局约定。脚本只处理文件和链接，CC Switch 的安装登记和发现缓存需另行核对。
- `--global-only --global-item roles` 仅同步 Codex 的三个角色。[Explorer](agents/explorer.toml) 负责只读调查，[Worker](agents/worker.toml) 负责实施与验证，两者使用 Low 推理档位。[Reviewer](agents/reviewer.toml) 用 High，仅在点名 `0-review` 或明确要求独立评审时使用。角色均不固定模型。强制文件系统只读见 [Git 范围与只读隔离](skills/0-review/references/git-scope.md)。
- 常规同步只更新已启用的[全局约定](global/AGENTS.md)。文件缺失时可用 `--global-only --global-item agents-md` 显式启用。主动留空的文件始终保留，本地修改与同步基线不符时停止。本仓不接管客户端命令策略、钩子和个人设置。
- 官方 `shadcn` 和 `ui-sdk` 技能由 skills CLI 独立管理，更新用 `npx skills@latest update -g ui-sdk shadcn`。官方工具独立安装，均不随本仓库分发。PowerShell 用 `designmd` 调用 [Google DESIGN.md](https://github.com/google-labs-code/design.md)，避免与 Markdown 文件关联冲突。

```powershell
npm install -g shadcn@latest '@google/design.md@latest'
shadcn --version
designmd --version
```

</details>

<details>
<summary>排查技能没有生效或行为退步</summary>

Codex 使用 `$技能名`，Antigravity 使用 `/技能名`。`0-*` 工作流只在点名时加载，`me-ui` 与 `me-tools` 按需加载。按[触发示例](evals/triggers.md)核实新会话实际加载路径、产物和未授权副作用。

</details>

[维护约定](AGENTS.md) · [MIT License](LICENSE)
