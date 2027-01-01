# Linux `gmk` 本机验收、命令行与交叉构建排障

## 本机与容器隔离验收

- 项目放在 `~/project`，Python 用项目内 `.venv`，不动系统 Python 或 `~/.local/share/agent-workstation` 内置运行时。一次性自测在 `/tmp` 独立目录运行，绑定 `127.0.0.1` 空闲高端口，结束后清理本次新建资源。
- 涉及 `root`、系统级 `systemd`、`/opt` 或 `apt` 的演练用无特权 Podman / Docker 一次性容器，不改宿主常驻服务，不连生产机。
- **本机工具**　`~/.local/bin` 提供 `devfast`（按可用内存分配 C++ 并发，上限 16 路）、`cpu-run <命令>`（单个重算任务用全核）、`project-check <目录>`（Ruff + Biome，仅可信项目加 `--test`）、`project-snapshot`、`snapshot-test`、`workstation-health --headless`、`gpu-mp4` 与 `local-ai`（禁传凭据或私密配置）。
- **提权**　日常用普通账户。仅当会话获准完整访问且确需管理员时，先读本机 `hostname` 和 `/proc/sys/kernel/random/boot_id`，再运行 `ssh -o BatchMode=yes -o StrictHostKeyChecking=yes gmk-self 'hostname && cat /proc/sys/kernel/random/boot_id && id -u'`。主机名和 `boot_id` 必须与本机一致，且 UID 为 `0`，任一项不符立即停止提权。

## Shell 命令行与打包测量

- 优先用 `~/.config/shell/path.sh` 注入的 `~/.local/bin`、`~/.local/share/pnpm` 和 `~/go/bin`。
- Bash 开启 `set -o pipefail`。上游需清理或刷盘时禁直接 `| head`，避免 `SIGPIPE` 中断收尾。先写临时日志或读完流，再截取预览并报告真实退出码。
- 发行包排除私有路径与越界链接。`.tar.gz` 显式设可执行文件 `0755`、普通文件 `0644`、`uid=gid=0`，`.zip` 用 `/` 分隔的相对路径。
- Git 钩子只查候选提交路径。gmk 发布归档前另跑 `~/.local/share/agent-workstation/0/bin/git-guard.py --archive <归档...>` 检查 tar/zip 条目及链接路径，另查包内敏感内容。勿让项目依赖本机脚本。
- 耗时用 `hyperfine`，子进程 CPU 秒数与峰值 RSS 用 `/usr/bin/time -v -- <命令>`。

## Git 接入与多账号凭证

- 仅为无上级仓库的独立项目按需初始化 `main`，不改全局身份、不自动建首 commit。根 `.gitignore` 排除 `/PRIVATE.md`、`/ssh.md`，本机草稿用 `git rev-parse --git-path info/exclude` 指向的文件排除。
- 私有仓 push 报 `Repository not found` 时先查 `gh auth status` 与 remote。确认凭证串号且已获准 push 后，单次使用 `git -c credential.helper= -c 'credential.helper=!gh auth git-credential' push ...`。

## Go 交叉编译与 Android 无头构建

- **Go**　按目标复用预装的 `gcc`、`clang`、`ccache`、`x86_64-linux-musl-gcc`、`aarch64-linux-musl-cc` 和 `x86_64-w64-mingw32-gcc`。CGO（如 SQLite）变更实跑读写用例（`go test -count=1`）。
- **Android**　复用预装的 `java`、`javac` 和 `gradle`，构建加 `--no-daemon`。缺 SDK 时在 `/tmp` 临时安装 `cmdline-tools` 和目标 `platforms`、`build-tools`，用后清理。国内网络用临时 `--init-script` 在 `beforeSettings` 将 `google()` 与 `mavenCentral()` 原地替换为阿里云镜像，跳过含私有仓库的模块。
