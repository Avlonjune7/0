# 发布范围、GitHub Releases 与 Debian 私有服务交付

## 发布范围与 GitHub Release 校验

默认在本机完成 build 与已授权发布；仅当用户要求或缺少必要证据时等待远端 CI（网络超时先回读远端状态再限次退避重试）：

- **靠 Releases 更新的项目仅推代码**：核对目标分支后，预览与 `git push` **都必须带 `--no-follow-tags`**，防止误推本地 tag 触发版本混淆；回读 remote 分支 commit 一致即结束。
- **正式发版与零下载 `digest` 校验**：从已验收的干净 commit 打正式 tag、签名并发布后，读取 [GitHub Release API](https://docs.github.com/en/rest/releases/releases#get-a-release-by-tag-name) 核对目标仓库、非 draft 正式状态、tag 指向的完整 commit SHA 及全部 `assets`（含 manifest 与 `.sig` 签名文件）：
  - **优先零下载比对**：API 已返回 `sha256:...` `digest` 时直接与本地产物 SHA-256 比对，不重复拉取大体积安装包；仅 `digest` 为空时下载流式计算摘要。
  - **附件缺失、重名、`state` 未完成或摘要不符**：如实报告差异与影响，严禁报通过（注：发布端校验不替代安装端验签与摘要核验）。

## Debian 私有服务与一键安装交付

可信开发机负责验收、构建 `linux-amd64` 产物、Ed25519 签名并发布到私有 GitHub Releases（不依赖 GitHub Actions 自动构建发版）；Debian 12/13 生产服务器由 `systemd` 托管主动拉取，不在生产机编译。

### 目录、签名与原子发布流

1. **项目配置与签名材料**：项目根 `installer.json` 固定应用名、`owner/repo`、健康检查端口与 Ed25519 公钥 PEM；签名私钥存于项目仓外本机安全目录。
2. **渲染器与模板**：使用本技能自带 [installer.py](../scripts/installer.py) 渲染 [bootstrap.sh](../assets/installer/bootstrap.sh) 与独立管理端 [manager.py](../assets/installer/manager.py)（内嵌公钥指纹校验）。
3. **私有发行包**：tag `vX.Y.Z` 包含 `<app>-linux-amd64`、`manifest.json`（绑定仓库、版本、40 位 commit SHA、平台、SHA-256、`test=false`）与 `manifest.sig`。
4. **运行目录**：`/opt/<app>/<版本>` 仅放二进制与 manifest，通过原子 `symlink` 切换 `current` 并保留 `previous`（有数据库或持久化状态的服务须另行适配备份、migration 检查与安全恢复，禁用 `stateless` 自动回灌数据库）。

```powershell
# $tool 指向本技能 scripts/installer.py，$pin 为 Ed25519 公钥 PEM，$key 为项目仓外私钥
python -B "$tool" init --app demo --repo owner/demo --port 8080 --public-key "$pin"
python -B "$tool" build --key "$key" --out public-candidate
python -B "$tool" package --binary "$binary" --version v1.0.0 --commit "$commit" --key "$key" --out private-candidate
python -B "$tool" verify --directory public-candidate --online
```

- **公开入口与公网回读**：私有仓 `Avlonjune7/install` 的 `public/<app>` 由 Cloudflare Pages 发布至 `https://get.ktkk.net/<app>`。只允许放入审查过的无凭据 bootstrap 脚本、公开 manager 与签名（保留 LF 与原始字节），**严禁把业务二进制、源码、私钥或 token 放入公开目录**。发布后用 `verify --online` 逐件回读 HTTP `200` 与完整字节（存量兼容入口核对加 `--existing`，绝不用刚下载的文件充当信任基准）。

### 服务器共享授权与运维命令边界

- **最小权限 PAT 共享**：每台服务器在同一 GitHub 所有者与信任边界内共用一枚带有效期的 `fine-grained PAT`（仅勾选该机所需仓库与 `Contents: read`），保存在 `/etc/deploy/github.token`（`root` 持有，目录 `0700`、文件 `0600`），仅本机部署 manager 读写，严禁传给公开脚本、业务进程、CLI 参数、日志或备份。卸载单个服务保留 `/opt/<app>` 历史数据与共享 token。
- **交付说明与用户生产操作**：`README.md` 顶部「快速安装」仅写系统要求、一条首装命令 `installer=$(curl -qfsS https://get.ktkk.net/demo) && bash -c "$installer"`、首次隐藏输入 `read-only` PAT 提示及常用管理子命令（`demo status / --version / doctor / logs / start / stop / restart / update / rollback / uninstall`，自动化获准场景传 `--yes`）。域名、`reverse proxy` 与 HTTPS 由用户在宝塔面板自行配置，不自动修改生产配置。
