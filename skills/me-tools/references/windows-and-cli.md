# Windows 工具、打包与系统约定

## 工具安装与 PATH

- 安装 CLI 或工具链优先用 WinGet。可选位置时放 `D:\code\cli\<工具名>`，固定路径遵循工具约定，项目依赖随项目。
- 找不到命令时，先比较进程、用户与系统 PATH，检查 `D:\code\cli` 和 `D:\code\Portable\User`。临时补 PATH 只改当前进程。
- 配置 pnpm 时，在目标终端（包括 PowerShell 5.1 和 7）与项目目录分别核对 `packageManager`、`pnpm --version` 和 `pnpm store path`。

## PowerShell 与命令行

本机默认 PowerShell 7。用 `$PSVersionTable.PSVersion` 与 `(Get-Process -Id $PID).Path` 核实版本和路径。同目录、同权限的短操作合并调用，批量读取只返回命中位置和必要上下文。

| 场景 | 做法 |
| --- | --- |
| 原生命令有依赖 | 失败即停。PowerShell 7 用 `&&` 或判断 `$LASTEXITCODE`，分号只分隔命令 |
| 只展示测试或构建日志的前几行 | 管道末端用 `Select-Object -First 10 -Wait`，随即保存 `$LASTEXITCODE`。缺少 `-Wait` 可能提前终止上游，丢失失败码和清理步骤 |
| 执行策略禁止 `.ps1` | 调对应的 `.cmd`，如 `pnpm.cmd` |
| Codex CLI 非交互执行 | 用 `codex.cmd exec -C "<项目根>"`。指定仓外目录会影响桌面端归档 |
| 需要可见交互终端 | `wt.exe -d "<目录>" pwsh -NoExit -Command "..."` |
| 解压深层包可能超过 `MAX_PATH` | 选择短根目录，用 `tar.exe -xf` |
| 多个 GitHub 账号下私有仓库推送报 `Repository not found` | 先查 `gh auth status` 和远端。确认 GCM 串号且推送已获授权后，单次用 `git -c credential.helper= -c 'credential.helper=!gh auth git-credential' push ...` |

## 打包与资源测量

- 跨平台 `.zip` 用 `/` 相对路径，排除私有资料。验包时确认入口位置。Linux `.tar.gz` 显式设可执行文件 `0755`、普通文件 `0644`、`uid=gid=0`。
- 用 `python -B <技能目录>/scripts/measure.py -- <可执行文件> [参数...]` 测已授权命令。透传 stdout 和退出码，stderr 末行 JSON 仅计直接子进程（`direct_child`）。`measurement_ok` 为真才引用 CPU 秒数和峰值工作集，失败查 `measurement_error` 或 `launch_error`。

## Git 中文路径、长路径与在线自更新

用户级配置变更前用 `git config --show-origin --get <键>` 核对原值，回滚沿用原作用域。脚本解析文件名优先用 `-z`（NUL 分隔）。

```powershell
git config --global core.quotepath false
git config --global core.longpaths true
```

系统长路径由 `HKLM\SYSTEM\CurrentControlSet\Control\FileSystem\LongPathsEnabled`（DWORD 为 `1`）控制，修改需要管理员权限和授权。

在线自更新时，升级和回滚共用 EXE 替换逻辑。只对旧进程退出后短暂出现的 `ACCESS_DENIED`、`SHARING_VIOLATION`、`LOCK_VIOLATION` 限时重试，超时保留原错。用真实文件锁句柄与子进程分别验升级和回滚。
