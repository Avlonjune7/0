---
name: me-tools
description: Windows 本机验收入口不明或不足、设计隔离方案、判断覆盖或旧结果复用，WSL2、Git 接入、环境排障、构建打包、系统或进程资源测量及专项测量工具、GitHub Releases、Debian 私有服务安装与更新。现成验收、隔离测试和常规基准命令能满足需求时直接执行。普通推送跳过，通过 Releases 更新的项目仅推分支也适用。
---

# me-tools

已接入[交付门禁](references/delivery.md)时，用项目预设命令实跑验收，打包时绑定交付物。

按任务定位所需章节。安装新工具、改已装技能或变更生产须有对应授权。私有服务默认由用户操作生产。

| 条件 | 入口 |
| --- | --- |
| Windows 验收入口与覆盖、证据复用、`dev` 排障、提交快照、WSL2 运行态 | [本机验收](references/local-verify.md) |
| 初始化仓库、核对上级仓或忽略规则 | [Git 接入](references/git-setup.md) |
| 通过 Releases 更新的项目仅推分支，或正式发版 | [交付范围与发版](references/server-deploy.md#交付范围与发版) |
| 确认发布的版本与附件 | [GitHub Release 校验](references/server-deploy.md#github-release-校验) |
| Debian 私有服务首装、升级、恢复或交付说明 | [部署约定](references/server-deploy.md)，涉及 `get.ktkk.net` 模板或管理命令再查[安装工具](references/installer.md) |
| PATH、PowerShell、打包、测量与自更新 | [Windows 和 CLI](references/windows-and-cli.md) |
| Go + SQLite、便携 Zig 或 Android 构建 | [构建排障](references/build-quirks.md) |

沿用原生目录和兼容缓存。有效产物不重建，能在内存核对就不留副本。临时产物自动回收，按需保留交付物与验收证据，反复堆积优先修生成脚本。
