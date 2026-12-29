---
name: me-tools
description: Windows 验收入口不足、隔离设计、覆盖或证据复用（含咨询），WSL 2、Git 接入、环境排障、构建打包、资源与专项测量、GitHub Releases、Debian 私有服务交付。现成测试或基准足够时跳过。普通推送跳过，靠 Releases 更新的项目仅推分支也适用。
---

# me-tools

复用现有工具、兼容缓存和有效产物，优先内存核对。缺必要开发工具或依赖时自行补齐，优先项目内或隔离安装。按委托范围同步已装技能。私有服务生产操作默认由用户执行。

| 任务 | 按需查阅 |
| --- | --- |
| 专项扫描、隔离暂存 | [专项检查与提交保护](references/delivery.md) |
| 仅 `0-optimize` 的目录占用与失效产物回收 | [空间工具](references/space.md) |
| Windows 验收、覆盖与复用、`dev`、提交快照、WSL 2 | [本机验收](references/local-verify.md) |
| 初始化、上级仓库和忽略规则 | [Git 接入](references/git-setup.md) |
| Releases 项目仅推分支、发版或核对附件 | [交付范围与发版](references/server-deploy.md#交付范围与发版) · [版本校验](references/server-deploy.md#github-release-校验) |
| Debian 私有服务安装、升级、恢复与交付 | [部署约定](references/server-deploy.md)，涉及 `get.ktkk.net` 模板或管理命令查[安装工具](references/installer.md) |
| PATH、PowerShell、打包、测量与自更新 | [Windows 和 CLI](references/windows-and-cli.md) |
| Go + SQLite、便携 Zig、Android | [构建排障](references/build-quirks.md) |
| 用户点名执行后汇报 | [结果清单](references/results.md) |
