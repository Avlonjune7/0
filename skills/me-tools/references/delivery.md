# 专项检查与提交保护

先按项目要求验收。现有证据够用就跳过专项扫描，有缺口再自主选择相关项。扫描只报告发现，不运行项目验收命令，不保存任务或放行记录。

## 独立扫描

在可信 Git 工作树中运行。示例使用共享安装目录，其他布局用本技能下的 `scripts/judge.py`。

```powershell
$judge = Join-Path $HOME '.agents/skills/me-tools/scripts/judge.py'
python -B $judge scan me-docs
python -B $judge scan me-ui
python -B $judge scan 0-optimize --against-head
python -B $judge scan --archive dist/app.zip
```

确认项目没有 Git 时，从项目根目录显式列出要检查的文件，如 `python -B $judge scan 0-optimize --file README.md --file src/app.py`。只读清单内的普通文件，不递归查找。ZIP 仍用 `--archive`。无 Git 时不能对照 HEAD。Git 访问失败先排障，不切换到清单模式。

- 文档查断链、锚点和重复，源码另查测试与复杂度信号。需要区分历史与新增问题时加 `--against-head`，对照当前提交检查失效参数、文档删减和测试退化。无首提交时只扫现状。扫描覆盖工作树及未忽略的新源码和文档，限已跟踪文件的委托不要借扫描扩大范围。
- 专项扫描只用清单内的 Markdown 正文核对锚点。链接指向清单外的文档时，检查路径，锚点列为未验证。单独运行 `check_links.py` 会读取锚点目标正文，先确认范围。
- 界面查 TSX 控件与扫描清单内根目录、各应用的 `DESIGN.md`，按相对路径报告。依赖 ast-grep 和项目外的 designmd。浏览器实测另做。
- ZIP 用仓库根相对路径，查路径、私有条目、重名、特殊文件和完整性。另核对实际入口。

支持组合。退出码 0 表示扫描通过，1 表示失败，2 表示需核实或用法错误。按输出排查，输入变化后重新验证受影响项。

## 提交保护

提交保护、专项扫描和 ZIP 检查共用[私有路径规则](../scripts/delivery/privacy.py)，覆盖 `ssh.md.bak`、`.docker/config.json` 等私有文件及常见编辑器副本，允许 `.env.example` 等公开样例。普通路径下的敏感内容仍需另查。

Git `prepare-commit-msg` hook 只检查本次提交的私有路径，无法判断归属。动手前核对分支、暂存区（index）和工作树（working tree）的差异，记下原有暂存条目。提交前复查现场和本次差异。仅当目标文件全部改动都属于本次且验收通过时，才按完整路径提交。新文件先单独添加。下面假设已有暂存 `notes.txt`，本次只改 `src/api.py`。

```powershell
git status --short --branch
git ls-files --stage -- notes.txt
git diff HEAD -- src/api.py
git --literal-pathspecs commit --only -m "修复接口" -- src/api.py
git show --stat -1
git ls-files --stage -- notes.txt
git status --short --branch
```

换成实际路径，逐步核对结果。确认只提交本次内容，原有暂存条目与未暂存内容保持不变。同文件混有其他改动时不可整文件提交，无法安全分离就保留现场并说明。禁止为隔离提交清空暂存或重置工作树。
