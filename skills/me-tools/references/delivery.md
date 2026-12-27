# 专项检查与提交保护

优先用项目自己的测试、构建与发布检查。普通工作无须启动任务。以下命令在可信 Git 工作树中使用，路径相对仓库根目录。

## 独立扫描

```powershell
$judge = Join-Path $HOME '.codex/skills/me-tools/scripts/judge.py'
python -B $judge scan me-docs
python -B $judge scan me-ui
python -B $judge scan 0-optimize
python -B $judge scan --archive dist/app.zip
```

可组合检查项。扫描不登记任务、不执行项目命令、不签发提交许可。退出码 0 表示静态检查完成，1 表示失败，2 表示有疑点需核实。独立扫描直接看结果，无需 `keep`。

- 文档查链接、锚点和相似段落。优化另查源码重复、测试和复杂度信号。需要前后对照时在改动前建立基线。
- 界面查 TSX 组件与根 DESIGN.md，依赖 ast-grep 和 designmd。浏览器实测另做。
- ZIP 查路径、私有条目、重名、特殊文件和完整性。另核对实际入口。

## 提交保护

本机 Git 钩子按实际提交索引拒绝新增或修改私有路径。允许删除。它不读对话，无法凭文件名识别内容中的凭据或判断改动归属。

有原暂存且需要提交时，改动前用 `begin` 留下现场，确认验收命令。只暂存本次完整路径，验收后按路径提交。示例中的文件换成本次路径。

```powershell
python -B $judge begin me-tools --scope src/api.py
git add -- src/api.py
python -B $judge check
git commit --only -m "修复接口" -- src/api.py
python -B $judge finish
```

每步成功再继续。原暂存必须原样保留，工作区、实际提交与待写回索引须匹配验收现场。同文件混合归属无法证明安全时不提交。全局钩子缺失且项目未安装保护时，命令只提供核对，无法强制拦截。

## 显式验收

- `begin` 可加技能名、重复 `--scope` 锁定写入范围，或加 `--readonly`、`--no-commit`。只读仅核对快照与静态结果，独评由评审员给出实查证据。
- 核对自动发现的入口。缺失时用 `begin --verify`、`--browser` 或 `--benchmark` 补 JSON 参数数组。优化有基准时改动前先跑 `baseline`。无参数 `scan` 只预检当前任务。
- `check` 通过才可提交。相同条件复用成功命令，环境改变用 `check --fresh`。遇 REVIEW 先核实，修复或向 `keep` 标准输入逐行传「编号[,编号] 具体保留依据」，再检查。FAIL 不能豁免。
- `status` 查状态，`finish` 复查并关闭，`cancel` 放弃本次验收。每个工作树限一个显式任务，状态在 `~/.local/state/0-delivery`。关闭不转移改动归属。
- 仅经授权才在普通仓库用 `enable --verify '["python","-B","scripts/verify.py"]'` 固定每次提交的验收，可选 `--archive`、`--expect 文件 文本`、`--forbid 文件 文本`、浏览器和基准命令。遇已有钩子或共享工作树停止。`disable` 只移除原样安装的项目钩子和策略。
