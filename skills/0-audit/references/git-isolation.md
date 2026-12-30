# 混合变更与 Windows 强制只读隔离

## 区分工作树、暂存区与提交

核查存在混合改动的 Git 工作区时，所有命令均加 `--no-optional-locks -c core.fsmonitor=false`，且只传已确认可读的具体字面路径（路径列表为空则跳过），绝不为做评审而执行 `git add` 暂存文件：

| 对比层 | 精确命令 |
| --- | --- |
| 已暂存改动（`HEAD` → `index`） | `git --no-optional-locks -c core.fsmonitor=false --literal-pathspecs diff --no-ext-diff --no-textconv --cached --no-renames -- <路径>` |
| 未暂存改动（`index` → `working tree`） | `git --no-optional-locks -c core.fsmonitor=false --literal-pathspecs diff --no-ext-diff --no-textconv --no-renames -- <路径>` |
| 读取特定版本原文 | 提交快照用 `git show <提交>:<路径>`，暂存区快照用 `git show :<路径>` |

同一文件同时存在已暂存与未暂存两层改动时，在报告中分别标明问题归属层。

## Windows MXC 文件系统强制只读

当需要操作系统级沙箱强制保证零写入时，从只读会话启动并核实主线程与评审员的实际沙箱策略及可写路径（无法确认只读隔离时如实说明限制，不静默降级为可写执行）。只审已暂存改动示例：

```powershell
codex -a never -c windows.sandbox=mxc exec -s read-only --disable apps --disable plugins -c mcp_servers.node_repl.enabled=false "使用无历史 reviewer 独立只读评审已暂存内容相对 HEAD 的改动，先列出已暂存路径，排除私有资料后逐文件核查。"
```

若沙箱内运行 `git status` 或工作树 diff 报 `must be run in a work tree`，改用 `git --no-optional-locks -c core.fsmonitor=false diff --cached --name-only` 读取暂存路径、用 `git ls-files -m --` 列出工作树修改，并读取暂存快照与可读源文件直接比对；确实受沙箱限制无法核实处标「未验证」，不放宽沙箱写权限。
