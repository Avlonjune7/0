# Windows 安装、PATH 与打包

项目验收入口查找与 `dev plan`/`dev verify` 映射见[项目验收](../../0-build/references/verify.md)。仅排查环境问题时用 `dev doctor --deep`；诊断不代替项目验收。

- 额外安装 CLI 与工具链优先 WinGet；支持自选目录时装到 `D:\code\cli\<工具名>`（固定路径遵循工具约定，项目依赖跟随项目）。
- 命令找不到时，核对当前进程与用户/系统 PATH 差异及已知入口（常用 `D:\code\cli`、WinGet 便携包 `D:\code\Portable\User`）。临时补 PATH 只改当前进程。配置 pnpm 时在各目标终端和项目目录核对 `packageManager`、`pnpm --version` 和 `pnpm store path`，避免只验证客户端内置版本。
- 本机用 PowerShell 7。核实宿主时直接查 `$PSVersionTable.PSVersion` 和 `(Get-Process -Id $PID).Path`。原生命令用 `&&` 或核对 `$LASTEXITCODE` 保留成功条件，不用分号代替条件执行。复杂引号用脚本文件，二进制流用临时文件。
- PowerShell 禁止执行 `.ps1` 时改用 `.cmd` 或 `cmd /c` 调用（如 `pnpm.cmd --version`）；Windows 下 CLI 派活给 Codex 用 `codex.cmd exec -C "<项目根目录>"`（禁设到 `Temp` 等项目外目录，否则 Codex 桌面端不归档到对应项目）；在非交互代理会话中为用户拉起可见的交互终端时优先用 `wt.exe -d "<目录>" pwsh -NoExit -Command "..."`（脱离命令进程树，避免 `Start-Process pwsh` 随命令结束被回收）；解压深层目录压缩包避开 `MAX_PATH` 限制时，优先短根目录 + `tar.exe -xf` 而非 `Expand-Archive`。
- 只打包干净的产物目录，核对清单并排除私有资料。跨平台 `.zip` 写入相对路径（`/` 分隔，可用 Python `zipfile`），确认入口位于包根目录。Linux `.tar.gz` 可用 `tarfile`，明确设置可执行文件 `0755`、普通文件 `0644` 与 `uid=gid=0`。
- Windows 多 GitHub 账号下 `git push` 私有仓报 `Repository not found`（GCM 串号）时，先查 `gh auth status`，改用 `git -c credential.helper= -c 'credential.helper=!gh auth git-credential' push ...` 复用当前活跃账号。

## Windows 批处理与硬件加速

- 优先用已有原生 CLI 一次处理一批文件。大量搜索用 `rg` 限定目录与类型，解析和聚合放进同一进程，只返回摘要与定位线索。避免逐文件启动 PowerShell 或 Python。
- 仅在资源会影响决策时看任务管理器或用 `Get-CimInstance Win32_OperatingSystem` 查可用内存（`FreePhysicalMemory` 单位为 KiB）。结合当前负载、单任务峰值和桌面余量控制批次，内存紧张时分块处理。复用输入、版本和配置匹配的缓存，避免多个任务写同一产物。
- CPU 密集任务先用编译器或测试工具自带的并行能力。Python 多进程要摊平 Windows 启动和序列化成本，批量派发，小批次保留串行路径。磁盘与网络等待可有限并发，遇吞吐停滞、限流或桌面卡顿就降并发。
- OCR、媒体编解码、本地推理或渲染先查工具支持的后端和可用显存。NVIDIA 环境已有 `nvidia-smi` 时可用它看占用，再从任务日志确认实际后端。用同一输入核对精度或画质与全程耗时，计入加载和传输。加速不可用时沿用满足要求的 CPU 路径。云端模型等待优先安排独立本地工作。

## Git 中文路径与 Windows 长路径

重装时先核对原值。以下为用户级 Git 设置，第一项让中文路径直接显示，第二项为 Git for Windows 开启长路径支持。脚本解析文件名仍用支持 `-z` 的命令，按 NUL 分隔。

```powershell
git config --global core.quotepath false
git config --global core.longpaths true
```

Windows 长路径另由 `HKLM\SYSTEM\CurrentControlSet\Control\FileSystem` 下的 `LongPathsEnabled`（DWORD）控制。获准后用管理员权限设为 `1`。仅支持长路径的程序受益，旧工具仍用短目录。

在目标终端用 `git config --show-origin --get` 分别核对两项。新开进程，在临时仓库用绝对路径超过 260 字符的中文文件实测普通路径读写、Git 暂存和文件名回读。回滚按原作用域恢复原值，原先未设置的项才移除。

## Windows 在线更新

- Windows 自更新时，旧进程退出后，替换 EXE 仍可能短暂返回 ACCESS_DENIED、SHARING_VIOLATION 或 LOCK_VIOLATION。仅对这三类错误限时重试，超时保留原始错误；安装与回滚共用同一替换逻辑。
- 回归时用不允许删除共享的句柄锁住目标 EXE，确认替换失败，再释放句柄验证重试成功；另用真实子进程验证升级及启动失败后的回滚。
