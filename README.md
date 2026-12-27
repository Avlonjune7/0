# 0 · 个人 Agent 工作台

直接说目标。Agent 先从上下文和项目里查清事实，沿用已有决定，自己处理可逆细节。仍有影响结果的取舍或缺少授权时，再集中确认。

## 日常使用

| 你说 | 行为 |
| --- | --- |
| 聊聊退款重复提交怎么办 | 讨论方案与影响，不写文件 |
| 把刚才的规则写成方案 | 在会话中给出含验收条件的草案，要求保存时才写文件 |
| 按已批方案修好并验重复提交 | 验收通过后自动把本次改动提交到当前本地分支，报告提交号和剩余改动。切换或合并分支、推送和发版需明确授权 |
| 改完先别提交 | 完成修改和验收，保留在工作区 |
| 查列表为什么慢 / 把列表加速 | 只定位报告证据 / 实施并同条件对比耗时与结果 |
| 只发 `$0-optimize` | 按[默认 Git 范围](skills/me-tools/references/git-scope.md)逐模块优化业务和配套文档，处理低风险问题并复测，报告覆盖与缺口 |
| 只发 `$0-review` 或说「请独立评审这个项目」 | 按同一范围独立只读评审，逐模块核对实现、测试和说明。只说「帮我做个代码评审」走普通评审 |
| `$0-optimize` 只诊断导出性能 | 只查导出链路，不改文件。只有明确指定 `main` 或远端基线时才对照相应版本或另开工作树 |
| 把工具的更新命令改成 `update` | 一起验证新命令并更新 README 的示例，不另写更新手册 |
| 只借鉴仪表盘的窄屏布局 | 只查相关布局段落，沿用项目的主题和组件 |
| 给后台接入模板，统一筛选和分页 | 先复用或补齐公共控件，分别验收技术底座、实际组件调用和交互行为 |
| 按 README 跑项目现有的隔离测试和性能基准 | 脚本能满足需求就直接跑。需要另做隔离或测进程峰值时再查 `me-tools`，读说明找命令无需加载 `me-docs` |
| [`$0-learn`](skills/0-learn/SKILL.md) 复盘刚才的交付 | 找等待、返工与硬约束机会，确认后写入 |

独立工作按需批量执行或分给子代理。独评始终需要独立评审员，主会话核对跨模块影响和实查依据。当前 Antigravity 钩子无法回传独评事件，需门禁确认的独评请用 Codex。

[全局约定](global/AGENTS.md)保留个人偏好、授权边界和技能索引。各专项的适用和跳过条件见对应 `SKILL.md` 的 `description`。手动调用时按[结果清单](skills/me-tools/references/results.md)汇报，多个技能联用只看一份。自动选用不额外展开。

- **规划与持续执行**：有取舍时在 Codex 用 `@Plan`（默认批量提问，批准不自动开工）；需持续追踪时用 `/goal 按已确认计划实施，完成全部必验并本地交付`（推送/发版须明确写入授权）。无原生能力的客户端按[全局约定](global/AGENTS.md)执行。
- **显式工作流**（Codex `$技能名`，Antigravity `/技能名`）：[`$0-optimize`](skills/0-optimize/SKILL.md)（结构、性能与可靠性优化）、[`$0-review`](skills/0-review/SKILL.md)（独立只读评审）、[`$0-learn`](skills/0-learn/SKILL.md)（会话复盘与沉淀）。
- **按需专项技能**：[`me-docs`](skills/me-docs/SKILL.md)（建档、交接、规格与文档同步）、[`me-ui`](skills/me-ui/SKILL.md)（界面、UX、`DESIGN.md`、`shadcn/ui` 与 `ui-sdk`）、[`me-tools`](skills/me-tools/SKILL.md)（Windows 本机与 WSL2 验收、Git、构建打包、资源测量与 Debian 私有服务部署）。

## 代码裁判与交付门禁

六个受管技能各自说明目标、思路和判断原则。[代码裁判](skills/me-tools/scripts/delivery/evaluation.py)扫描实际文件、测量并验证结果。[交付门禁](skills/me-tools/references/delivery.md)依据裁决和当前现场决定能否提交或收尾。

