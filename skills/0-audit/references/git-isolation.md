# 混合变更与强制只读隔离

## 区分 `working tree`、`index` 与 commit

当只评审指定范围而 `working tree` 存在同文件或他处未暂存修改时，严禁直接读磁盘文件冒充 `index` 或 commit 内容：

| 评审目标 | 差异枚举 | 内容读取 |
| --- | --- | --- |
| 仅 `index`（已暂存改动） | `git diff --cached --find-renames` | `git show ":<path>"`（严禁读未暂存的磁盘版本） |
| 仅 `working tree`（未暂存改动） | `git diff --find-renames` | 对比 `git show ":<path>"` 与当前磁盘文件 |
| 指定 commit / 区间 | `git show <rev>` / `git diff <base>...<head>` | `git show "<rev>:<path>"` |

同一文件同时存在 `index` 与 `working tree` 两层 `diff` 时，在报告中分别标明问题归属层。

## 操作系统级文件系统强制 `read-only`

当需要操作系统级 `sandbox` 强制保证零写入时，从 `read-only` `session` 启动并核实 `parent thread` 与 `reviewer` `subagent` 的实际 `sandbox` 策略及可写路径（无法确认 `read-only` 隔离时如实说明限制，不静默降级为可写执行）。只审 `index` 改动示例：

```powershell
# Windows MXC 文件系统只读沙箱
codex -a never -c windows.sandbox=mxc exec -s read-only --disable apps --disable plugins -c mcp_servers.node_repl.enabled=false "使用无历史 reviewer 独立 read-only 评审 index 相对 HEAD 的 diff，先列出 index 路径后逐文件核查。"
```

若 `sandbox` 内运行 `git status` 或 `working tree` `diff` 报 `must be run in a work tree`，改用 `git --no-optional-locks -c core.fsmonitor=false diff --cached --name-only` 读取 `index` 路径、用 `git ls-files -m --` 列出 `working tree` 修改，并读取 `index` 快照与可读源文件直接比对；确受 `sandbox` 权限隔离无法读取或核实的路径，在报告中如实标明「未验证」，绝不放宽或绕过 `sandbox` 写权限。
