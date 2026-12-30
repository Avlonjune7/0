# 混合变更与 Windows 只读隔离

## 区分工作树、索引与提交

以下 Git 命令均加全局选项 `--no-optional-locks -c core.fsmonitor=false`。只传[评审范围](../../me-tools/references/git-scope.md)内确认可读的具体文件，路径为空就跳过。

| 目标 | 核对方法 |
| --- | --- |
| 已暂存（HEAD → index） | `git --literal-pathspecs diff --no-ext-diff --no-textconv --cached --no-renames -- <路径>` |
| 未暂存（index → working tree） | `git --literal-pathspecs diff --no-ext-diff --no-textconv --no-renames -- <路径>` |
| 对照固定内容 | 提交用 `git show <提交>:<路径>`，索引用 `git show :<路径>` |

同一文件有两层变更时分别标明归属。不为评审暂存文件。

## Windows MXC 强制只读

需要文件系统强制只读时，从只读 session 启动，核实主线程和评审员的实际沙箱、可写路径与审批策略。无法确认就说明限制，不降级为可写执行。以下示例只审暂存改动。

```powershell
codex -a never -c windows.sandbox=mxc exec -s read-only --disable apps --disable plugins -c mcp_servers.node_repl.enabled=false "用无历史 reviewer 独立评审已暂存内容相对 HEAD 的改动，先列路径，排除私有资料后逐文件核查。"
```

若 `git status` 或未暂存 diff 报 `must be run in a work tree`，用 `git --no-optional-locks -c core.fsmonitor=false diff --cached --name-only` 查索引路径，`git ls-files -m --` 列工作区改动。对可读路径用索引内容与工作区文件比对。无法核实处标「未验证」，不放宽权限。
