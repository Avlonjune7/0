# Git 范围与 Windows 只读隔离

- **混合变更与私有资料**：先列路径，`PRIVATE.md`/`ssh.md` 只报跟踪风险不读内容。同文件兼有暂存与未暂存改动时，用 `git status --porcelain=v1 --untracked-files=all`、`git diff --cached --`、`git diff --` 分别核对并标明归属（固定版本 `git show <提交>:<路径>`，索引 `git show :<路径>`）。
- **Windows MXC 强制只读**：需文件系统强制只读时从只读主会话启动：

```powershell
codex -a never -c windows.sandbox=mxc exec -s read-only --disable apps --disable plugins -c mcp_servers.node_repl.enabled=false "用无历史 reviewer 独评 git diff --cached 相对 HEAD 的改动。"
```

- **MXC 工作树报错绕过**：`git status` / 未暂存 `git diff` 报 `must be run in a work tree` 时，改用 `git --no-optional-locks -c core.fsmonitor=false diff --cached` 查索引，`git ls-files -m --` 配 `git show :<路径>` 查工作区改动，`git ls-files -o --exclude-standard --` 查未跟踪项。无法核实处标「未验证」，不为评审暂存或放宽权限。
