---
name: me-tools
description: Git 接入、Windows 构建排障、构建产物管理、跨平台打包、GitHub Releases、Debian 私有服务安装与更新、工作区扫描和资源测量。日常运行已有命令可跳过。
---

# me-tools

只查与当前任务相关的约定。安装新工具、修改已装技能和变更生产环境要有对应授权。复用已有授权，核对目标与实际影响。私有服务默认由用户操作生产环境。

保持项目目录精简，源码、必要配置和文档随项目维护。沿用工具原生目录，复用兼容的依赖和缓存。设置输出路径时，让程序在任务结束后自动回收本次创建的临时文件，保留必要验收证据，长期发行包放在仓外。产物反复堆积时，优先调整生成它的脚本。

| 任务 | 参考 |
| --- | --- |
| 初始化 Git、核对仓库边界与远端 | [Git 接入](references/git-setup.md) |
| 仅推送、发布正式版、宝塔与 Debian 服务更新 | [交付范围与发布规范](references/server-deploy.md) |
| 接入 get.ktkk.net、更换安装器、验签与回滚 | [安装工具与管理命令](references/installer.md) |
| 本机命令、并行、打包与脚本检查 | [Windows 和 CLI](references/windows-and-cli.md) |
| Go、SQLite、Android | [构建排障](references/build-quirks.md) |
| 查找或补齐验收入口、核对必验范围 | [项目验收与模板](references/verify.md) |
| 扫描项目、定位清理候选 | [只读工作区扫描](references/workspace.md) |
| 对比结构、进程开销、性能变化 | [测量方法与快照](references/audit-profiles.md) |
