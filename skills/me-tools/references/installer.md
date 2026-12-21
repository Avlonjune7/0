# Debian 一键安装与管理

交付与授权遵循[私有服务部署](server-deploy.md)。模板适用于 Debian 12/13 amd64、systemd。

## 给服务器用户

将 demo 换成项目名。要求 root 在交互式 Bash 中执行，已有 curl 和 CA 证书。

```bash
installer=$(curl -qfsS https://get.ktkk.net/demo) && bash -c "$installer"
```

首次缺授权时按提示隐藏输入 GitHub 只读令牌。新骨架中，`demo` 在终端打开中文菜单，重定向时查询状态。脚本直接用子命令，失败时返回非零。

| 用途 | 命令 |
|---|---|
| 状态与版本 | `demo status`、`demo --version` |
| 诊断与最近日志 | `demo doctor`、`demo logs` |
| 服务控制 | `demo start`、`demo stop`、`demo restart` |
| 更新与切回上个版本 | `demo update`、`demo rollback` |
| 移除服务和命令 | `demo uninstall`，保留 /opt/demo、历史版本和共享授权 |

停止、重启、回滚、卸载需确认。自动化明确授权后对指定动作传 `--yes`。同版重跑首装只验证并启动已有版本。卸载后用同一入口可恢复原版。

## 选用项目实现

1. 先读项目的部署契约、更新器、发版脚本和恢复测试。存量安装保留原命令语义、授权、包格式、签名及数据布局。已接入共享工具时沿用它，未放行的试点不能替代项目入口。
2. 新项目仅当满足下表时直接用[生成工具](../scripts/installer.py)。其[引导](../assets/installer/bootstrap.sh)与[管理器](../assets/installer/manager.py)随技能维护，项目保存公开配置和受验收的工具版本，避免逐项目复制整套源码。
3. 多服务、数据库、持久化状态、静态包或其他契约沿用项目适配。可复用引导、验签与菜单逻辑，显式实现项目的备份、恢复、迁移兼容检查和验活。没有实现的操作不进菜单。禁止套用无状态回滚，禁止覆盖在用的安装管理器。

| 新骨架约定 | 要求 |
|---|---|
| 进程 | 单个无状态 Linux amd64 可执行文件，无参数启动，支持 systemd 动态用户，读取环境变量 `LISTEN=127.0.0.1:端口` |
| 健康 | 本机 `GET /api/version` 就绪时返回 200，JSON 的 `version` 和 `commit` 与签名清单相同。未就绪不得返回成功 |
| 私有 Release | 正式版 `vX.Y.Z`，含 `demo-linux-amd64`、`manifest.json`、`manifest.sig`。签名清单绑定仓库、版本、完整提交、平台、SHA-256 和 `test=false` |
| 运行目录 | `/opt/demo/<版本>` 只放程序和签名清单，原子切换 current，保留 previous。拒绝同名服务、命令和未知目录。管理器或公钥变更另做迁移 |

## 开发机接入

在可信项目根目录使用本机 Python、Git 自带的 OpenSSL 3 和 curl。签名与验签共用[生成工具](../scripts/installer.py)中的 `OPENSSL` 路径。以下 PowerShell 示例中 `$tool` 指向该脚本，`$pin` 为独立确认的 Ed25519 公钥 PEM，`$key` 为仓库外私钥路径。采用项目已有构建和签名入口时跳过重复步骤。

```powershell
python -B $tool init --app demo --repo owner/demo --port 8080 --public-key $pin
python -B $tool build --key $key --out public-candidate
python -B $tool verify --directory public-candidate
```

默认配置 `installer.json` 只有项目名、仓库、端口和公钥。可在子命令前用 `--config 路径` 指定。在已有父目录下指定新输出目录，构建产物放在忽略目录或仓库外。只从候选目录选取审查通过的引导、管理器和签名，按[安装交付流程](server-deploy.md#一键安装交付)发布。首条命令信任域名返回的引导，引导内公钥验签后续管理器。不能用刚下载的内容给自己建立信任基准。

需要生成上述私有包时，先按项目流程核实干净提交、标签和二进制实际版本。以下命令只打包签名，不替代业务验收、正式发布和下载回验。私有产物不得放入站点发布目录。

```powershell
python -B $tool package --binary $binary --version $tag --commit $commit --key $key --out private-candidate
```

## 交付前验证

`--online` 用 curl 逐个核对公网三文件的 HTTP 状态与完整字节，不执行安装。默认按当前模板生成预期内容。已有 Kite 式入口可追加 `--existing`，以已审查的本地文件为基准，检查公钥、资产名、管理器签名和顶层 REPO 绑定。其他格式用项目等价检查。

```powershell
python -B $tool verify --directory public-candidate --online
```
