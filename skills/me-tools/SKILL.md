---
name: me-tools
description: Windows 本机验收入口不明或不足、设计隔离方案、判断覆盖或证据复用，含只问方法。也用于 WSL2、Git 接入、环境排障、构建打包、系统或进程资源测量、专项测量工具、GitHub Releases 和 Debian 私有服务交付。现成验收、隔离测试和常规基准命令足够时跳过。普通推送跳过，通过 Releases 更新的项目仅推分支也适用。
---

# me-tools

新装工具、改已装技能或操作生产须有对应授权。私有服务默认由用户操作生产。沿用原生目录，复用兼容缓存和有效产物，优先内存核对。临时产物自动回收，反复堆积先修生成脚本。

| 任务 | 按需查阅 |
| --- | --- |
| 已接入门禁的项目 | [交付门禁](references/delivery.md) |
| Windows 验收、覆盖与复用、`dev`、提交快照、WSL2 | [本机验收](references/local-verify.md) |
| 初始化、上级仓库和忽略规则 | [Git 接入](references/git-setup.md) |
| Releases 项目仅推分支、发版或核对附件 | [交付范围与发版](references/server-deploy.md#交付范围与发版) · [版本校验](references/server-deploy.md#github-release-校验) |
| Debian 私有服务安装、升级、恢复与交付 | [部署约定](references/server-deploy.md)，涉及 `get.ktkk.net` 模板或管理命令查[安装工具](references/installer.md) |
| PATH、PowerShell、打包、测量与自更新 | [Windows 和 CLI](references/windows-and-cli.md) |
| Go + SQLite、便携 Zig、Android | [构建排障](references/build-quirks.md) |
| 用户点名执行后汇报 | [结果清单](references/results.md) |
