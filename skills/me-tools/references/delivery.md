# 交付门禁

[统一入口](../scripts/judge.py)在已接入的 Git 工作树生效。[裁判](../scripts/delivery/evaluation.py)按项目预设命令和现场证据判定，[门禁](../scripts/delivery/gate.py)执行裁决。通过不授予写入、推送或发布权限。

## 执行

在 Git 工作树中使用已分发的 `me-tools/scripts/judge.py`（下称 `$judge`）。受门禁约束的任务须在改动前完成登记，交付时须有当前现场的有效 PASS。未见登记提示先查 `status`。

- **全局按需模式**只约束有活动任务的工作树。客户端识别显式调用及可观察的技能读取，自动登记后核对任务范围和限制。
- **固定项目策略**优先，普通实施也要用 `begin` 登记。未接入时按项目实测，不得声称门禁已通过。

- 自动任务从已跟踪的基线[识别入口](../scripts/delivery/discovery.py)。优先 `scripts/verify.py`、`verify.py`、Make 的 `verify`，否则组合 Rust、Go 和 Node.js 的必验，再回退到 Make 的 `check` 或 `test`、pytest。另识别浏览器与基准入口。用 `status` 核对命令、工具和授权。钩子不执行项目命令。
- 缺少入口时用 `begin --verify` 补真实必验，界面用 `--browser`，优化用 `--benchmark`。各命令传 JSON 参数数组，锁定后不可替换。验收入口或相关清单改变需复核。
- `begin` 可追加技能或补齐限制。指定文件或目录时用 `--scope` 锁定写入范围（仓库相对路径，可重复，不缩小扫描范围），只诊断用 `--readonly`，禁止提交用 `--no-commit`。已配置基准的优化实施在改动前跑 `baseline`。

```powershell
$judge = Join-Path $HOME '.codex/skills/me-tools/scripts/judge.py'
python -B $judge begin 0-optimize --benchmark '["python","-B","bench.py"]'
python -B $judge baseline
```

按登记提示或 `status` 的 `next` 操作。提交前仅暂存本次改动，新文件须纳入索引。只读任务不暂存、不跑预设项目命令。自动只读任务无需外部工具或独评回传时，登记即做静态检查，收尾复核现场。其余任务须能写入门禁状态目录，受限时报告缺口，不扩大权限。`check` 先预检，通过后执行必验。可单独 `scan` 预检，`READY` 仅表示可继续 `check`。

```powershell
python -B $judge check
python -B $judge status
```

同一任务追加技能后重做静态检查。现场、策略、裁判、基准和受检包一致时，`check` 复用已通过的同一命令，记录 `reused`。优化前基准独立执行。运行环境或外部依赖变化时用 `check --fresh` 重跑。

| 结果 | 处理 |
| --- | --- |
| PASS · 0 | 允许在授权内交付。Git 提交和客户端收尾复查必验命令、退出码与现场，内容、索引、分支、验收入口或受检包变化后重新验收 |
| FAIL / PENDING · 1 | 按缺口继续处理。追加技能登记失败或重跑验收时旧结果立即失效。受阻用「【未交付】」开头说明原因 |
| REVIEW · 2 | AI 逐项核实，直接修复授权内的问题。保留项用 `keep` 记录依据，再跑 `check`。只有重大取舍或缺失授权才问用户 |

六项技能共用 `keep`。在原会话按最新 `review` 编号分组，同一行的依据须适用于每一项。用实际编号和证据替换示例，不把扫描结果直接全部批准。客户端未提供会话标识时，沿用登记提示中的 `--context` 参数。

```powershell
@'
编号甲,编号乙 两处分别覆盖退款和撤单，合并会丢失各自的状态断言
编号丙 迁移已发布，存量安装仍需按原顺序升级
'@ | python -B $judge keep
```

重复、过期或无依据的编号整批拒绝。仍有遗漏时返回 `REVIEW`，全部记录后为 `PENDING`。关联文件变化需重审，无明确文件的决定绑定整个快照。保留决定不能豁免 `FAIL`、替代必验或扩大授权。

