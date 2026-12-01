# 服务器部署与升级

## 常规约定

- 个人生产服务器为 Debian 12/13（`linux-amd64`），已装宝塔、Nginx 与常规运行时（如 Node.js），采用 `systemd` 托管、宝塔做 Nginx 反代与 SSL；部署指令不重复装机，优先给整段可复制命令（不留中文占位符，用 `ls -t ... | head -n1` 选最新产物），仅在项目用 Docker 或明确要求时检查容器。
- `systemd` 启用 `DynamicUser=yes` + `StateDirectory` 时，以 `root` 离线恢复或替换数据目录文件后，须执行 `chown -R --reference=<目录>/ <目录>/` 还原动态用户属主再启动。
- 用户说“更新”或服务已在运行时，只给现有实例升级步骤（上传校验、备份、替换、重启、验证与回滚），不重复首次装机流程。
- 优先复用打包命令。重复的构建、附件归集和校验和生成收进项目脚本，README 给出一条命令。
- 通过 GitHub Releases 更新的项目，推送影响运行或部署的改动时，同步发布对应提交的正式 Release，上传产物和校验和。按现有更新命令的版本选择方式核实能获取新版，并回下载附件校验后再报告完成。纯文档改动默认只推源码。
- 手动上传与升级统一收口到 `/root/deploy/`（`incoming/` 放上传包、`work/` 放解压校验临时文件、`backups/<项目名>/` 放备份），不散落 `/root` 或 `/tmp`；升级脚本自动清理 `work/` 与已安装压缩包，每项目仅留最近 2 份回滚备份。

## 私有仓 deploy.sh

- **适用范围**：个人私有仓库 GitHub Releases 首次部署与升级统一用 `/root/deploy/deploy.sh`（`0700`，软链 `/usr/local/bin/deploy`）；日常执行 `deploy <项目> [latest|<tag>|--force|rollback|backups]`。
- **脚本更新与拉取**：仅更新脚本本身时从 Secret Gist `https://gist.githubusercontent.com/Avlonjune7/fa97a788a78c759754d32aa9ad0c6ae7/raw/deploy.sh` 手动拉取（公开仓无需走 Gist）；Linux 服务器不装 `gh`，首次获取脚本与下载私有 Release 附件均用 `curl` 携带只读 PAT 调 GitHub API。
- **首次部署**：直接给一段一键初始化命令块（建用户/目录/env/`systemd` 后调用 `deploy <项目>`），不另写手动上传 ZIP 或重复的手动升级/回滚流程；仓库文档不写入 Secret Gist 地址。
- **配置与机制**：项目配置放 `/root/deploy/env/<项目>.env`（`root` 持有、`0600`/`0400`，单仓 `Contents: read` PAT）；支持 `binary` 与 `release_dir`（`ENTRYPOINT` 补 `0755`、`current` 须为软链并用 `mv -Tf` 切换），具备 `flock` 锁、SHA-256 校验、验活写状态、轮换备份、失败自动回滚（`AUTO_ROLLBACK=0` 可关）及断网离线回滚。
