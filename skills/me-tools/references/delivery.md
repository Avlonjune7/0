# 交付门禁

[统一入口](../scripts/judge.py)在已接入的 Git 工作树生效。[裁判](../scripts/delivery/evaluation.py)按项目预设命令和现场证据判定，[门禁](../scripts/delivery/gate.py)执行裁决。通过不授予写入、推送或发布权限。

## 执行

下例的 `$judge` 指向已分发的 `me-tools/scripts/judge.py`。在目标仓库运行。客户端自动登记显式调用和可识别的技能读取。未自动登记时，改动前用 `begin` 加入本次技能，可一次列多个，同一任务只增不减。普通实施不带技能名，只诊断加 `--readonly`。指定文件或目录时用 `--scope` 锁定写入范围（仓库相对路径，可重复，不缩小扫描范围）。用户要求不提交时加 `--no-commit`，自动登记后也用 `begin` 补齐限制。

```powershell
python -B $judge begin 0-optimize
python -B $judge baseline
```

按登记提示或 `status` 的 `next` 操作。仅配置了基准的优化实施需要 `baseline`。提交前仅暂存本次改动，新文件须纳入索引。只读任务不暂存、不跑预设项目命令。`check` 先预检，通过后执行必验。可单独 `scan` 预检，`READY` 仅表示可继续 `check`。

```powershell
python -B $judge check
python -B $judge status
```

| 结果 | 处理 |
| --- | --- |
| PASS · 0 | 允许在授权内交付。Git 提交和客户端收尾复查必验命令、退出码与现场，内容、索引、分支、验收入口或受检包变化后重新验收 |
| FAIL / PENDING · 1 | 按缺口继续处理。追加技能登记失败或重跑验收时旧结果立即失效。受阻用「【未交付】」开头说明原因 |
| REVIEW · 2 | 逐项处理。例外由用户在原客户端会话单独发 `确认保留 编号 理由`（多项编号用英文逗号连接），再跑 `check`。关联文件变化后重审，无明确文件的例外绑定整个快照。不能豁免 FAIL |

## 六项判据

| 技能 | 程序核对 | 仍需判断 |
| --- | --- | --- |
| 0-optimize | 基线与终态的规模、分支、重复块、测试断言与跳过标记、Python 循环内消费潜在迭代器的调用减少、下方文档检查与实跑基准 | 相似内容是否同责、死代码、业务等价与性能收益。单次耗时不证明提速 |
| 0-review | 只读快照与 Codex reviewer 结束事件。回报需有覆盖各顶层目录和根文件组的实际相对路径。明确「只审已暂存」时取暂存范围 | 引用路径不能证明读懂实现。无独评事件时只能报告缺口 |
| 0-learn | 只读期拦截受支持的编辑工具与提交，核对索引、已跟踪文件和未忽略的新文件元数据 | 因果归属、收益和授权。获批后结束复盘再进入实施 |
| me-docs | [本地链接与锚点](../../me-docs/scripts/check_links.py)、失效参数、文档删除或清空、原有与新增的相似段落和重复命令 | 近似扫描可能漏报。核对历史示例、独有信息、默认值与规格 |
| me-ui | [TSX 规则](../../me-ui/assets/business-controls.yaml)逐文件覆盖，已有公共控件的业务违规阻断。根 DESIGN.md 校验 lint 和 Token，界面实施实跑配置的浏览器命令 | 组件适用性、视觉与流程质量，浏览器命令本身是否覆盖目标场景 |
| me-tools | 预设验收命令真实退出码、已配置 ZIP 的路径、私有条目、CRC 和验后摘要 | 包内业务入口、部署授权和真实环境 |

## 接入与撤销

只在明确授权的可信项目操作。先检查现有 Git 和客户端 hooks，保留原配置。示例在目标仓库固定必验命令，按项目替换 JSON 参数数组。可选的 `--benchmark`、`--browser` 同格式。命令从 Git 根目录直接启动，不经 shell，不把凭据写入参数。

项目实施必验可重复指定 `--archive dist/app.zip`、`--expect README.md 'tool export'`、`--forbid README.md 'tool legacy'`。文本断言仅查已跟踪文件的原文，文件缺失或为空也失败。只固定已经确认且稳定的事实。

```powershell
$judge = Join-Path $HOME '.codex/skills/me-tools/scripts/judge.py'
python -B $judge enable --verify '["python","-B","scripts/verify.py"]'
python -B $judge config codex
python -B $judge config agy
```

- `enable` 为当前普通仓库安装 [prepare-commit-msg](https://git-scm.com/docs/githooks#_prepare_commit_msg)。**该仓库所有常规提交**都要有有效任务，包括手动提交和 `--no-verify`。遇已有同名钩子、自定义 hooks 路径或共享工作树停止。旧暂存或混合归属无法分离时保留现场，不自动挪动改动。
- `config` 只打印配置。按客户端合并到 [Codex](https://developers.openai.com/codex/hooks/) 的 `~/.codex/hooks.json` 或 [Antigravity](https://antigravity.google/docs/hooks/) 的 `~/.gemini/config/hooks.json`，按提示检查信任并用新会话试跑。CC Switch 只共享技能文件。分发技能不会安装钩子。
- 状态在 `~/.local/state/0-delivery`，每个工作树一个任务。客户端任务只能由 Stop 成功复查后正常关闭。纯 CLI 验后用 `finish` 再核对并关闭。用户决定放弃时 `cancel` 丢弃该任务证据，不能产生通过结果。无任务时 `disable` 仅移除本工具原样安装的 Git 钩子与策略。客户端配置单独撤销。
- 只核对可观察的事件与本地快照。未接入、非 Git、隐式注入不可见、客户端钩子失效或使用其他工具时存在盲区。Stop 只请求继续，agy 续跑后不重复拦截。忽略文件、私有内容、仓外副作用、同权限改写门禁或绕过 Git 的操作不受完整保护。
