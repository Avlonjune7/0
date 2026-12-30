# Windows 本机验收、命令行与便携构建排障

## Windows 本机隔离验收

本节 `dev` 约定仅适用于这台 Windows 开发机的 `D:\project`（原生 Linux 主机或已有明确项目验收命令时直接跑项目入口，不套用 Windows `dev`）。

- **查找入口与判断覆盖**：项目未写明验收命令时先运行 `dev plan`，确认覆盖项匹配需求后再运行 `dev verify` 或专项；若当前进程 `PATH` 找不到 `dev`，直接调用 `fallback` 路径 `D:\code\envs\bin\dev.cmd`（仅工具本身异常时才跑 `dev doctor --deep`，不在缺 `PATH` 时盲目深查系统）。
- **全核满血并发**：本机编译、测试与 `dev` 调度默认直取全部逻辑处理器满并发运行，不预留桌面流畅度余量，禁止人为压低 `-j`、`-p`、`GOMAXPROCS` 或测试 worker 数（仅在被测外部资源不支持并发或内存受限时按实际瓶颈控制）。
- **证据复用判据**：runtime、解析库或配置变更后，按测试用例的实际依赖链路判断上次结果能否复用——重验受影响的 runtime、解析层与下游入口，影响边界不清时直接跑总验收（不能仅凭文件时间戳、`exit code` `0` 或同名产物宣称可复用）。
- **三类隔离手段**：
  - **隔离未提交改动、仅验指定 commit**：无需 Git 历史时用 `dev run --snapshot <版本> -- <命令>`；被测任务依赖 `.git` 历史时改用 `dev run --checkout <版本> -- <命令>`。
  - **一次性构建、解包或浏览器 profile**：使用 `dev run -- <命令>` 或 `dev verify` 自动回收的 `TEMP` / `DEV_TEMP`；需要长期留存的正式发行包放 `D:\code\releases\<项目>\<版本>`。
  - **验证 Linux 构建、运行态与 `systemd` 脚本**：通过 SSH 连接局域网 Linux 开发机 `gmk`（Debian 13 x86-64 完整开发环境，具备 Go / Node / Python / Docker / Podman；连接凭据走本机配置或会话授权，严禁写入仓库）。常规 Linux 编译与运行态测试在 `gmk` 的 `/tmp` 下创建独立任务目录并绑定 `127.0.0.1` 空闲高端口与合成数据，收尾（含失败退出）仅清理本次新建资源；涉及 `root`、系统级 `systemd`、`/opt` 或 `apt` 的破坏性演练在 `gmk` 的一次性容器（Docker / Podman）内隔离执行，不污染 `gmk` 宿主机常驻服务，也不连接远端生产机。

## PowerShell 命令行与打包测量

- **工具安装与 `PATH`**：安装 CLI 工具优先用 WinGet；可自选目录的便携工具放 `D:\code\cli\<工具名>`。找不到命令时对比当前进程、用户与系统 `PATH`，重点检查 `D:\code\cli` 与 `D:\code\Portable\User`（临时补 `PATH` 只改当前进程）。配置 `pnpm` 时在目标终端与项目目录分别核对 `packageManager`、`pnpm --version` 与 `pnpm store path`。
- **PowerShell 7 常见陷阱**：
  - **依赖链短路**：有先后依赖的原生命令用 `&&` 或逐条检查 `$LASTEXITCODE`（分号 `;` 仅顺序执行，不会遇错即停）。
  - **截取前几行日志保留真实 `exit code`**：在 `pipe` 末端必须加 `-Wait`（例如 `<命令> | Select-Object -First 10 -Wait`）并紧接保存 `$LASTEXITCODE`。缺少 `-Wait` 会在读满前 N 行后提前关闭 `pipe` 终止上游进程，导致收尾清理丢失与假 `exit code`。
  - **脚本策略与长路径解压**：执行策略拦截 `.ps1` 时改调对应 `.cmd`（如 `pnpm.cmd`）；解压可能超 `MAX_PATH` 的深层归档时选短根目录并用 `tar.exe -xf`；Codex CLI 非交互执行用 `codex.cmd exec -C "<项目根>"`；打开可见交互终端用 `wt.exe -d "<目录>" pwsh -NoExit -Command "..."`。
