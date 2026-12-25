# Debian 一键安装与管理

交付与授权见[私有服务部署](server-deploy.md)。模板适用 Debian 12/13 amd64、systemd。

## 服务器用户命令

将 `demo` 换成项目名。在具备 `curl` 和 CA 证书的 root 交互式 Bash 里执行。

```bash
installer=$(curl -qfsS https://get.ktkk.net/demo) && bash -c "$installer"
```

缺授权时按提示隐藏输入 GitHub 只读令牌。直接运行 `demo` 时，交互终端打开中文菜单，输入或输出被重定向时查询状态。脚本用子命令并检查退出码，非零表示失败。

| 用途 | 命令 |
| --- | --- |
| 状态与版本 | `demo status`、`demo --version` |
| 诊断与日志 | `demo doctor`、`demo logs` |
| 服务控制 | `demo start`、`demo stop`、`demo restart` |
| 更新与回滚 | `demo update`、`demo rollback` |
| 卸载 | `demo uninstall`（保留 `/opt/demo`、历史版本与共享授权） |

停止、重启、回滚、卸载需确认。已获自动化授权时对指定操作传 `--yes`。已有当前版本时，重装会核验并启动该版本、检查健康状态和启用服务。升级用 `demo update`，卸载后可用同一首装入口恢复。

## 选型与骨架契约

先核对部署契约、更新器、发版脚本与恢复测试。

- 存量项目沿用已有共享工具，保留原命令、授权、包格式、签名和数据布局。
- 新项目满足下表全部条件才直接用[生成工具](../scripts/installer.py)。[引导](../assets/installer/bootstrap.sh)与[管理器](../assets/installer/manager.py)随技能维护，项目只存公开配置和工具版本。
- 多服务、数据库、持久化状态或其他契约需要项目适配。可复用引导、验签和菜单，另行实现备份、恢复、迁移检查和验活。未实现项不进菜单，禁用无状态回滚，不覆盖在用管理器。

| 项 | 要求 |
| --- | --- |
| 进程 | 单一无状态 Linux amd64 可执行文件，无参启动，支持 systemd 动态用户，读 `LISTEN=127.0.0.1:端口` |
| 健康 | `GET /api/version` 就绪时返回 200，JSON 的 `version` 与 `commit` 与签名清单一致；未就绪不得返回成功 |
| 私有 Release | `vX.Y.Z` 含 `demo-linux-amd64`、`manifest.json`、`manifest.sig`（绑定仓库、版本、完整提交、平台、SHA-256、`test=false`） |
| 运行目录 | `/opt/demo/<版本>` 仅放程序与清单，原子切 `current` 留 `previous`，拒绝同名服务/命令/未知目录 |

## 工具用法（`installer.py`）

可信开发机使用本机 Python、Git 自带的 OpenSSL 3（脚本内的 `OPENSSL`）与 `curl`。项目已有入口时跳过重复步骤。

- `$tool` 指向[生成工具](../scripts/installer.py)，`$pin` 指向独立确认的 Ed25519 公钥 PEM，`$key` 指向仓外私钥。
- 默认配置为 `installer.json`，可在子命令前加 `--config 路径`。输出放忽略目录或仓外。`--out` 指向尚不存在的目录，父目录须已存在。

### 生成公开入口

```powershell
python -B $tool init --app demo --repo owner/demo --port 8080 --public-key $pin
python -B $tool build --key $key --out public-candidate
```

`build` 生成引导、管理器和签名，核对本地入口、仓库绑定与管理器签名。审查通过后按[一键安装交付](server-deploy.md#一键安装交付)发布。

### 生成私有包

`$binary` 是已验收的二进制文件，`$tag` 是 `vX.Y.Z`，`$commit` 是完整提交哈希。产物禁止放入公开目录。

```powershell
python -B $tool package --binary $binary --version $tag --commit $commit --key $key --out private-candidate
```

`package` 对清单签名并本地验签。业务验收与 [GitHub Release 校验](server-deploy.md#github-release-校验)另计。

### 公网回读

```powershell
python -B $tool verify --directory public-candidate --online
```

`--online` 核对三个公开文件的 HTTP 状态与完整字节，不执行安装。存量 Kite 式入口加 `--existing`，以已审查的本地文件为基准核对公钥、资产名、签名和 `REPO` 绑定。不能用刚下载的内容建立信任基准。