接入后，Git 工作树中的显式调用及可识别的已安装 `me-*` 入口读取会自动登记。查看仓库中的技能源码、单纯读取手动工作流不会启动任务。追加技能复查规则，现场和策略不变的同一命令只跑一次。[跨轮交付](skills/me-tools/references/delivery.md#跨轮交付)重新验收。没有活动任务时普通提交照常进行，固定项目仍要求每次提交通过验收。

普通文档任务只提示存量重复，`0-optimize` 要求复核。六个技能遇到 `REVIEW` 都由 AI 逐项判断、修复或记录保留依据。你只需决定重大取舍和授权，无需复制编号。遗漏、过期或硬性失败仍会阻止交付。

**本机接入**。先按下方说明分发技能。使用 Git 2.56+，在本仓运行[钩子管理脚本](scripts/delivery_hooks.py)，先预览，再安装并复查。

```powershell
python -B scripts/delivery_hooks.py
python -B scripts/delivery_hooks.py --install
python -B scripts/delivery_hooks.py --check
```

[Codex](https://developers.openai.com/codex/hooks/) 需在新会话用 `/hooks` 核对并信任新增定义。[Antigravity](https://antigravity.google/docs/hooks/) 使用自己的原生配置。`--check` 只核对配置。用隔离 Git 项目验证漏验续跑和拒绝提交。撤销用 `python -B scripts/delivery_hooks.py --remove`，先结束活动任务。日常技能分发不改钩子配置。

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

- [总验收](scripts/verify.py) 包含 Ruff 无缓存静态检查、全模块单测和[技能审计](scripts/audit_skills.py)。[组件规则测试](skills/me-ui/references/components.md#tsx-检查示例)和设计规范门禁测试需要 PATH 中可用的 `ast-grep` 和 `designmd`。本机 `dev` 由 `D:\code\envs` 独立维护。
- [分发脚本](scripts/deploy.py) 的 `--check` 仅预览（0 一致，1 待同步、冲突或错误）。核对差异无冲突且获准后，沿用同一完整哈希和范围去掉 `--check`。脚本先在临时检出目录运行该提交的总验收，通过后复查目标、写入并自动回读。只在本次命令内复用提交快照。遇到失败先看实际差异，已写入的内容不会自动回滚。
- 分发只管[清单](scripts/skill_catalog.py)内技能与已启用的[全局约定](global/AGENTS.md) / Codex 角色（[Explorer](agents/explorer.toml)、[Worker](agents/worker.toml)、[Reviewer](agents/reviewer.toml)），不删个人技能，不接管客户端设置。完整参数见 `python -B scripts/deploy.py --help`。
- 需要核对多端技能结构、策略与链接时，运行 `python -B scripts/audit_skills.py --skills-root A --skills-root B`，用实际技能目录替换 A、B，可继续追加。各端分别核对映射，共用的物理目录只审一次。目录一致性与技能审计均不能证明客户端已加载新版本。
- 同一端的受管技能须位于同一物理根目录。Codex 沿用已有独立副本或共享布局，混用会阻止分发。局部分发也检查双向引用，需联合更新时用多个 `--skill` 重新预览。
- 官方 `shadcn`、`ui-sdk` 技能独立管理（`npx skills@latest update -g ui-sdk shadcn`）；CLI 独立安装（PowerShell 用 `designmd` 调用 [Google DESIGN.md](https://github.com/google-labs-code/design.md)）：

```powershell
npm install -g shadcn@latest '@google/design.md@latest'
shadcn --version
designmd --version
```

</details>

<details>
<summary>触发与行为排查</summary>

用 Codex CLI [按需实测](evals/triggers.md#按需实测)或按[行为样例](evals/triggers.md#行为样例)在干净会话核实加载路径、产物与未授权副作用。[静态审计](scripts/audit_skills.py)只检查结构、策略和链接。比较提示词时按[盲测与消融](evals/triggers.md#盲测与消融)隔离版本、隐藏答案并复测。

</details>

[维护约定](AGENTS.md) · [MIT License](LICENSE)
