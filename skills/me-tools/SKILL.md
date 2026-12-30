---
name: me-tools
description: 点名 me-tools 时，处理 Windows 本机 dev 隔离验收、Git 接入、构建排障、资源测量、GitHub Releases 和 Debian 私有服务交付。
disable-model-invocation: true
---

# me-tools

优先用项目入口、兼容缓存和有效产物。缺少必要依赖时优先在项目内或隔离安装。私有服务生产操作默认由用户执行。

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
| 汇报结果 | [结果清单](references/results.md) |
