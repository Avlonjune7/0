# 0 · 个人 Agent 工作台

直接说目标。日常由[全局指引](global/AGENTS.md)提供个人偏好、授权边界和交付要求。Codex 和 Antigravity 共用 `~/.agents/skills`，按需加载六个技能。

## 日常使用

下表按已加载全局指引的日常环境说明。维护期间临时停用时，涉及开工或提交可直接写明「仅规划，批准后等我说实施」或「验收通过后只提交本次改动」。

| 你说 | 行为 |
| --- | --- |
| 聊聊退款重复提交怎么办 | 讨论方案与影响，不写文件 |
| 把刚才的规则写成方案 | 在会话中给出含验收条件的草案，要求保存时才写文件 |
| 按已批方案修好并验重复提交 | 验收通过后自动把本次改动提交到当前本地分支，报告提交号和剩余改动。切换或合并分支、推送和发版需明确授权 |
| 改完先别提交 | 完成修改和验收，保留在工作区 |
| 查列表为什么慢 / 把列表加速 | 只定位报告证据 / 实施并同条件对比耗时与结果 |
| 只发 `$0-optimize` | 按[默认 Git 范围](skills/me-tools/references/git-scope.md)逐模块优化业务和配套文档，处理低风险问题并复测，报告覆盖与缺口 |
| `$0-review` | 按同一范围独立只读评审，逐模块核对实现、测试和说明。普通评审不委派。要独评时优先点名技能，单说「请独立评审」不保证客户端会启动评审员 |
| `$0-optimize` 只诊断导出性能 | 只查导出链路，不改文件。只有明确指定 `main` 或远端基线时才对照相应版本或另开工作树 |
| 把工具的更新命令改成 `update` | 一起验证新命令并更新 README 的示例，不另写更新手册 |
| 只借鉴仪表盘的窄屏布局 | 只查相关布局段落，沿用项目的主题和组件 |
| 给后台接入模板，统一筛选和分页 | 先复用或补齐公共控件，分别验收技术底座、实际组件调用和交互行为 |
| 按 README 跑项目现有的隔离测试和性能基准 | 脚本能满足需求就直接跑。需要另做隔离或测进程峰值时再查 `me-tools`，读说明找命令无需加载 `me-docs` |
| [`$0-learn`](skills/0-learn/SKILL.md) 复盘刚才的交付 | 找等待、返工与硬约束机会，确认后写入 |

独立工作按需批量执行或分给子代理。独评始终需要独立评审员，主会话核对跨模块影响和实查依据。

技能的适用和跳过条件见各自 `SKILL.md` 的 `description`。手动调用时按[结果清单](skills/me-tools/references/results.md)汇报，多个技能联用只看一份。自动选用不额外展开。

- **规划与持续执行**。有取舍时在 Codex 用 `@Plan`。需持续追踪时用 `/goal 按已确认计划实施，完成全部必验并本地交付`。推送和发版须明确授权。
- **显式工作流**（Codex `$技能名`，Antigravity `/技能名`）：[`$0-optimize`](skills/0-optimize/SKILL.md)（结构、性能与可靠性优化）、[`$0-review`](skills/0-review/SKILL.md)（独立只读评审）、[`$0-learn`](skills/0-learn/SKILL.md)（会话复盘与沉淀）。
- **按需专项技能**。[`me-docs`](skills/me-docs/SKILL.md)（建档、交接、规格与文档同步）、[`me-ui`](skills/me-ui/SKILL.md)（界面、UX、`DESIGN.md`、`shadcn/ui` 与 `ui-sdk`）、[`me-tools`](skills/me-tools/SKILL.md)（Windows 本机与 WSL 2 验收、Git、构建打包、资源测量与 Debian 私有服务部署）。

## 验收与提交保护

日常直接说目标，Agent 按项目要求验收。有需要时自行选择[文档、界面、源码或 ZIP 检查](skills/me-tools/references/delivery.md)。扫描只报告发现，不登记任务，不拦截提交。提交时保留原有暂存状态，同一文件内的改动无法安全分离时不提交。

本工具唯一的自动拦截是 Git 提交时拒绝新增或修改私有路径，允许删除。它只查路径，无法识别普通源码里的凭据。Git 2.56+ 先分发技能，再用[管理脚本](scripts/delivery_hooks.py)启用。安装会移除本工具原样登记的旧客户端钩子，保留个人配置。

```powershell
python -B scripts/delivery_hooks.py
python -B scripts/delivery_hooks.py --install
python -B scripts/delivery_hooks.py --check
```

`--check` 核对配置。撤销全局 Git 保护用 `--remove`。日常技能分发不改钩子配置。旧版若用 `enable` 安装了项目级验收策略，升级前用旧版 `disable` 撤销，并把必验项留在项目自身的验收入口。新版不再执行旧策略。

## 安装与维护

<details>
<summary>安装、验收与同步（Windows / PowerShell 7 / Python 3.15 / uv / ast-grep）</summary>

首次安装先克隆仓库。

