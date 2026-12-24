# Windows 本机验收、安装、打包与测量

## 本机验收

以下适用于 Windows 开发机的 `D:\project`。在原生 Linux 或远程主机上按目标环境和项目约定执行。

- 找不到 `dev` 时直接用 `D:\code\envs\bin\dev.cmd`。仅在工具本身异常时运行 `dev doctor --deep`。
- 一次性构建、浏览器配置、解包和回下载放在 `dev run -- <命令>` 或 `dev verify` 自动回收的临时目录（`TEMP` / `DEV_TEMP`）。长期留存的发行包放在 `D:\code\releases\<项目>\<版本>`。
- 验已提交版本用 `dev run --snapshot <版本> -- <命令>` 隔离未提交改动。需要 Git 历史时改用 `dev run --checkout <版本> -- <命令>`。
- 验证 Linux 运行态、安装脚本或 `systemd` 时使用本机唯一的 WSL2 发行版 `Debian`（Debian 13 x86-64，已开启 `systemd`）。在 `/tmp` 或 `/srv/ai-tests` 下建独立临时目录，服务使用独立端口。

## 安装、PATH、打包与测量

- 额外安装 CLI 与工具链优先 WinGet；支持自选目录时装到 `D:\code\cli\<工具名>`（固定路径遵循工具约定，项目依赖随项目）。
- 命令找不到时，核对当前进程与用户/系统 PATH 差异及已知入口（`D:\code\cli`、WinGet 便携包 `D:\code\Portable\User`），临时补 PATH 只改当前进程。配置 pnpm 时在各目标终端（含 PowerShell 5.1 与 7）和项目目录分别核对 `packageManager`、`pnpm --version` 与 `pnpm store path`，避免误认客户端内置版本。
- 本机默认 PowerShell 7（核实宿主查 `$PSVersionTable.PSVersion` 与 `(Get-Process -Id $PID).Path`）。原生命令用 `&&` 或检查 `$LASTEXITCODE`，不用 `;` 代替条件执行。禁止执行 `.ps1` 时改调 `.cmd`（如 `pnpm.cmd`）。
- Windows 下 CLI 派活给 Codex 用 `codex.cmd exec -C "<项目根目录>"`（禁设到 `Temp` 等仓外目录，否则桌面端不归档到该项目）；非交互会话为用户拉起可见交互终端用 `wt.exe -d "<目录>" pwsh -NoExit -Command "..."`（脱离当前命令进程树）；解压深层压缩包避开 `MAX_PATH` 用短根目录 + `tar.exe -xf` 而非 `Expand-Archive`。
- 多 GitHub 账号下 `git push` 私有仓报 `Repository not found`（GCM 串号）时，先查 `gh auth status`，改用 `git -c credential.helper= -c 'credential.helper=!gh auth git-credential' push ...` 复用当前活跃账号。
- 跨平台 `.zip` 写入 `/` 分隔相对路径并确认入口位置，排除私有资料；Linux `.tar.gz` 显式设可执行文件 `0755`、普通文件 `0644` 与 `uid=gid=0`。
- 单次测量已授权命令的直接进程耗时、CPU 秒数与峰值工作集（`peak_rss_bytes`）：运行 `python -B <技能目录>/scripts/measure.py -- <实际可执行文件> [参数...]`，标准输出与退出码原样透传，标准错误末行追加测量 JSON。

## Git 中文路径、长路径与 Windows 在线自更新

- 用户级 Git 中文显示与长路径（重装前先用 `git config --show-origin --get` 核对原值，回滚按原作用域恢复）：

```powershell
git config --global core.quotepath false
git config --global core.longpaths true
```

- 系统长路径由 `HKLM\SYSTEM\CurrentControlSet\Control\FileSystem\LongPathsEnabled`（DWORD=`1`，需管理员与授权）控制；脚本解析文件名仍优先用 `-z` 按 NUL 分隔。
- Windows 程序在线自更新替换 EXE 时，旧进程退出后仍可能短暂返回 `ACCESS_DENIED`、`SHARING_VIOLATION` 或 `LOCK_VIOLATION`：仅对这三类错误限时重试，超时保留原错，安装与回滚共用同一替换逻辑，并用真实文件锁句柄与子进程验证升级与失败回滚。
