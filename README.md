# 0 · 个人 SDD Agent 系统

把同一套开发规则和技能同步到本机 AI 客户端，用已批准的规格（Spec）定义预期，用验收条件（AC）核对交付。

[快速安装](#快速安装) · [日常工作流](#日常工作流) · [技能导航](#技能导航) · [验收](#代码裁判) · [命令速查](#命令速查)

<a id="设计哲学"></a>**把简单留给人，把复杂交给程序和 AI。** 明确的小改直接做。复杂任务由你决定范围和取舍，AI 实施、验证并按授权交付，生产更新由你执行。

大批量工作优先交给本机程序。根据实际负载选择[并行、缓存与硬件加速](skills/me-tools/references/windows-and-cli.md#windows-批处理与硬件加速)，以验收结果一致、整体等待缩短且不影响日常操作为目标。

<a id="系统架构"></a>[全局规则](global/AGENTS.md)随客户端分发，[仓库约定](AGENTS.md)只管这里。技能按需读取，能自动判定的要求交给脚本和测试。

<a id="首次安装"></a>
## 快速安装

准备 Git、Python 3.11+ 和至少一个目标技能目录。首次在 PowerShell 中克隆仓库，预览本机差异。

```powershell
git clone https://github.com/Avlonjune7/0.git
Set-Location 0
python -B scripts/deploy.py --check
```

退出码 0 表示一致。返回 1 时加 `--verbose` 区分待同步项和错误，遇到错误先解决。**全量同步会覆盖受管技能、更新全局配置并清理退役目录。** 核对目标并保留本机独有内容后再执行。

```powershell
python -B scripts/deploy.py
python -B scripts/deploy.py --check
```

复查应返回 0，并列出与仓库一致的目标。只改一个技能时，用[限定同步](#命令速查)，无需全量写入。

## 日常工作流

| 任务 | 操作 | 停止位置 |
| --- | --- | --- |
| 讨论想法 | `$0-plan 只聊退款流程的取舍` | 不写文件 |
| 制定方案 | `$0-plan 为退款功能写规格和验收条件` | 草案等你批准，批准后仍不改业务代码 |
| 实施与验证 | `$0-build 按已批准的退款规格实施并验收` | 默认本地交付 |
| 仅推送 | 在开工指令后加「通过后推送 GitHub」 | 核对远端提交，不发版 |
| 交付正式版 | 改为「通过后推送 GitHub 并发布正式版」 | 验证发行包，给出 Release 链接和适用的更新命令 |

私有服务按[部署规范](skills/me-tools/references/server-deploy.md)在隔离环境验证。生产安装、迁移、更新和回滚由你操作。若推送或发版会自动改动生产，操作前停止。**版本已发布不代表生产已更新。**

## 技能导航

Codex 用 `$技能名`，Antigravity 用 `/技能名`。六个 `0-*` 工作流按需点名，三个 `me-*` 技能可自动触发。

| 入口 | 适用场景 |
| --- | --- |
| [0-plan](skills/0-plan/SKILL.md) | 讨论目标，确定规格、边界和验收条件 |
| [0-build](skills/0-build/SKILL.md) | 实施、验收，按授权推送和发版 |
| [0-review](skills/0-review/SKILL.md) | 单独调用默认[全项目收尾评审](skills/0-review/references/project.md)，指定对象或联动时只审对应范围，默认只读 |
| [0-optimize](skills/0-optimize/SKILL.md) | 排查开销、简化架构或[只读扫描工作区](skills/0-optimize/references/workspace.md) |
| [0-handoff](skills/0-handoff/SKILL.md) | 换工具、工作目录或任务分支时交接 |
| [0-learn](skills/0-learn/SKILL.md) | 复盘当前会话或按[项目](skills/0-learn/references/project.md)跨会话复盘，提炼可复用经验 |
| [me-docs](skills/me-docs/SKILL.md) | 轻量接入、漂移核对、深度建档、文档整理。新建或重写首页用[根 README 模板](skills/me-docs/assets/root-readme.md) |
| [me-ui](skills/me-ui/SKILL.md) | 视觉选型、组件与页面验收，按需查品牌和风格参考 |
| [me-tools](skills/me-tools/SKILL.md) | Git 接入、工具排障、构建打包与私有服务发版 |

## 代码裁判

按 AC 对照规格、实际实现、验证结果和相关文档。未实现、未验证、未发布分别标明。README 只介绍对应版本可用的功能，证据留在原记录。

- 先找[项目总验收入口](skills/0-build/references/verify.md)。已有等价检查就复用，缺口用反例复测。同类错误自修两轮仍未通过就暂停。
- 本仓库的[总验收](scripts/verify.py)先运行 Ruff，再用独立进程并行执行回写测试、部署与技能审计测试和其余单测。空测试集、全跳过、缺必验项或任何失败均无法通过。推送不会代跑验收。
- 运行效果单独核实。例如保存设置后重新进入页面，确认值仍在。禁止通过删用例、放宽断言或缩小范围换取通过。

## 安全与授权

- 只暂存授权路径。根 `PRIVATE.md` 或已有 `ssh.md` 留在本机，默认不读、不提交、不打包、不发布。
- [命令策略](rules/default.rules)和 [Git 护栏](hooks/git_guard.py)限制常见高风险操作。Codex Code Mode 仅检查 `exec_command` 的直接 `cmd` 字符串，动态命令可能漏检。
- 角色只读属于行为约定。需要强制隔离时见 [Windows MXC 示例](skills/0-review/references/git-scope.md#windows-只读隔离)。

## 上下文与效率

简单任务由主会话直接处理。大型任务优先启动影响整体交付的关键工作。能独立验收、写入互不重叠且明显省时的任务优先并行。专项调查和实施优先交给 [Explorer](agents/explorer.toml) 和 [Worker](agents/worker.toml)，需要长期独立上下文时使用关联目标项目目录的独立会话。主会话按依赖和资源占用调整并发，负责公共契约、集成和最终验收。

调查只读，委派不扩大授权。改变公共契约、权限或安全边界、持久化数据或并发语义属于 L2。仅 L2 或点名独评时用无历史只读 [Reviewer](agents/reviewer.toml) 评审方案或实现。

## 持续进化

`$0-learn` 默认复盘当前会话全程及可归属的子代理。`$0-learn 复盘整个项目` 或 `$0-learn 复盘最近一周` 按项目跨会话查证。先给报告，值得沉淀时再列提案和交付范围。确认提案中推送 0 的安排后，验收通过即推送 `Avlonjune7/0` 的 `main`。业务仓库默认仅本地修改和验证。本机同步和发版另需明确授权。

<a id="新模型发布后"></a>新模型发布后，固定客户端、模型、起点和任务，只替换待测规则。先比首轮完成、返工和越权，再用[统计脚本](skills/0-learn/scripts/stats.py)比较耗时、非缓存输入和工具次数。

[场景回放](evals/run_replay.py)按实际观察证据判分。[触发评估](evals/triggers.md)只测描述分类，客户端是否加载需另验。`--dry-run` 仅检查清单。

## 安装与维护

[分发脚本](scripts/deploy.py)从仓库同步到本机。[安装脚本](scripts/install.py)保留个人 `config.toml` 和无关钩子。支持范围如下。

| 客户端 | 同步内容 |
| --- | --- |
| Codex | 全局规则、子代理、命令策略、Git 护栏和技能 |
| Antigravity | 全局规则、Git 护栏和技能 |
| Gemini CLI、cc-switch | 仅同步已有技能目录 |

Codex 和 Antigravity 也只向已有技能目录分发。限定技能时每个名称传一次 `--skill`，不改全局配置、不清理退役技能。先预览，再去掉 `--check` 执行，最后按原范围复查。

共享联接只能指向本次选中的同名实体目录。遇到错指、断链或受管技能遗留的 `.bak`、`.tmp` 时先保留现场。同步逐目录替换，已成功的目录不会整批回滚。

技能审计允许退役目录仅残留 Python 字节码缓存。发现源码、未知文件或联接仍会报错。审计不会删文件，全量同步仍会清理客户端的退役目录。

### 命令速查

在仓库根目录执行。总验收需要 [uv](https://docs.astral.sh/uv/)，首次运行会下载 Ruff。

| 目的 | 命令 |
| --- | --- |
| 总验收 | `python -B scripts/verify.py` |
| 只读巡检（状态与同步预览） | `python -B scripts/maintain.py`（可加 `--verify`、`--remote`、`--verbose`） |
| 只预览文档技能 | `python -B scripts/deploy.py --skill me-docs --check --verbose` |
| 只预览技能差异和退役目录 | `python -B scripts/deploy.py --skills-only --check` |
| 只预览全局规则、角色与护栏 | `python -B scripts/deploy.py --global-only --check` |
| 从 cc-switch 预览回写仓库 | `python -B scripts/sync.py --preview` |
| 审计技能 | `python -B skills/0-learn/scripts/audit_skills.py --repo-root .` |
| 校验回放清单 | `python -B evals/run_replay.py --dry-run` |

[回写](scripts/sync.py)从干净的 `main` 开始。预览确认后，`python -B scripts/sync.py` 有变化时只在本地提交。若已获准推送，首次回写就加 `--push`，仅推本次新提交。拉取和推送须使用同一唯一远端地址。远端缺少 `main` 或已有未推提交时停止。

[MIT License](LICENSE)