```powershell
git clone https://github.com/Avlonjune7/0.git
Set-Location 0
```

更新时在干净的本地 `main` 分支运行以下命令。无法快进时先核对分支差异。

```powershell
git pull --ff-only origin main
```

首次安装和更新都从仓库根目录确认已验收的版本并预览。缺少验收证据时，先在对应的干净工作区运行 `python -B scripts/verify.py`。写入命令自带该提交的隔离总验收，通过后可复用同环境、同覆盖的结果。

```powershell
$revision = git rev-parse --verify HEAD
if ($LASTEXITCODE -eq 0) { python -B scripts/deploy.py --revision "$revision" --check --verbose }
```

- [总验收](scripts/verify.py) 包含 Ruff 无缓存静态检查、全模块单测和[技能审计](scripts/audit_skills.py)。[组件规则测试](skills/me-ui/references/components.md#tsx-检查示例)和设计规范测试需要 PATH 中可用的 `ast-grep` 和 `designmd`。本机 `dev` 由 `D:\code\envs` 独立维护。
- [分发脚本](scripts/deploy.py) 的 `--check` 仅预览（0 一致，1 待同步、冲突或错误）。核对差异无冲突且获准后，沿用同一完整哈希和范围去掉 `--check`。脚本先在临时检出目录运行该提交的总验收，通过后复查目标、写入并自动回读。只在本次命令内复用提交快照。遇到失败先看实际差异，已写入的内容不会自动回滚。
- 仓库 `skills/` 是六个技能的源。默认只安装到 `$HOME\.agents\skills`，两端直接发现，无需 CC Switch 或客户端目录链接。其他技能独立管理。目录缺失时自动创建，已有同名文件冲突时先核对归属。
- 分发范围还包括 Codex 角色（[Explorer](agents/explorer.toml)、[Worker](agents/worker.toml)、[Reviewer](agents/reviewer.toml)）和已启用的[全局指引](global/AGENTS.md)。默认跳过缺失或留空的全局文件，维护结束后由用户重新启用。完整参数见 `python -B scripts/deploy.py --help`。
- 需要核对多端技能结构、策略与链接时，运行 `python -B scripts/audit_skills.py --skills-root A --skills-root B`，用实际技能目录替换 A、B，可继续追加。各端分别核对映射，共用的物理目录只审一次。目录一致性与技能审计均不能证明客户端已加载新版本。
- 默认分发发现 `~/.codex/skills` 或 `~/.gemini/config/skills` 仍有[清单](scripts/skill_catalog.py)内同名项会停止。迁移先核实本地差异，备份并停用原分发来源。用 `--target "$HOME\.agents\skills"` 预览和安装到已建的共享目录，切换并核实 Git 保护后再移走旧副本或链接。保留其他技能。局部分发也检查双向引用，需联合更新时用多个 `--skill` 重新预览。
- 官方 `shadcn`、`ui-sdk` 技能独立管理（`npx skills@latest update -g ui-sdk shadcn`）；CLI 独立安装（PowerShell 用 `designmd` 调用 [Google DESIGN.md](https://github.com/google-labs-code/design.md)）：

```powershell
npm install -g shadcn@latest '@google/design.md@latest'
shadcn --version
designmd --version
```

</details>

<details>
<summary>重新启用两端全局 AGENTS.md</summary>

确认恢复日常指引时，在仓库根目录预览。只选 Codex 和 Antigravity 的全局文件，不动技能和角色。

```powershell
$revision = git rev-parse --verify HEAD
if ($LASTEXITCODE -eq 0) { python -B scripts/deploy.py --revision "$revision" --enable-global --check --verbose }
```

预览仅列出预期的待恢复文件且无冲突后，沿用同一完整提交号写入。脚本保留未受管的非空个人改动。重新开启会话核实加载来源。

```powershell
python -B scripts/deploy.py --revision "$revision" --enable-global
```

</details>

<details>
<summary>只读巡检与行为评测</summary>

[巡检](scripts/health.py)默认核对工作树技能和链接、已启用的本机安装与当前提交的一致性、Git 提交保护及旧钩子残留。正常静默，异常给复查入口并返回非零。

```powershell
python -B scripts/health.py
python -B scripts/health.py --recheck
```

`--verify` 另在临时目录验收当前提交，不含未提交改动。`--recheck` 包含这次验收，仅失败时复测同一提交，仍报告首次失败。可供已有定时任务调用，按退出码通知。巡检不改配置、不分发、不调用模型。行为和性能退化按[历史对照](evals/triggers.md#历史对照)检查。

用 Codex CLI 或 Antigravity [按需实测](evals/triggers.md#按需实测)或按[行为样例](evals/triggers.md#行为样例)在干净会话核实加载路径、产物与未授权副作用。[静态审计](scripts/audit_skills.py)只检查结构、策略和链接。比较提示词时按[盲测与消融](evals/triggers.md#盲测与消融)隔离版本、隐藏答案并复测。

</details>

[维护约定](AGENTS.md) · [MIT License](LICENSE)
