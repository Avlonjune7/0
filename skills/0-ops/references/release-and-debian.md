# 发布范围、GitHub Releases 与 Debian 私有服务交付

## 发布范围与 GitHub Release 校验

按项目约定与本次已获授权的范围确定终点（默认在本机完成构建与已授权发布；仅当用户要求或缺少必要证据时等待远端 CI，网络超时先回读远端状态再决定限次重试）：

- **靠 Releases 更新的项目仅推代码**：核对目标分支后，预览与推送**都必须带 `--no-follow-tags`**，防止误推本地标签触发版本混淆；回读远端分支提交一致即结束。
- **正式发版与零下载摘要校验**：从已验收的干净提交打正式标签、签名并发布后，读取 [GitHub Release API](https://docs.github.com/en/rest/releases/releases#get-a-release-by-tag-name) 核对目标仓库、非草稿正式状态、标签指向的完整提交哈希及全部 `assets`（含清单与签名文件）：
  - **元数据与 `digest`（`sha256:...`）均匹配本地已验收文件**：直接复用本地摘要判定通过，**零附件下载**，不留多余副本。
  - **单个附件缺少远端 `digest`**：仅流式读取该缺失摘要的附件计算 SHA-256 与本地比对，不落盘整个发行包（确需落盘演练时使用自动回收临时目录）。
  - **附件缺失、重名、`state` 未完成或摘要不符**：如实报告差异与影响，严禁报通过（注：发布端校验不替代安装端验签与摘要核验）。

## Debian 私有服务与一键安装交付

可信开发机负责验收、构建 `linux-amd64` 产物、Ed25519 签名并发布到私有 GitHub Releases（不依赖 GitHub Actions 自动构建发版）；Debian 12/13 生产服务器由 `systemd` 托管主动拉取，不在生产机编译。

### 选型契约与骨架工具（`installer.py`）

存量项目沿用既有部署工具与数据布局，不借普通升级擅自迁移安装器。新接入或明确获准迁移、且满足以下全部无状态条件的服务，使用本包自带的 [installer.py](../scripts/installer.py)（配套模板 [bootstrap.sh](../assets/installer/bootstrap.sh) 与 [manager.py](../assets/installer/manager.py)）：
1. **单进程契约**：单一无状态 Linux amd64 ELF 可执行文件，无参启动，兼容 `systemd` 动态用户，读取环境变量 `LISTEN=127.0.0.1:<端口>`。
2. **健康心跳**：就绪后 `GET /api/version` 返回 HTTP `200`，JSON 中 `version` 与 `commit` 均精确匹配签名清单（未就绪前不得返回成功）。
3. **私有发行包**：标签 `vX.Y.Z` 包含 `<app>-linux-amd64`、`manifest.json`（绑定仓库、版本、40 位提交哈希、平台、SHA-256、`test=false`）与 `manifest.sig`。
4. **运行目录**：`/opt/<app>/<版本>` 仅放二进制与清单，通过原子软链切换 `current` 并保留 `previous`（有数据库或持久化状态的服务须另行适配备份、迁移检查与安全恢复，禁用无状态自动回灌数据库）。

```powershell
# $tool 指向本技能 scripts/installer.py，$pin 为 Ed25519 公钥 PEM，$key 为项目仓外私钥
python -B $tool init --app demo --repo owner/demo --port 8080 --public-key $pin
python -B $tool build --key $key --out public-candidate
python -B $tool package --binary $binary --version v1.0.0 --commit $commit --key $key --out private-candidate
python -B $tool verify --directory public-candidate --online
```

- **公开入口与公网回读**：私有仓 `Avlonjune7/install` 的 `public/<app>` 由 Cloudflare Pages 发布至 `https://get.ktkk.net/<app>`。只允许放入审查过的无凭据引导脚本、公开管理器与签名（保留 LF 与原始字节），**严禁把业务二进制、源码、私钥或令牌放入公开目录**。发布后用 `verify --online` 逐件回读 HTTP 200 与完整字节（存量兼容入口核对加 `--existing`，绝不用刚下载的文件充当信任基准）。
- **WSL 2 首次演练**：新接入时在本机 WSL 2 `Debian` 用合成数据与测试密钥完整演练首装（无授权提示与已授权安装）、重装、并发锁、升级、同版跳过、健康检查失败自动回切、离线回滚与卸载恢复。

### 服务器共享授权与运维命令边界

- **最小权限 PAT 共享**：每台服务器在同一 GitHub 所有者与信任边界内共用一枚带有效期的 fine-grained PAT（仅勾选该机所需仓库与 `Contents: read`），保存在 `/etc/deploy/github.token`（`root` 持有，目录 `0700`、文件 `0600`），仅本机部署管理器读写，严禁传给公开脚本、业务进程、命令行参数、日志或备份。卸载单个服务保留 `/opt/<app>` 历史数据与共享令牌。
- **交付说明与用户生产操作**：README 顶部「快速安装」仅写系统要求、一条首装命令 `installer=$(curl -qfsS https://get.ktkk.net/demo) && bash -c "$installer"`、首次隐藏输入只读 PAT 提示及常用管理子命令（`demo status / --version / doctor / logs / start / stop / restart / update / rollback / uninstall`，自动化获准场景传 `--yes`）。域名、反向代理与 HTTPS 由用户在宝塔面板自行配置，不自动修改生产配置，也不在 README 堆砌宝塔教程。
