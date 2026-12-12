# Windows 安装、PATH 与打包

已知命令直接执行。若本机有 `dev`，项目入口不明先用 `dev plan` 查看当前目录映射，核实等价后可用 `dev verify`。没有映射或工具就用项目原生入口。仅排查环境问题时用 `dev doctor --deep`，需要检查 Debian 测试机连接时才用 `dev doctor --ssh`。诊断不代替项目验收。

- 额外安装 CLI 与工具链优先 WinGet；支持自选目录时装到 `D:\code\cli\<工具名>`（固定路径遵循工具约定，项目依赖跟随项目）。
- 命令找不到时，核对当前进程与用户/系统 PATH 差异及已知入口（常用 `D:\code\cli`、WinGet 便携包 `D:\code\Portable\User`），核对实际入口。临时补 PATH 只改当前进程。配置 pnpm 时在各目标终端和项目目录核对 `packageManager`、`pnpm --version` 和 `pnpm store path`，避免只验证客户端内置版本。
- PowerShell 5.1（Antigravity 默认壳，Codex 默认 `pwsh` 7）不支持 `&&`/`||`（用 `;` 串联时，原生命令成功才续用 `if ($LASTEXITCODE -eq 0) { … }`、失败才续用 `if ($LASTEXITCODE -ne 0) { … }`；cmdlet 用 `$?`，原生命令重定向 stderr 时 `$?` 会误判失败）、对原生命令写 `2>&1` 会触发 `NativeCommandError`、传原生命令参数会吞双引号（多行或含引号脚本改用 `@' ... '@ | python -`），且管道会破坏二进制流（如 `git archive | tar`，改用临时文件或 Python `zipfile`/`tarfile`）；需现代语法或 UTF-8 管道时调 `pwsh -NoProfile -Command`。
- PowerShell 禁止执行 `.ps1` 时改用 `.cmd` 或 `cmd /c` 调用（如 `pnpm.cmd --version`）；Windows 下 CLI 派活给 Codex 用 `codex.cmd exec -C "<项目根目录>"`（禁设到 `Temp` 等项目外目录，否则 Codex 桌面端不归档到对应项目）；解压深层目录压缩包避开 `MAX_PATH` 限制时，优先短根目录 + `tar.exe -xf` 而非 `Expand-Archive`。
- 打包用于云平台或 Linux 上传的 `.zip` 时，避免使用 PowerShell `Compress-Archive`（会写入 `\` 反斜杠路径，易触发 EdgeOne Pages 等平台非法字符报错）；改用 `tar.exe --strip-components=1 -a -cf <out.zip> -C <dir> .` 或 Python `zipfile` 显式写入 `/` 路径分隔符，并确认入口文件位于压缩包根目录；打 Linux `.tar.gz` 发布包用 Python `tarfile` 显式设 `mode=0o755/0o644` 与 `uid=gid=0`，防丢可执行位。
- Windows 多 GitHub 账号下 `git push` 私有仓报 `Repository not found`（GCM 串号）时，先查 `gh auth status`，改用 `git -c credential.helper= -c 'credential.helper=!gh auth git-credential' push ...` 复用当前活跃账号。

## Windows 在线更新

- Windows 自更新时，旧进程退出后，替换 EXE 仍可能短暂返回 ACCESS_DENIED、SHARING_VIOLATION 或 LOCK_VIOLATION。仅对这三类错误限时重试，超时保留原始错误；安装与回滚共用同一替换逻辑。
- 回归时用不允许删除共享的句柄锁住目标 EXE，确认替换失败，再释放句柄验证重试成功；另用真实子进程验证升级及启动失败后的回滚。
