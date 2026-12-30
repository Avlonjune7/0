---
name: 0-ops
description: 点名 0-ops 时使用。处理 Linux 开发机 gmk（Debian 13）原生与容器隔离验收、Shell 与交叉/无头构建排障、进程 RSS/CPU 测量、GitHub Releases 校验及 Debian 私有服务签名部署。
disable-model-invocation: true
---

# 0-ops

复用项目既有验收入口与有效 build cache，全核满并发验证；私有服务的生产服务器操作交由用户本人执行。

| 当前任务 | 查阅手册 |
| --- | --- |
| Linux 开发机 `gmk` 原生/容器隔离验证、专用工具链与 `gmk-self` 提权核验 | [本机验收与构建排障](references/local-and-build.md#本机与容器隔离验收) |
| Bash `pipefail` 防 `SIGPIPE` 保 `exit code`、归档打包及 `hyperfine` / `time -v` 资源测量 | [本机验收与构建排障](references/local-and-build.md#shell-命令行与打包测量) |
| Git ignore 分工（`.gitignore` vs `info/exclude`）与多账号 `gh` 凭证串号处理 | [本机验收与构建排障](references/local-and-build.md#git-接入与多账号凭证) |
| Go CGO / 静态交叉编译（musl / MinGW）及 Android 无头构建排障 | [本机验收与构建排障](references/local-and-build.md#go-交叉编译与-android-无头构建) |
| Releases 项目仅推分支（`--no-follow-tags`）、Release API `digest` 零下载校验 | [发布与 Debian 私有服务交付](references/release-and-debian.md#发布范围与-github-release-校验) |
| Debian 12/13 私有服务架构、`get.ktkk.net` Ed25519 签名安装器与原子更新 `rollback` | [发布与 Debian 私有服务交付](references/release-and-debian.md#debian-私有服务与一键安装交付) |
