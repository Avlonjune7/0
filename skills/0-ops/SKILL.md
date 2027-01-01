---
name: 0-ops
description: 仅点名 0-ops 时使用。处理 gmk（Debian 13）本机与容器验收、Shell 与交叉构建、资源测量、GitHub 发布及 Debian 私服交付。
disable-model-invocation: true
---

# 0-ops

复用项目验收入口和有效构建缓存。按任务查阅对应章节，仅执行已授权操作。私服生产服务器操作由用户本人执行。

- [gmk 本机工具、容器隔离与提权核验](references/local-and-build.md#本机与容器隔离验收)
- [Shell 退出码、归档检查与耗时、CPU、RSS 测量](references/local-and-build.md#shell-命令行与打包测量)
- [Git 初始化、忽略规则与多账号凭证](references/local-and-build.md#git-接入与多账号凭证)
- [Go CGO、交叉编译与 Android 无头构建](references/local-and-build.md#go-交叉编译与-android-无头构建)
- [仅推分支、发版与 GitHub Release 校验](references/release.md)
- [Debian 私服签名、安装与回退](references/debian.md)　涉及 GitHub 发版时同时查上项。
