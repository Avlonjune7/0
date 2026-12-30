# Linux `gmk` 本机验收、命令行与交叉构建排障

## 本机与容器隔离验收

已有明确项目验收命令时直接跑项目入口，复用既有有效 build cache。

- **常规编译测试与干净 commit 快照**：项目位于 `~/project`；一次性运行态验证在 `/tmp` 下建独立目录并绑定 `127.0.0.1` 空闲高端口，收尾清理本次新建资源。需排除当前未提交改动单独核验指定版本时，无需 Git 历史用 `git archive <rev> | tar -x -C "$tmp"`，依赖 `.git` 历史用 `git worktree add --detach "$tmp" <rev>`（收尾 `git worktree remove --force "$tmp"`）。Python 依赖统一用 `uv venv --python /usr/bin/python3 .venv` 或 `python3 -m venv .venv` 在项目内隔离，不动系统 Python 与 `~/.local/share/agent-workstation` 内置运行时。
- **破坏性系统与 `systemd` 演练**：涉及 `root`、系统级 `systemd`、`/opt` 或 `apt` 时，在无特权 Podman / Docker 一次性容器内隔离执行，不污染宿主机常驻服务，不连接远端生产机。
- **本机专用工具与提权红线**：`~/.local/bin` 提供 `devfast`（按可用内存分配 C++ 并发，上限 16 路）、`cpu-run <命令>`（单重算任务吃满逻辑核）、`project-check <目录>`（Ruff + Biome 静态检查，仅可信项目加 `--test`）、`project-snapshot`、`snapshot-test`、`workstation-health --headless`、`gpu-mp4` 与 `local-ai`（禁传凭据或私密配置）。日常开发只用普通账户；仅当会话获准完整访问且确需管理员时，先读取本机 `hostname` 与 `/proc/sys/kernel/random/boot_id`，再用 `ssh -o BatchMode=yes -o StrictHostKeyChecking=yes gmk-self 'hostname && cat /proc/sys/kernel/random/boot_id && id -u'` 核对主机名与 `boot_id` 一致且 UID 为 `0`，任一项不符立即停止提权。

## Shell 命令行与打包测量

- **工具路径**：优先走 `~/.config/shell/path.sh` 注入的 `~/.local/bin`、`~/.local/share/pnpm` 与 `~/go/bin`（Node 按 `lockfile` 选 `npm` 或 `pnpm`）。
- **截取日志保留真实 `exit code`**：Bash 开启 `set -o pipefail`；对结束前需要清理临时文件或刷盘的上游进程，禁直接 `| head` 触发 `SIGPIPE` 提前终止收尾，改写临时日志文件或读完流后再截取预览与真实 `exit code`。
- **归档打包与进程资源测量**：`.tar.gz` 显式设可执行文件 `0755`、普通文件 `0644`、`uid=gid=0`；`.zip` 统一用 `/` 相对路径，两类发行包均排除私有路径与越界链接。耗时基准对比使用 `hyperfine`；测量子进程 CPU 秒数与峰值 RSS 使用 `/usr/bin/time -v -- <命令>`。修改全局 Git 配置前先用 `git config --show-origin --get <键>` 记录原值。

## Git 接入与多账号凭证

- **按需初始化与 ignore 分工**：确认独立且无上级仓库后才运行 `git -C <根> init -b main`（不改全局身份、不自动建首 commit）。`.tmp/`、`.artifacts/`、依赖 cache、本机 `.env`、`/PRIVATE.md`、`/ssh.md` 与运行数据写入根 `.gitignore`；本机草稿 `.specs/` 与 `.handoff/` 先用 `git check-ignore -q` 检查，未忽略时写入 `git rev-parse --git-path info/exclude`。
- **多 GitHub 账号推送串号**：多账号环境下 push 私有仓报 `Repository not found` 时，先查 `gh auth status` 与 remote 地址；确认是凭证串号且本次 push 已获准后，单次使用 `git -c credential.helper= -c 'credential.helper=!gh auth git-credential' push ...`。

## Go 交叉编译与 Android 无头构建

- **Go CGO 与静态交叉编译**：复用本机 `~/.local/bin` 已预置的 `gcc`/`clang`/`ccache`、Linux 静态工具链（`x86_64-linux-musl-gcc`、`aarch64-linux-musl-cc`）与 Windows 交叉工具链（`x86_64-w64-mingw32-gcc`）；涉及 CGO（如 SQLite）变更时实跑真实读写定向用例（`go test -count=1`）。
- **Android 无头构建**：复用本机 `~/.local/bin` 已预置的 `java`、`javac` 与 `gradle`；缺 Android SDK 时在 `/tmp` 按需拉取 `cmdline-tools` 仅装目标 `platforms` 与 `build-tools`（收尾清理临时目录）。国内网络通过临时 `--init-script` 在 `beforeSettings` 阶段将 `google()` 与 `mavenCentral()` 原地替换为阿里云镜像（不改含私有 repository 模块的配置），构建加 `--no-daemon`。
