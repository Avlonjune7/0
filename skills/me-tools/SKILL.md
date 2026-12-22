---
name: me-tools
description: Git 仓库初始化与远端接入、CLI 安装、Windows PATH/ps1 排障、.zip 打包、ShellCheck/PSScriptAnalyzer/actionlint、uv/Python、Go 交叉编译与 Windows SQLite 报错、Android 便携构建。私有服务部署、Debian/宝塔/systemd、curl 一键安装脚本、管理菜单、get.ktkk.net 安装接入、GitHub Releases 发版与更新。私有服务正式发版时一并核实一键安装入口，沿用已有授权。仅推代码时不扩大发布范围。普通项目日常命令不触发。
---

# me-tools

先用项目已有命令和本机工具。需要脚本时优先简单、可维护的实现，通用任务可用 Python 标准库，Windows 原生管理可用 PowerShell，临时 Python 环境可用 uv 或 uvx。沿用项目约定，说明影响部署或长期维护的取舍。

安装新工具或修改已装技能先核对授权，已有授权直接执行。工具缺失优先查项目和官方方案。按改动用 ShellCheck、PSScriptAnalyzer 或 actionlint 检查相应脚本与工作流。保留失败诊断。稳定重复的操作可沉淀到项目命令与说明。

## 按需读

- [Git 初始化、仓库边界与远端接入](references/git-setup.md)
- [Windows 环境、批处理、硬件加速与打包](references/windows-and-cli.md)
- [推送、发版与私有服务部署](references/server-deploy.md)
- [Debian 安装模板、管理命令与入口检查工具](references/installer.md)
- [Go、SQLite 和 Android 构建排障](references/build-quirks.md)
