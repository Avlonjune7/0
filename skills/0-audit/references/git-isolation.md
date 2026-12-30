# 混合变更与 Windows 强制只读隔离

## 区分 `working tree`、`index` 与提交

核查存在混合改动的 Git 工作区时，所有命令均加 `--no-optional-locks -c core.fsmonitor=false`，且只传已确认可读的具体字面路径（路径列表为空则跳过），绝不为做评审而执行 `git add` 修改 `index`：

| 对比层 | 精确命令 |
| --- | --- |
| `index` 相对 `HEAD` | `git --no-optional-locks -c core.fsmonitor=false --literal-pathspecs diff --no-ext-diff --no-textconv --cached --no-renames -- <路径>` |
| `working tree` 相对 `index` | `git --no-optional-locks -c core.fsmonitor=false --literal-pathspecs diff --no-ext-diff --no-textconv --no-renames -- <路径>` |
| 读取特定版本原文 | 提交快照用 `git show <提交>:<路径>`，`index` 快照用 `git show :<路径>` |

同一文件同时存在 `index` 与 `working tree` 两层改动时，在报告中分别标明问题归属层。

## Windows MXC 文件系统强制只读

当需要操作系统级沙箱强制保证零写入时，从只读 `session` 启动并核实父 `thread` 与 `reviewer` `subagent` 的实际沙箱策略及可写路径（无法确认只读隔离时如实说明限制，不静默降级为可写执行）。只审 `index` 改动示例：

```powershell
codex -a never -c windows.sandbox=mxc exec -s read-only --disable apps --disable plugins -c mcp_servers.node_repl.enabled=false "使用无历史 reviewer 独立只读评审 index 相对 HEAD 的改动，先列出已暂存路径，排除私有资料后逐文件核查。"
```

若沙箱内运行 `git status` 或 `working tree` diff 报 `must be run in a work tree`，改用 `git --no-optional-locks -c core.fsmonitor=false diff --cached --name-only` 读取 `index` 路径、用 `git ls-files -m --` 列出 `working tree` 修改，并读取 `index` 快照与可读源文件直接比对；确实受沙箱限制无法核实处标「未验证」，不放宽沙箱写权限。
