---
name: 0-ops
description: 点名 0-ops 时使用。处理 Windows 本机 dev 与 Linux 开发机 gmk（Debian 13）隔离验收、PowerShell 与便携构建排障、进程 RSS/CPU 测量、GitHub Releases 校验及 Debian 私有服务签名部署。
disable-model-invocation: true
---

# 0-ops

复用项目既有验收入口与有效 build cache，全核满并发验证；私有服务的生产服务器操作交由用户本人执行。

| 当前任务 | 查阅手册 |
| --- | --- |
| Windows `D:\project` 下 `dev` 全核隔离验收、commit 快照与 Linux 开发机 `gmk` 隔离验证 | [Windows 本机验收与构建排障](references/windows-and-build.md#windows-本机隔离验收) |
| WinGet / `PATH` 排查、PowerShell `pipe` `-Wait` 保 `exit code`、跨平台打包、峰值 RSS / CPU 测量与 EXE 自更新 | [Windows 本机验收与构建排障](references/windows-and-build.md#powershell-命令行与打包测量) |
| Git ignore 分工（`.gitignore` vs `info/exclude`）与多账号 GCM 串号处理 | [Windows 本机验收与构建排障](references/windows-and-build.md#git-接入与多账号凭证) |
| Windows Go + SQLite（`#` URI 路径与便携 CGO/Zig）及 Android 便携构建排障 | [Windows 本机验收与构建排障](references/windows-and-build.md#go-与-android-便携构建排障) |
| Releases 项目仅推分支（`--no-follow-tags`）、Release API `digest` 零下载校验 | [发布与 Debian 私有服务交付](references/release-and-debian.md#发布范围与-github-release-校验) |
| Debian 12/13 私有服务架构、`get.ktkk.net` Ed25519 签名安装器与原子更新 `rollback` | [发布与 Debian 私有服务交付](references/release-and-debian.md#debian-私有服务与一键安装交付) |
