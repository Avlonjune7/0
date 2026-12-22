# Git 范围与 Windows 只读隔离

- **混合变更与私有资料**：先列路径，根 `PRIVATE.md`、`ssh.md` 等私有资料只报跟踪风险，不读内容。同一文件同时有暂存与未暂存改动时，用 `git status --porcelain=v1 --untracked-files=all`、`git diff --cached --` 与 `git diff --` 分别核对，标明结论对应索引、工作区或两者（固定版本读 `git show <提交>:<路径>`，索引读 `git show :<路径>`）。
- **Windows MXC 强制只读会话**：角色只读属行为约定；需文件系统强制只读时从只读主会话启动：

```powershell
codex -a never -c windows.sandbox=mxc exec -s read-only --disable apps --disable plugins -c mcp_servers.node_repl.enabled=false "用无历史 reviewer 独评 git diff --cached 相对 HEAD 的改动。"
```

- **MXC 工作树报错绕过**：MXC 只读沙箱内 `git status` 与未暂存 `git diff` 可能报 `must be run in a work tree`；改用 `git --no-optional-locks -c core.fsmonitor=false diff --cached` 查索引，`git ls-files -m --` 配合 `git show :<路径>` 对比实际文件查工作区修改与删除，`git ls-files -o --exclude-standard --` 查未跟踪项。无法核实处标「未验证」，不为评审暂存文件或放宽权限。