- **跨平台打包与进程资源测量**：
  - 跨平台 `.zip` 统一用 `/` 相对路径，核实入口层级并排除所有私有路径；Linux `.tar.gz` 显式设置可执行文件 `0755`、普通文件 `0644`、`uid=gid=0`。
  - 测量 `direct_child`（仅直接子进程，不含孙进程）的 CPU 秒数与峰值 RSS：运行 `python -B <技能目录>/scripts/measure.py -- <可执行文件> [参数...]`（脚本见 [measure.py](../scripts/measure.py)，`stdout` 与 `exit code` 原样透传，从 `stderr` 末行 JSON 读取 `cpu_sec` 与 `peak_rss_bytes`，仅在 `measurement_ok` 为 `true` 时引用数值）。
- **Windows 在线自更新与长路径**：升级与 `rollback` 共用 EXE 原子替换逻辑，仅对旧进程退出瞬间的 `ACCESS_DENIED`、`SHARING_VIOLATION`、`LOCK_VIOLATION` 限时重试，超时保留原始错误，并用真实文件锁 handle 与子进程实测升级和 `rollback`。修改全局 Git 配置（如 `core.quotepath false`、`core.longpaths true`）前先用 `git config --show-origin --get <键>` 记录原值；系统注册表 `LongPathsEnabled` 需管理员权限与明确授权。

## Git 接入与多账号凭证

1. **识别仓库边界**：用 `git -C <目录> rev-parse --show-toplevel` 判断是否已处于上级仓库或 `worktree`（属于上级仓则直接复用，不建嵌套子仓；命令报错时先区分无仓库、权限不足与 `.git` 损坏）。
2. **按需初始化与 ignore 分工**：确认独立且无仓库后才运行 `git -C <根> init -b main`（不改全局身份、不自动建首 commit）。`.tmp/`、`.artifacts/`、依赖 cache、本机 `.env`、`/PRIVATE.md`、`/ssh.md` 与运行数据写入根 `.gitignore`；本机草稿 `.specs/` 与 `.handoff/` 先用 `git check-ignore -q` 检查，尚未忽略时写入 `git rev-parse --git-path info/exclude`。发现敏感文件已被 `tracked` 时只报路径，不读内容、不擅改历史。
3. **多 GitHub 账号推送串号**：获准连接 remote 时用 `git ls-remote` 验连通性，不覆盖既有同名 remote。多账号环境下 push 私有仓报 `Repository not found` 时，先查 `gh auth status` 与 remote 地址；确认是 GCM 凭证串号且本次 push 已获授权后，单次使用 `git -c credential.helper= -c 'credential.helper=!gh auth git-credential' push ...`。

## Go 与 Android 便携构建排障

- **Go + SQLite**：
  - Windows 下 Go 用 `file:` URI 打开临时 SQLite 库报失败时，检查 `TMP` / `TEMP` 路径是否含未转义的 `#`；若是，仅将当前测试进程的 `TMP` / `TEMP` 指向无 `#` 的可写临时目录后原命令重跑。
  - 使用便携 CGO / Zig 工具链时，先带本轮完整编译链接参数跑真实读写 SQLite 的定向用例（`go test -count=1`），通过后再跑全量测试（Zig 缺标准库头文件时切换完整工具链）。交叉编译 Debian 目标前先核实服务器架构，平台环境变量仅作用于该次 build 进程。
- **Android 无 Studio 便携构建**：将便携 JDK 与 `cmdline-tools` 解压至短根目录，按需只装目标 `platforms` 与 `build-tools`（用完清理本次临时解压目录）；国内网络通过临时 `--init-script` 在 `beforeSettings` 阶段将 `google()` 与 `mavenCentral()` 原地替换为阿里云镜像（不用 `settingsEvaluated` 追加，也不强改含私有 repository 模块的配置），构建加 `--no-daemon`。
