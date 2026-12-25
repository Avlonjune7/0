# Git 范围与 Windows 只读隔离

## 区分工作树、索引与提交

先用 `git status --porcelain=v1 --untracked-files=all` 列路径。私有文件（含根 `PRIVATE.md`、`ssh.md`）只报跟踪风险。核对改名两端，后续命令仅传范围内确认可读的具体文件，路径为空就跳过。

| 目标 | 核对方法 |
| --- | --- |
| 已暂存内容相对 HEAD | `git --literal-pathspecs diff --cached --no-renames -- <路径>` |
| 工作区相对索引 | `git --literal-pathspecs diff --no-renames -- <路径>` |
| 对照固定内容 | 提交用 `git show <提交>:<路径>`，索引用 `git show :<路径>` |

同一文件有两层变更时分别标明归属。未跟踪文件单独核对，不能仅凭 diff 为空判断项目无变更。

## Windows MXC 强制只读

需要文件系统强制只读时，从只读主会话启动。以下示例只审暂存改动。

```powershell
codex -a never -c windows.sandbox=mxc exec -s read-only --disable apps --disable plugins -c mcp_servers.node_repl.enabled=false "用无历史 reviewer 独立评审已暂存内容相对 HEAD 的改动，先列路径，排除私有资料后逐文件核查。"
```

若 `git status` 或未暂存 diff 报 `must be run in a work tree`，用 `git --no-optional-locks -c core.fsmonitor=false diff --cached --name-only` 查索引路径，`git ls-files -m --` 列工作区改动，`git ls-files -o --exclude-standard --` 列未跟踪项。对可读路径用索引内容与工作区文件比对。无法核实处标「未验证」，不为评审暂存或放宽权限。
