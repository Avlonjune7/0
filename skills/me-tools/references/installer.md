# Debian 一键安装与管理

交付与授权见[私有服务部署](server-deploy.md)。模板适用 Debian 12/13 amd64、systemd。

## 服务器用户命令

将 `demo` 换项目名；需 root 交互式 Bash，具备 `curl` 与 CA 证书：

```bash
installer=$(curl -qfsS https://get.ktkk.net/demo) && bash -c "$installer"
```

缺授权按提示隐藏输入 GitHub 只读令牌。终端运行 `demo` 开中文菜单，重定向查状态；脚本用子命令（失败返回非零）：

| 用途 | 命令 |
| --- | --- |
| 状态与版本 | `demo status`、`demo --version` |
| 诊断与日志 | `demo doctor`、`demo logs` |
| 服务控制 | `demo start`、`demo stop`、`demo restart` |
| 更新与回滚 | `demo update`、`demo rollback` |
| 卸载 | `demo uninstall`（保留 `/opt/demo`、历史版本与共享授权） |

停止、重启、回滚、卸载需确认（自动化授权后传 `--yes`）。同版重装只验活并启动，卸载后同入口可恢复。

## 选型与骨架契约

1. 先读项目部署契约、更新器、发版脚本与恢复测试；存量项目保留原命令/授权/包格式/签名/数据布局，沿用已接入共享工具。
2. 新项目满足下表才直接用[生成工具](../scripts/installer.py)（[引导](../assets/installer/bootstrap.sh)与[管理器](../assets/installer/manager.py)随技能维护，项目只存公开配置与工具版本）。
3. 多服务、数据库、持久化状态或其他契约沿用项目适配（可复用引导/验签/菜单，显式实现备份、恢复、迁移检查与验活；未实现项不进菜单；禁无状态回滚、禁覆盖在用管理器）。

| 项 | 要求 |
| --- | --- |
| 进程 | 单一无状态 Linux amd64 可执行文件，无参启动，支持 systemd 动态用户，读 `LISTEN=127.0.0.1:端口` |
| 健康 | `GET /api/version` 就绪时返回 200，JSON 的 `version` 与 `commit` 与签名清单一致；未就绪不得返回成功 |
| 私有 Release | `vX.Y.Z` 含 `demo-linux-amd64`、`manifest.json`、`manifest.sig`（绑定仓库、版本、完整提交、平台、SHA-256、`test=false`） |
| 运行目录 | `/opt/demo/<版本>` 仅放程序与清单，原子切 `current` 留 `previous`，拒绝同名服务/命令/未知目录 |

## 工具用法（`installer.py`）

可信开发机用本机 Python、Git 自带 OpenSSL 3（共用脚本内 `OPENSSL`）与 `curl`。`$tool` 指向[生成工具](../scripts/installer.py)，`$pin` 为独立确认 Ed25519 公钥 PEM，`$key` 为仓外私钥；项目已有入口时跳过重复步骤。

```powershell
python -B $tool init --app demo --repo owner/demo --port 8080 --public-key $pin
python -B $tool build --key $key --out public-candidate
```

- 默认配置 `installer.json`（子命令前可 `--config 路径`），输出放忽略目录或仓外。`build` 已校验本地入口、仓库绑定和管理器签名。审查通过后按[一键安装交付](server-deploy.md#一键安装交付)发布，不可用刚下载内容自建信任基准。
- 私有包打包签名（产物禁入公开目录）。`package` 已对清单签名并本地验签，仍需业务验收与 [GitHub Release 校验](server-deploy.md#github-release-校验)。

```powershell
python -B $tool package --binary $binary --version $tag --commit $commit --key $key --out private-candidate
```

- 公网校验（`--online` 逐文件核对 HTTP 与完整字节；存量 Kite 式入口加 `--existing` 以已审查本地文件为基准核对公钥、资产名、签名与 `REPO` 绑定）：

```powershell
python -B $tool verify --directory public-candidate --online
```
