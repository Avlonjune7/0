# Debian 私有服务与一键安装交付

可信开发机验收、构建 `linux-amd64` 产物并用 Ed25519 签名，不依赖 GitHub Actions 自动发版。Debian 12/13 生产端主动拉取私有 Release，由 `systemd` 托管，不在生产机编译。

## 适用范围

存量升级沿用原部署工具与数据布局。仅新接入或明确获准迁移且满足以下全部条件时，使用 [installer.py](../scripts/installer.py) 与配套模板 [bootstrap.sh](../assets/installer/bootstrap.sh)、[manager.py](../assets/installer/manager.py)。

1. **单进程契约**　单一 `stateless` Linux amd64 ELF 可执行文件，无参启动，兼容 `systemd` `DynamicUser`，读取环境变量 `LISTEN=127.0.0.1:<端口>`。
2. **`health check` 心跳**　就绪后 `GET /api/version` 返回 HTTP `200`，JSON 中 `version` 与 `commit` 均精确匹配签名 manifest（未就绪前不得返回成功）。
3. **私有发行包**　tag `vX.Y.Z` 包含 `<app>-linux-amd64`、`manifest.json`（绑定仓库、版本、40 位 commit SHA、平台、SHA-256、`test=false`）与 `manifest.sig`。
4. **运行目录**　`/opt/<app>/<版本>` 仅放二进制、manifest 与签名，通过原子 `symlink` 切换 `current` 并保留 `previous`（有数据库或持久化状态的服务须另行适配备份、migration 检查与安全恢复，禁用 `stateless` 自动回灌数据库）。

## 本地候选与演练

`init` 仅首次生成 `installer.json`。在项目目录执行，两个输出目录须不存在。`build` 与 `package` 只生成并校验候选，不发布。

```bash
# $tool 指向本技能 scripts/installer.py，$pin 为 Ed25519 公钥 PEM，$key 为项目仓外私钥
python -B "$tool" init --app demo --repo owner/demo --port 8080 --public-key "$pin"
python -B "$tool" build --key "$key" --out public-candidate
python -B "$tool" package --binary "$binary" --version v1.0.0 --commit "$commit" --key "$key" --out private-candidate
```

**`gmk` 容器首次演练**　新接入时在 Linux 开发机 `gmk` 的一次性 Debian 12/13 容器（Docker / Podman，启用 `systemd`）内用合成数据与测试密钥完整演练首装（无授权提示与已授权安装）、重装、并发锁、升级、同版跳过、`health check` 失败自动回切、离线 `rollback` 与卸载恢复，不直接修改 `gmk` 宿主机 `/opt` 与 `/etc/deploy`。

## 授权发布与回读

分别按授权处理两组产物。回读结果分开报告，均不能证明生产已部署。

- **私有发行包**　将 `private-candidate` 三件发布到目标私有仓库对应 tag 的 Release。按 GitHub 发版要求回读，供更新时还须确认 `releases/latest` 指向该版本。
- **公开安装入口**　仅将审查过的无凭据 `<app>`、`<app>-manager.py` 与 `<app>-manager.sig` 从 `public-candidate` 原样放入私有仓 `Avlonjune7/install` 的 `public/`，保留 LF 与原始字节，由 Cloudflare Pages 发布。严禁公开业务二进制、业务源码、私钥或 token。
- **公网回读**　入口 URL 为 `installer.py` 的 `SITE` 加项目名。发布后运行 `python -B "$tool" verify --directory public-candidate --online`，逐件核对 HTTP 200 与完整字节。核对存量兼容入口时用已审查的本地目录并加 `--existing`，绝不用下载件充当信任基准。

## 服务器共享授权与运维命令边界

- **最小权限 PAT 共享**　每台服务器在同一 GitHub 所有者与信任边界内共用一枚带有效期的 `fine-grained PAT`（仅勾选该机所需仓库与 `Contents: read`），保存在 `/etc/deploy/github.token`（`root` 持有，目录 `0700`、文件 `0600`），仅本机部署 manager 读写，严禁传给公开脚本、业务进程、CLI 参数、日志或备份。卸载单个服务保留 `/opt/<app>` 历史数据与共享 token。
- **交付说明与用户生产操作**　`README.md` 顶部「快速安装」仅写系统要求、一条首装命令 `installer=$(curl -qfsS "<公开URL>") && bash -c "$installer"`（交付时填入已回读的完整 URL）、首次隐藏输入 `read-only` PAT 提示及常用管理子命令（`demo status / --version / doctor / logs / start / stop / restart / update / rollback / uninstall`，自动化获准场景传 `--yes`）。域名、`reverse proxy` 与 HTTPS 由用户在宝塔面板自行配置，不自动修改生产配置。
