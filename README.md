# 0 · 个人 Agent 工作台

直接说你想做什么。已有决定沿用，能自己查清的由 Agent 处理。只有影响结果的取舍或缺少授权时，才需要你决定。

## 日常使用

| 你说 | 会做什么 |
| --- | --- |
| 先聊聊退款重复提交该怎么办 | 讨论选择和影响，不写文件 |
| 把刚才确定的规则写成方案 | 写出待确认的规格，说明怎样算通过，停在草案 |
| 按已批准的方案修好，验证重复提交 | 实施并核对实际退款次数和账本，说明结果和缺口 |
| 查一下列表为什么慢 | 定位原因，只报告证据 |
| 把列表加速，结果保持一致 | 实施并在相同条件下对比耗时和结果 |

实施和优化可以直接说，也可以点名使用下面的工作流。Codex 用 `$`，Antigravity 用 `/`。

- [`$0-build`](skills/0-build/SKILL.md) 接着已确定的任务实施，验证失败就排查、修复、复测，直到本地交付。仅批准方案不会自动开工。
- [`$0-optimize`](skills/0-optimize/SKILL.md) 默认看整个项目，直接完成收益明确的低风险改进，复测后本地交付。重大取舍先问。可以限定范围，如 `$0-optimize 只优化订单列表`，也可以说「只诊断，不改代码」。

推送、发版、操作生产分别按已有授权执行。

有专门需要时可以点名[规划](skills/0-plan/SKILL.md)、[独立评审](skills/0-review/SKILL.md)或[复盘](skills/0-learn/SKILL.md)。[界面](skills/me-ui/SKILL.md)、[文档](skills/me-docs/SKILL.md)、[工具和部署](skills/me-tools/SKILL.md)存放个人做法，按任务查阅。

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

[总验收](scripts/verify.py)运行 Ruff 和全模块单测，包含技能结构与链接检查。业务项目另见[验收约定](skills/me-tools/references/verify.md)。本机 `dev` 工具由 `D:\code\envs` 独立维护。

**预览不会写入，去掉 `--check` 会改变本机安装。** [分发脚本](scripts/deploy.py)预览返回 0 表示一致，1 可能是待同步、冲突或错误。先处理冲突或错误。获准同步后沿用同一完整哈希和范围，只移除 `--check`，写入后再预览。

写入必须指定可信提交的完整哈希。脚本在仓外临时副本运行该提交的总验收，再一次性预检所选技能和全局文件。验收失败或预检发现冲突时不写入目标。写入期间发生并发修改或系统错误可能导致部分更新，请按原范围重新预览。临时副本只隔离文件，不能用于执行不可信代码。

- `--target <已有临时技能目录>` 仅处理指定目录。普通分发面向 cc-switch、Codex 和 Antigravity 的现有技能根，保留已有共享关系。Codex 与 cc-switch 都可用时，Codex 缺少技能且没有独立同步基线才新建指向 cc-switch 同名技能的目录链接。保留已有独立副本。
- 只同步[清单](skills/0-learn/scripts/skill_catalog.py)内技能，`--skill` 可重复。跨技能引用联合预览。个人技能及退役的旧目录不会自动删除。
- `--global-item roles` 选择 Codex 角色，[调查](agents/explorer.toml)和[实施](agents/worker.toml)为 Low，[独评](agents/reviewer.toml)为 High，未固定模型。只读是行为约定。[系统级只读示例](skills/0-review/references/git-scope.md#windows-只读隔离)。
- 本机用 `--global-item project-guide` 将[一行指引](global/project-guide.md)写入 Codex 的 `~\.codex\AGENTS.md` 和 Antigravity 的 `~\.gemini\config\AGENTS.md`，仅适用于空白或缺失的文件。它让 Agent 在 `D:\project` 下先读 `D:\project\AGENTS.md`，具体约定只维护一份。
- 常规同步保留一行指引和主动留空的文件，只更新已启用的[完整全局约定](global/AGENTS.md)。`--global-item agents-md` 也可创建缺失文件。两种模式不能同时指定。指引不登记完整规则基线。本仓不接管客户端命令策略、钩子和个人设置。
- 同步基线在目标旁的 `.<名称>.sync.sha256`。首次缺基线且本机已有差异时，可用 `--base <上次验收的完整提交>` 核对。
- 官方 shadcn 和 ui-sdk 由 skills CLI 独立管理，更新用 `npx skills@latest update -g ui-sdk shadcn`。全局 CLI 用 `npm install -g shadcn@latest` 安装，运行 `shadcn --version` 核对。

</details>

<details>
<summary>排查技能没有生效或行为退步</summary>

Codex 使用 `$技能名`，Antigravity 使用 `/技能名`。工作流技能只在点名时使用，me 系列可按需加载。Codex CLI 可用 `codex debug prompt-input --disable omit_skill_descriptions` 对照默认输入，注意不要公开完整上下文。能看到描述仅证明可发现。按[触发示例](evals/triggers.md)核实新会话实际加载路径、产物和未授权副作用。

[回放评分](evals/run_replay.py)只检查外部证据。`python -B evals/run_replay.py --scope sdd --dry-run` 仅核对清单。可按 `implementation`、`optimization` 或技能名筛选。模型、客户端或工作流有重大变化时，固定任务与环境，在隔离副本复测相关场景。日常小改复用仍有效的证据。单测验证程序能否判错，模型表现看实际产物和操作记录。

证据 JSON 包含完整提交 `revision`、清单摘要 `suite`、环境 `profile` 和按用例 ID 索引的 `observations`。每条附实际来源 `source` 与观测值 `values`，缺证据单列。

```powershell
python -B evals/run_replay.py --repo <候选仓库> --evidence <候选证据> --baseline-repo <基线仓库> --baseline-evidence <基线证据>
```

</details>

[维护约定](AGENTS.md) · [MIT License](LICENSE)
