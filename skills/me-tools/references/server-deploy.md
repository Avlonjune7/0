# 服务器部署与升级

## 常规约定

- 个人生产服务器为 Debian 12/13（`linux-amd64`），已装宝塔、Nginx 与常规运行时（如 Node.js），采用 `systemd` 托管、宝塔做 Nginx 反代与 SSL；部署指令不重复装机，优先给整段可复制命令（不留中文占位符，用 `ls -t ... | head -n1` 选最新产物），仅在项目用 Docker 或明确要求时检查容器。
- `systemd` 启用 `DynamicUser=yes` + `StateDirectory` 时，以 `root` 离线恢复或替换数据目录文件后，须执行 `chown -R --reference=<目录>/ <目录>/` 还原动态用户属主再启动。
- 用户说“更新”或服务已在运行时，只给现有实例升级步骤（上传校验、备份、替换、重启、验证与回滚），不重复首次装机流程。
- 优先复用打包命令。重复的构建、附件归集和校验和生成收进项目脚本，README 给出一条命令。
- 通过 Releases 更新的项目，用户要求推送功能改动时，同步发正式版、上传产物与校验和，并按更新命令选版、回下载校验。纯文档只推源码；先前禁发版的范围不清时，在推送当轮问清。节点升级异常时，按节点核对目标版本、下载字节、失败回报及重连版本。
- 手动上传与升级统一收口到 `/root/deploy/`（`incoming/` 放上传包、`work/` 放解压校验临时文件、`backups/<项目名>/` 放备份），不散落 `/root` 或 `/tmp`；升级脚本自动清理 `work/` 与已安装压缩包，每项目仅留最近 2 份回滚备份。
- 发布版本取当前提交上的 Git Tag，未打 Tag 时用 `dev-<短SHA>`。构建时注入版本、提交号和构建时间。Web 服务通过 `GET /api/version` 提供当前版本，CLI 通过 `--version` 展示。需要更新提醒时，由后端定时查询并缓存 Releases；查询失败不影响服务。
- 单机默认用部署脚本或 CI 更新。多节点或有明确需求时再做在线更新，不做进程内热补丁。更新包须核验来源，并与可信渠道提供的 SHA-256 比对。原子替换前保留旧版；涉及数据库迁移时先备份，确认旧版可读迁移后的数据，再启用验活失败自动回滚。多节点先更新一台，验活通过再分批推广。

## 私有仓 deploy.sh

- **适用范围**：个人私有仓库 GitHub Releases 首次部署与升级统一用 `/root/deploy/deploy.sh`（`0700`，软链 `/usr/local/bin/deploy`）；日常执行 `deploy <项目> [latest|<tag>|--force|rollback|backups]`。
- **拉取与依赖**：Linux 不装 `gh`，拉取脚本与私有附件均用 `curl`；更新或补装从 Secret Gist `https://gist.githubusercontent.com/Avlonjune7/fa97a788a78c759754d32aa9ad0c6ae7/raw/deploy.sh` 拉取（不写入仓库文档）。
- **首次部署**：用 `bash -euo pipefail <<'SCRIPT'` 包裹整段初始化命令（禁在交互式 SSH 顶层裸写 `set -e` 防断连），先按需补装 `deploy.sh` 再建用户/env/`systemd` 并调 `deploy <项目>`，不另写手动上传/回滚步骤。
- **配置与机制**：项目配置放 `/root/deploy/env/<项目>.env`（`root` 持有、`0600`/`0400`，单仓 `Contents: read` PAT）；支持 `binary` 与 `release_dir`（`ENTRYPOINT` 补 `0755`、`current` 须为软链并用 `mv -Tf` 切换），具备 `flock` 锁、SHA-256 校验、验活写状态、轮换备份、失败自动回滚（`AUTO_ROLLBACK=0` 可关）及断网离线回滚。
