# Linux `gmk` 与 Windows 本机验收、命令行及便携构建排障

## Windows 本机隔离验收

原生 Linux 主机（`gmk`，Debian 13）或已有明确项目验收命令时直接跑项目入口，不套用 Windows `dev`。

- **`gmk` 原生与容器隔离（当前已在 `gmk` 本机时直接本地执行，不反向自连 SSH；从 Windows 发起时才通过 SSH 连 `gmk`）**：
  - **常规编译测试**：项目位于 `~/project`；一次性运行态验证在 `/tmp` 下建独立目录并绑定 `127.0.0.1` 空闲高端口，收尾清理本次新建资源。Python 依赖统一用 `uv venv --python /usr/bin/python3 .venv` 或 `python3 -m venv .venv` 在项目内隔离，不动系统 Python 与 `~/.local/share/agent-workstation` 内置运行时。
  - **破坏性系统与 `systemd` 演练**：涉及 `root`、系统级 `systemd`、`/opt` 或 `apt` 时，在 `gmk` 的无特权 Podman / Docker 一次性容器内隔离执行，不污染宿主机常驻服务，不连接远端生产机。
  - **本机专用工具与提权红线**：`~/.local/bin` 提供 `devfast`（按可用内存分配 C++ 并发，上限 16 路）、`cpu-run <命令>`（单重算任务吃满逻辑核）、`project-check <目录>`（Ruff + Biome 静态检查，仅可信项目加 `--test`）、`project-snapshot`、`snapshot-test`、`workstation-health --headless`、`gpu-mp4` 与 `local-ai`（禁传凭据或私密配置）。日常开发只用普通账户；仅当会话获准完整访问且确需管理员时，先读取本机 `hostname` 与 `/proc/sys/kernel/random/boot_id`，再用 `ssh -o BatchMode=yes -o StrictHostKeyChecking=yes gmk-self 'hostname && cat /proc/sys/kernel/random/boot_id && id -u'` 核对主机名与 `boot_id` 一致且 UID 为 `0`，任一项不符立即停止提权。
- **Windows `D:\project` 下 `dev` 隔离（仅限 Windows 开发机）**：
  - **查找入口**：项目未写明验收命令时先运行 `dev plan`，确认覆盖项后再运行 `dev verify` 或专项；当前进程 `PATH` 找不到 `dev` 时直接调用 `fallback` 路径 `D:\code\envs\bin\dev.cmd`（仅工具本身异常时跑 `dev doctor --deep`）。
  - **隔离未提交改动、仅验指定 commit**：无需 Git 历史用 `dev run --snapshot <版本> -- <命令>`；依赖 `.git` 历史改用 `dev run --checkout <版本> -- <命令>`。
  - **临时产物与正式发行包**：一次性构建或浏览器 profile 用 `dev run` / `dev verify` 自动回收的 `TEMP` / `DEV_TEMP`；需长期留存的正式发行包放 `D:\code\releases\<项目>\<版本>`。

## PowerShell 命令行与打包测量

- **工具路径**：Linux `gmk` 优先走 `~/.config/shell/path.sh` 注入的 `~/.local/bin`、`~/.local/share/pnpm` 与 `~/go/bin`（Node 按 `lockfile` 选 `npm` 或 `pnpm`）；Windows 安装 CLI 优先用 WinGet，便携工具放 `D:\code\cli\<工具名>`，缺命令时重点检查 `D:\code\cli` 与 `D:\code\Portable\User`（执行策略拦截 `.ps1` 时改调对应 `.cmd`）。
- **截取日志保留真实 `exit code`**：
  - **Linux Bash**：开启 `set -o pipefail`；对结束前需要清理临时文件或刷盘的上游进程，禁直接 `| head` 触发 `SIGPIPE` 提前终止收尾，改写临时日志文件或读完流后再截取预览与真实 `exit code`。
  - **PowerShell**：`pipe` 截断前几行输出时必须在末端加 `-Wait`（如 `<命令> | Select-Object -First 10 -Wait`）并紧接读取 `$LASTEXITCODE`，防止读满提前关 `pipe` 终止上游收尾清理。
- **跨平台打包与进程资源测量**：
  - `.zip` 统一用 `/` 相对路径并排除私有路径；Linux `.tar.gz` 显式设可执行文件 `0755`、普通文件 `0644`、`uid=gid=0`。
  - 基准耗时对比在 Linux 可用 `hyperfine`；Windows 测量 `direct_child`（仅直接子进程）CPU 秒数与峰值 RSS 用 `python -B <技能目录>/scripts/measure.py -- <可执行文件> [参数...]`（见 [measure.py](../scripts/measure.py)，从 `stderr` 末行 JSON 读 `cpu_sec` 与 `peak_rss_bytes`，仅 `measurement_ok` 为 `true` 时引用）。
- **Windows EXE 在线自更新**：升级与 `rollback` 共用原子替换逻辑，仅对旧进程退出瞬间的 `ACCESS_DENIED`、`SHARING_VIOLATION`、`LOCK_VIOLATION` 限时重试，并用真实文件锁 handle 与子进程实测升级和 `rollback`。修改全局 Git 配置前先用 `git config --show-origin --get <键>` 记录原值。

## Git 接入与多账号凭证

- **按需初始化与 ignore 分工**：确认独立且无上级仓库后才运行 `git -C <根> init -b main`（不改全局身份、不自动建首 commit）。`.tmp/`、`.artifacts/`、依赖 cache、本机 `.env`、`/PRIVATE.md`、`/ssh.md` 与运行数据写入根 `.gitignore`；本机草稿 `.specs/` 与 `.handoff/` 先用 `git check-ignore -q` 检查，未忽略时写入 `git rev-parse --git-path info/exclude`。
- **多 GitHub 账号推送串号**：多账号环境下 push 私有仓报 `Repository not found` 时，先查 `gh auth status` 与 remote 地址；确认是 GCM 凭证串号且本次 push 已获准后，单次使用 `git -c credential.helper= -c 'credential.helper=!gh auth git-credential' push ...`。

## Go 与 Android 便携构建排障

- **Go + SQLite**：Windows 下 Go 用 `file:` URI 打开临时 SQLite 库失败时，若 `TMP` / `TEMP` 含未转义 `#`，仅将当前测试进程的 `TMP` / `TEMP` 指向无 `#` 临时目录后重跑。便携 CGO / Zig 工具链先带完整编译链接参数跑真实读写 SQLite 定向用例（`go test -count=1`），Zig 缺标准库头文件时切换完整工具链。
- **Android 无 Studio 便携构建**：便携 JDK 与 `cmdline-tools` 解压至短根目录，只装目标 `platforms` 与 `build-tools`（收尾清理临时解压目录）；国内网络通过临时 `--init-script` 在 `beforeSettings` 阶段将 `google()` 与 `mavenCentral()` 原地替换为阿里云镜像（不改含私有 repository 模块的配置），构建加 `--no-daemon`。
