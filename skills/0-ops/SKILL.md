---
name: 0-ops
description: 点名 0-ops 时使用。处理 Windows 本机 dev 与 Linux 开发机 gmk（Debian 13）隔离验收、PowerShell 与便携构建排障、进程 RSS/CPU 测量、GitHub Releases 校验及 Debian 私有服务签名部署。
disable-model-invocation: true
---

# 0-ops

优先复用项目既有命令、兼容 build cache 与有效构建产物；大规模编译、测试与独立排查默认吃满本机全核满并发执行，不预留桌面余量，不人为压低 `-j` / `-p` 等并发参数。缺少必要开发依赖时优先在项目内或隔离环境补齐；直接给定构建、打包或发版目标时默认 E2E 自主闭环，私有服务的生产环境操作默认交由用户本人执行。

## 任务路由

| 当前任务 | 查阅手册 |
| --- | --- |
| Windows `D:\project` 下 `dev` 全核隔离验收、commit 快照、证据复用与 Linux 开发机 `gmk` 隔离验证 | [Windows 本机验收与构建排障](references/windows-and-build.md#windows-本机隔离验收) |
| WinGet / `PATH` 排查、PowerShell 7 `pipe` `-Wait` 保 `exit code`、跨平台打包、峰值 RSS / CPU 测量与 EXE 自更新 | [Windows 本机验收与构建排障](references/windows-and-build.md#powershell-命令行与打包测量) |
| Git `worktree` 边界识别、ignore 规则分工与多账号 GCM 串号处理 | [Windows 本机验收与构建排障](references/windows-and-build.md#git-接入与多账号凭证) |
| Windows Go + SQLite（`#` URI 路径与便携 CGO/Zig）及 Android 便携构建排障 | [Windows 本机验收与构建排障](references/windows-and-build.md#go-与-android-便携构建排障) |
| Releases 项目仅推分支（`--no-follow-tags`）、Release API `digest` 零下载校验 | [发布与 Debian 私有服务交付](references/release-and-debian.md#发布范围与-github-release-校验) |
| Debian 12/13 私有服务架构、`get.ktkk.net` Ed25519 签名安装器与原子更新 `rollback` | [发布与 Debian 私有服务交付](references/release-and-debian.md#debian-私有服务与一键安装交付) |

汇报时写明实际执行的环境、验证命令与 `exit code`、产物或远端 `digest` 核对结果，以及留给用户执行的生产操作命令。
