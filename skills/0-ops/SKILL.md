---
name: 0-ops
description: 点名 0-ops 时使用。处理 Windows 本机 dev 与 Linux 开发机 gmk（Debian 13）隔离验收、PowerShell 与便携构建排障、进程 RSS/CPU 测量、GitHub Releases 校验及 Debian 私有服务签名部署。
disable-model-invocation: true
---

# 0-ops

复用项目既有验收入口与有效 build cache。私有服务的生产服务器操作交由用户本人执行。

- [Windows `D:\project` 下的 `dev` 隔离验收、commit 快照与 `gmk` 容器验证](references/local-and-build.md#本机与-linux-开发机隔离验收)
- [WinGet、PATH、PowerShell `-Wait` 与退出码、打包、RSS / CPU 测量和 EXE 自更新](references/local-and-build.md#powershell-命令行与打包测量)
- [`.gitignore`、`info/exclude` 与多账号 `gh` 凭证](references/local-and-build.md#git-接入与多账号凭证)
- [Windows Go、SQLite 路径、CGO/Zig 与 Android 便携构建](references/local-and-build.md#go-与-android-便携构建排障)
- [仅推分支 `--no-follow-tags` 与 Release API `digest` 零下载校验](references/release-and-debian.md#发布范围与-github-release-校验)
- [Debian 12/13 私有服务、Ed25519 签名安装与原子更新回退](references/release-and-debian.md#debian-私有服务与一键安装交付)
