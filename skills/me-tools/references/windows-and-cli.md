# Windows 安装、PATH 与打包

- 额外安装 CLI 与工具链优先 WinGet；支持自选目录时装到 `D:\code\cli\<工具名>`（固定路径遵循工具约定，项目依赖跟随项目）。
- 命令找不到时，核对当前进程与用户/系统 PATH 差异及已知入口（常用 `D:\code\cli`、WinGet 便携包 `D:\code\Portable\User`），仅按需补充当前进程 PATH 并核对解析到的实际可执行文件。
- 本机已装 PowerShell 7（`pwsh`）：Codex 默认 shell 即为 `pwsh` 7；Antigravity 等默认调 `powershell.exe`（5.1）的宿主，在 5.1 壳内不支持 `&&` / `||`（串联用 `;`），对原生命令写 `2>&1` 会把 stderr 包装成 `NativeCommandError` 红字（需现代语法或 UTF-8 无损管道时直接调 `pwsh -NoProfile -Command "..."`）。
- PowerShell 禁止执行 `.ps1` 时改用 `.cmd` 或 `cmd /c` 调用（如 `cmd /c "npx -y pnpm ..."`）；解压深层目录压缩包避开 `MAX_PATH` 限制时，优先短根目录 + `tar.exe -xf` 而非 `Expand-Archive`。
- 打包用于云平台或 Linux 上传的 `.zip` 时，避免使用 PowerShell `Compress-Archive`（会写入 `\` 反斜杠路径，易触发 EdgeOne Pages 等平台非法字符报错）；改用 `tar.exe -a -cf <out.zip> -C <dir> .` 或 Python `zipfile` 显式写入 `/` 路径分隔符，并确认入口文件位于压缩包根目录。

## Windows 在线更新

- Windows 自更新时，旧进程退出后，替换 EXE 仍可能短暂返回 ACCESS_DENIED、SHARING_VIOLATION 或 LOCK_VIOLATION。仅对这三类错误限时重试，超时保留原始错误；安装与回滚共用同一替换逻辑。
- 回归时用不允许删除共享的句柄锁住目标 EXE，确认替换失败，再释放句柄验证重试成功；另用真实子进程验证升级及启动失败后的回滚。
