# 确定 Git 比较范围

按需求和 refs 或 PR 元数据固定基线与目标 SHA，说明比较方式。只问影响结论的未知项。先列路径，私有资料只报跟踪风险，不读内容。

没有 Git 仓库或版本历史可用时，直接评审用户指定的源码文件或快照，并注明没有历史差异可供核对。

| 用户目标 | 比较方式 |
| --- | --- |
| 整个项目、全量评审 | 按指定版本审完整快照。未指定版本时固定当前 `HEAD`，纳入工作区现状和相关未跟踪源码。即使差异为空也要沿业务入口核查已提交实现。仅对有疑点的规则追溯相关提交和决策。 |
| 当前未提交变更、工作区 | 以 `HEAD` 为默认基线，分别核对索引、工作区与未跟踪文件。尚无首次提交时，用空树作为暂存变更的比较起点。 |
| PR、分支相对基线引入的变更 | 固定所审 base 和 head，取 `git merge-base <base> <head>`，再比较共同祖先到 head。优先遵循用户所指 PR 的实际变更范围。 |
| 明确的提交端点或单个提交 | 直接比较两个端点。单个普通提交与其父提交比较，首提交与空树比较。合并提交按明确指定的父线或项目约定评审，报告所用父线。 |
| 从指定基线审到当前工作区 | 依据用户要求比较基线到 `HEAD` 的已提交变更，并单独纳入索引、工作区和未跟踪文件。报告区分三类未提交内容与提交范围。 |

仅审暂存区时用 `git diff --cached --`。审整个工作区时，另用 `git status --porcelain=v1 --untracked-files=all` 枚举变更，用 `git diff --` 单看未暂存差异，避免同一路径的两次改动互相抵消。

Windows MXC 只读沙箱中，若已确认在工作树内却报 `must be run in a work tree`，保留暂存区比较。用 `git ls-files -m --` 查未暂存修改和删除，逐项对照索引与工作区。用 `git ls-files -o --exclude-standard --` 单列未跟踪文件，按范围核对。无法核实的部分标「未验证」，不为评审暂存文件或放宽权限。

- **读取对应状态版本**：固定提交用 `git show <提交>:<路径>`，索引用 `git show :<路径>`，工作区直接读实际文件。
- **混合变更核实**：同一文件同时有暂存与未暂存改动时，标明结论属于索引、工作区最终状态或两者。
- **异常状态处理**：范围中存在无法获取、未合并项或评审期间被修改的文件时，标明受影响的覆盖与证据，必要时仅重读相应部分。

## Windows 只读隔离

[子代理继承主会话的权限和速度档](https://learn.chatgpt.com/docs/agent-configuration/subagents)。调查和评审角色的只读要求属于行为约定。需要文件系统强制只读时，从只读主会话发起评审。

在支持 [MXC](https://learn.chatgpt.com/docs/windows/windows-sandbox) 的 Windows 上，可在项目根目录单独启动以下会话。示例只查暂存区，使用时补充原始需求和验收条件。

```powershell
codex -a never -c windows.sandbox=mxc exec -s read-only --disable apps --disable plugins -c mcp_servers.node_repl.enabled=false "用无历史 reviewer 独评 git diff --cached 相对 HEAD 的改动。"
```

开关仅对本次运行生效。MXC 隔离本地命令，其他可写 MCP 服务需单独停用。

本机 MXC 只读会话中 `git status` 和未暂存 `git diff` 可能报工作树错误。用 `git --no-optional-locks -c core.fsmonitor=false diff --cached` 核对索引，`git show :<路径>` 与实际文件核对工作区，`git ls-files -o --exclude-standard` 查未跟踪项。只核对了部分路径时明确缺口，不能把命令失败当空差异，也不为评审放宽权限。
