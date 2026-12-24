---
name: me-tools
description: Git 接入、Windows 构建与 CLI 排障、dev 临时目录、提交快照与 WSL2 验收、构建产物与跨平台打包、进程资源测量、GitHub Releases、Debian 私有服务安装与更新。日常运行已有命令可跳过。
---

# me-tools

只查与当前任务相关的约定。安装新工具、修改已装技能和变更生产环境须有对应授权；私有服务默认由用户操作生产环境。

保持项目目录干净，沿用工具原生目录并复用兼容缓存。设置输出路径时让程序在任务结束后自动回收本次临时文件，保留必要验收证据，长期发行包放在仓外；产物反复堆积时优先修生成脚本。

| 任务 | 参考 |
| --- | --- |
| Windows 下的 `dev` 排障、临时产物、提交快照与 Linux 运行验证 | [本机验收](references/windows-and-cli.md#本机验收) |
| 初始化 Git、核对仓库边界与忽略规则 | [Git 接入](references/git-setup.md) |
| 仅推送、发布正式版、宝塔与 Debian 服务更新 | [交付范围与发布规范](references/server-deploy.md) |
| 接入 `get.ktkk.net`、生成/更换签名安装器与回滚 | [安装工具与管理命令](references/installer.md) |
| 本机 PATH、PowerShell、跨平台打包、资源测量与在线自更新 | [Windows 和 CLI](references/windows-and-cli.md) |
| Go + SQLite、便携 Zig、Android 便携构建 | [构建排障](references/build-quirks.md) |
