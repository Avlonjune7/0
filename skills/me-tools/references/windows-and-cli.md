# Windows 工具、打包与系统约定

## 工具安装、PATH、打包与资源测量

- 装 CLI/工具链优先 WinGet；支持自选目录时装 `D:\code\cli\<工具名>`（固定路径遵工具约定，项目依赖随项目）。
- 命令找不到先查进程与用户/系统 PATH 差异及 `D:\code\cli`、`D:\code\Portable\User`，临时补 PATH 只改当前进程。配 pnpm 在目标终端（含 PS 5.1/7）与项目目录分别核对 `packageManager`、`pnpm --version`、`pnpm store path`。
- 本机默认 PowerShell 7（核实查 `$PSVersionTable.PSVersion`、`(Get-Process -Id $PID).Path`）；原生命令用 `&&` 或 `$LASTEXITCODE`，不用 `;` 当条件；禁 `.ps1` 时调 `.cmd`（如 `pnpm.cmd`）。
- 同目录、同权限的短操作共用一次 PowerShell 调用。依赖步骤失败即停，独立检查分别记录退出码。批量读取只返回命中位置和必要上下文，避免截断后重查。
- CLI 派活 Codex 用 `codex.cmd exec -C "<项目根>"`（禁设仓外目录，否则桌面端不归档）；拉可见交互终端用 `wt.exe -d "<目录>" pwsh -NoExit -Command "..."`；解压深层包避 `MAX_PATH` 用短根目录 + `tar.exe -xf`。
- 多 GitHub 账号 `git push` 私有仓报 `Repository not found`（GCM 串号）：先 `gh auth status`，改用 `git -c credential.helper= -c 'credential.helper=!gh auth git-credential' push ...`。
- 跨平台 `.zip` 用 `/` 相对路径并核对入口、排除私有资料；Linux `.tar.gz` 显式设可执行 `0755`、普通 `0644`、`uid=gid=0`。
- 单次测量已授权命令的直接进程耗时、CPU 秒数与峰值工作集（`peak_rss_bytes`）：`python -B <技能目录>/scripts/measure.py -- <可执行文件> [参数...]`（标准输出与退出码原样透传，标准错误末行追加测量 JSON）。

## Git 中文路径、长路径与在线自更新

- 用户级配置（修改前用 `git config --show-origin --get` 核对原值，按原作用域回滚）：

```powershell
git config --global core.quotepath false
git config --global core.longpaths true
```

- 系统长路径由 `HKLM\SYSTEM\CurrentControlSet\Control\FileSystem\LongPathsEnabled`（DWORD=`1`，需管理员与授权）控制；脚本解析文件名优先 `-z`（NUL 分隔）。
- Windows 在线自更新替换 EXE 时，仅对旧进程退出后短暂出现的 `ACCESS_DENIED`、`SHARING_VIOLATION`、`LOCK_VIOLATION` 限时重试（超时保留原错），安装与回滚共用同一替换逻辑，并用真实文件锁句柄与子进程验升级与回滚。