## 六项判据

| 技能 | 程序核对 | 仍需判断 |
| --- | --- | --- |
| 0-optimize | 核对规模、分支、重复、迭代器消费、测试、文档与基准。实施时新增 Python 不可达语句、测试有效断言清零等明确退化判 FAIL。存量重复也需复核 | 测试迁移、部分断言减少、相似内容是否同责、业务等价与性能收益 |
| 0-review | 只读快照与 Codex reviewer 结束事件。回报需有覆盖各顶层目录和根文件组的实际相对路径。明确「只审已暂存」时取暂存范围 | 引用路径不能证明读懂实现。无独评事件时只能报告缺口 |
| 0-learn | 只读期拦截受支持的编辑工具与提交，复查索引与工作树快照 | 因果归属、收益和授权。获批后结束复盘再进入实施 |
| me-docs | [本地链接与锚点](../../me-docs/scripts/check_links.py)、失效参数、文档删除或清空、新增相似段落和重复命令。存量重复仅提示，me-ui 设计蓝本免重复比对 | 近似扫描可能漏报。核对历史示例、独有信息、默认值与规格 |
| me-ui | [TSX 规则](../../me-ui/assets/business-controls.yaml)逐文件覆盖，已有公共控件的业务违规阻断。根 DESIGN.md 校验 lint 和 Token，界面实施实跑配置的浏览器命令 | 组件适用性、视觉与流程质量，浏览器命令本身是否覆盖目标场景 |
| me-tools | 预设验收命令真实退出码、已配置 ZIP 的路径、私有条目、CRC 和验后摘要 | 包内业务入口、部署授权和真实环境 |

快照对未忽略、非私有的未跟踪源码、文档和常用配置计算内容摘要并纳入扫描，其他未跟踪文件仅比较元数据。未跟踪文件不能充当自动验收入口、固定文本断言或独评覆盖证据，扫描也不授予修改或提交权限。

## 固定项目策略与撤销

需要每次提交都强制验收时，另在明确授权的可信项目操作。先检查现有 Git 和客户端 hooks，保留原配置。示例在目标仓库固定必验命令，按项目替换 JSON 参数数组。可选的 `--benchmark`、`--browser` 同格式。命令从 Git 根目录直接启动，不经 shell，不把凭据写入参数。

项目实施必验可重复指定 `--archive dist/app.zip`、`--expect README.md 'tool export'`、`--forbid README.md 'tool legacy'`。文本断言仅查已跟踪文件的原文，文件缺失或为空也失败。只固定已经确认且稳定的事实。

```powershell
$judge = Join-Path $HOME '.codex/skills/me-tools/scripts/judge.py'
python -B $judge enable --verify '["python","-B","scripts/verify.py"]'
```

- `enable` 为当前普通仓库安装 [prepare-commit-msg](https://git-scm.com/docs/githooks#_prepare_commit_msg)。**该仓库所有常规提交**都要有有效任务，包括手动提交和 `--no-verify`。遇已有同名钩子、自定义 hooks 路径或共享工作树停止。旧暂存或混合归属无法分离时保留现场，不自动挪动改动。
- 两端全局配置由 0 仓库 `scripts/delivery_hooks.py` 单独管理。CC Switch 共享技能。已有个人钩子保留，不检测 Git 命令文本。
- 状态在 `~/.local/state/0-delivery`，每个工作树一个任务，客户端由 Stop 复查通过后关闭。自动任务由用户在原会话单独发送「取消门禁任务」放弃。原会话无法恢复时，核实归属后发送「取消门禁任务 编号」（`status` 的 `task_id`）。取消不签发 PASS。固定模式用 `cancel` 放弃，纯 CLI 用 `finish` 验后关闭，`disable` 只撤销原样安装的项目钩子和策略。
- 只核对可观察的事件与本地快照。Stop 续跑仍失败时报告未交付，保留提交限制。非 Git、客户端未信任或超时、不可见的技能注入、忽略文件、私有内容、仓外副作用、同权限改写或绕过 Git 均有盲区。
