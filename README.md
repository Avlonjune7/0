# 0 · 个人 Agent 工作台

## 日常使用

六个个人技能中，只有 [me-docs](skills/me-docs/SKILL.md) 会自动选用。它负责具体项目的选型、建档、交接和文档同步。日常开发沿用项目里的约定和验收入口，换到没装个人技能的电脑也能接手。

| 想做什么 | Codex | Antigravity | 会得到什么 |
| --- | --- | --- | --- |
| [界面设计与验收](skills/me-ui/SKILL.md) | `$me-ui` | `/me-ui` | 按指定蓝本或项目规范设计界面，核对公共组件和实际交互 |
| [本机工具与交付](skills/me-tools/SKILL.md) | `$me-tools` | `/me-tools` | 用本机 `dev` 隔离验收、排查构建问题，核对发版与部署 |
| [独立评审](skills/0-review/SKILL.md) | `$0-review` | `/0-review` | 独立评审员只读核查代码、测试和说明，给出问题位置、影响和证据 |
| [优化](skills/0-optimize/SKILL.md) | `$0-optimize` | `/0-optimize` | 优化源码和文档，整理目录、查找反复堆积的原因并复测。只想看建议就加「只诊断」 |
| [复盘](skills/0-learn/SKILL.md) | `$0-learn` | `/0-learn` | 找出返工和等待的原因，默认只给建议。可以一并指定要写入的改进 |

