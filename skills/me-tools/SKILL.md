---
name: me-tools
description: Git 接入、Windows 本机验收入口不明、构建与 CLI 排障、dev 临时目录、提交快照与 WSL2 验收、跨平台打包、进程资源测量、GitHub Releases、Debian 私有服务安装与更新。日常运行已有命令可跳过。
---

# me-tools

按任务查对应参考；安装新工具、改已装技能与变更生产须获授权（私有服务默认由用户操作生产）。

沿用工具原生目录和兼容缓存。能直接复用的产物不重建，能在内存核对的结果不另存副本。临时产物自动回收，只按需留存交付物和验收证据，堆积时优先修生成脚本。

| 任务 | 参考 |
| --- | --- |
| Windows 本机验收、`dev` 排障、提交快照与 WSL2 | [本机验收](references/local-verify.md) |
| 初始化 Git、仓库边界与忽略规则 | [Git 接入](references/git-setup.md) |
| 仅推送、正式发版、Debian 私有服务部署与更新 | [交付范围与发布规范](references/server-deploy.md) |
| `get.ktkk.net` 模板契约与签名安装器工具 | [安装工具与管理命令](references/installer.md) |
| 本机 PATH、PowerShell、打包、测量与自更新 | [Windows 和 CLI](references/windows-and-cli.md) |
| Go + SQLite、便携 Zig、Android 便携构建 | [构建排障](references/build-quirks.md) |