评审和优化默认按[项目范围](skills/me-tools/references/git-scope.md)逐模块处理，也可以直接在命令后写范围。无 Git 时按项目清单和入口核查，跳过占用统计与回收。**需要独立评审时，优先用表里的命令。** 只说「帮我评审」会走普通评审。评审员按任务约定只读。需要文件系统强制隔离时用[只读会话](skills/0-review/references/git-scope.md#windows-mxc-强制只读)。

新建 Go + Web 项目时，`go.mod` 放仓根，前端放 `web/`，按需建目录。日常开发只回收本次临时资源。

**每次优化都会整理当前项目。** 例如 `$0-optimize 只诊断 web/` 会只读检查该目录。优化时还会统计 Git 忽略的产物，修正有依据的冗余路径和生成脚本，比较复跑后的占用与重建成本。[回收工具](skills/me-tools/references/space.md)目前只处理能从保留原包重建、已结束且无占用的隔离 ZIP 演练副本。来源不明的旧文件、有效缓存、嵌入资源、发版证据和备份保留。保护范围限于该工具，不限制客户端的其他文件操作。

做界面时，说清谁要完成什么操作即可。想用[设计参考库](skills/me-ui/catalog.md)时点名，例如「`$me-ui` 只借圣杯布局，沿用本站配色」。原型优先验证关键交互，已有项目沿用原技术栈和公共组件。前后台的设计不同，可各自维护 `DESIGN.md`。

### 什么时候会动手

| 你说 | Agent 做到哪一步 |
| --- | --- |
| 查一下列表为什么慢 | 只查原因，给出证据 |
| 给个方案 | 在会话里写方案。即使你回复「批准」，也会等你明确说实施 |
| 按方案把列表加速 | 修改、验收、同条件对比。通过后只提交本次改动到当前本地分支 |
| 改完先别提交 | 修改并验收，保留在工作区 |

说清目标和范围后，Agent 会自行选技术方案、补齐必要依赖、排障和验收。已有授权不重复问。涉及业务取舍且查不到依据，或缺少必要授权时，只暂停受影响的部分。

默认保留原有暂存和其他修改，无法安全分离时不提交。切分支、合并、跨仓修改和推送按委托范围执行。生产操作、真实付款、删除重要数据、强推和外发敏感信息等需要明确授权。

**在本仓说「更新 GitHub」或「发布」**，默认验收后提交、推送 `main`，并同步本机受影响的内容。需要标签、GitHub Release 或发行包时另说。

### 新模型发布后

在本仓新开会话，直接发这段。

> 按本仓 AGENTS.md 的跨模型复核约定，从零审视整个系统。先只读，判断能否封版。只有高收益改进才给方案，等我明确委托再实施。

## 验收与提交保护

项目验收按项目自己的要求执行。[文档、界面、源码和 ZIP 扫描](skills/me-tools/references/delivery.md)只报告问题。

**Git 保护只检查提交中的文件路径。** 它拦截私有路径的新增和修改，包括 `ssh.md.bak`、`.docker/config.json` 等，允许删除。普通源码里误写的凭据不会被识别。无 Git 项目用[专项扫描](skills/me-tools/references/delivery.md#独立扫描)的 `--file` 逐个指定文件。

<details>
<summary>启用或检查 Git 提交保护</summary>

需要 Git 2.56+。先同步技能，再从仓库根目录预览、安装并检查。

```powershell
python -B scripts/delivery_hooks.py
python -B scripts/delivery_hooks.py --install
python -B scripts/delivery_hooks.py --check
```

安装会清理本工具原样登记的旧客户端钩子，保留个人配置。日常同步不改钩子。撤销 Git 保护用 `--remove`。

</details>

## 安装与维护

Codex 和 Antigravity 共用 `$HOME\.agents\skills`，无需 CC Switch。修改六个技能时只改仓库的 `skills/`。以下命令在仓库根目录用 PowerShell 7 执行。

<details>
<summary>从已验收的提交同步到本机</summary>

默认同步六个技能、Codex 的 [Explorer](agents/explorer.toml)、[Worker](agents/worker.toml)、[Reviewer](agents/reviewer.toml) 和已启用的[全局指引](global/AGENTS.md)。其他技能不受影响。

先预览。退出码 `0` 表示已一致。`1` 时查看差异，出现冲突或错误先排障。无冲突的预览会输出 `Snapshot` 和 64 位编号。

```powershell
$revision = git rev-parse --verify HEAD
if ($LASTEXITCODE -eq 0) { python -B scripts/deploy.py --revision "$revision" --check --verbose }
```

只有预期差异且无冲突时，在同一窗口沿用该提交号和范围，输入刚预览的编号。源码版本、范围或目标文件变化时重新预览。

```powershell
$snapshot = Read-Host '输入 Snapshot 编号'
python -B scripts/deploy.py --revision "$revision" --snapshot "$snapshot"
```

[分发脚本](scripts/deploy.py)先隔离验收该提交，再复查目标、备份、写入并回读。有改动时会输出 `Backup` 编号。备份在 `~/.local/share/agent-workstation/0/deploy/`，包含改动前的文件内容，未加密，请仅在本机保管。写入中断时可按下方步骤回退。

- 只同步技能用 `--skills-only`。只选部分技能用 `--skill 技能名`，有关联时可重复指定。预览和写入使用相同范围。
- 发现同名冲突，先检查 `~/.codex/skills` 和 `~/.gemini/config/skills`。核对归属、备份本地差异后再处理旧副本或链接。

</details>

<details>
<summary>回退一次本机同步</summary>

使用当次完整提交号、原范围选项和 `Backup` 编号。以下示例沿用上面的默认范围。先检查，核对清单后再执行。检测到安装后编辑时保留现场。

```powershell
$backup = Read-Host '输入 Backup 编号'
python -B scripts/deploy.py --revision "$revision" --rollback "$backup" --check
```

预检退出码为 `0` 且恢复范围正确时执行。

```powershell
python -B scripts/deploy.py --revision "$revision" --rollback "$backup"
```

</details>

<details>
<summary>检查安装、跑总验收或排查技能没生效</summary>

| 需要确认 | 命令 |
| --- | --- |
| 本机安装、链接和 Git 保护是否正常 | `python -B scripts/health.py` |
| 同时隔离验收当前提交，失败时复测 | `python -B scripts/health.py --recheck` |
| 验收当前工作区，含未提交改动 | `python -B scripts/verify.py` |

[巡检](scripts/health.py)正常时静默，不改配置、不调用模型。`--verify` 只加跑一次当前提交的隔离验收。`--recheck` 即使复测通过也保留首次失败记录。

文件一致只能证明安装成功。怀疑技能没生效时，新开会话，按[行为样例](evals/triggers.md#行为样例)核对实际加载路径和任务结果。[按需实测](evals/triggers.md#按需实测)会消耗模型额度。

</details>

<details>
<summary>本机依赖和独立维护的工具</summary>

[总验收](scripts/verify.py)使用 Python 3.15 和 uv，包含 Ruff、单测和[技能审计](scripts/audit_skills.py)。组件和设计规范测试还需 PATH 中的 `ast-grep` 和 `designmd`。本机 `dev` 由 `D:\code\envs` 独立维护。

官方 `shadcn`、`ui-sdk` 技能与 CLI 单独更新。

```powershell
npx skills@latest update -g ui-sdk shadcn
npm install -g shadcn@latest '@google/design.md@latest'
```

</details>

[项目维护约定](AGENTS.md) · [盲测与消融](evals/triggers.md#盲测与消融) · [MIT License](LICENSE)
