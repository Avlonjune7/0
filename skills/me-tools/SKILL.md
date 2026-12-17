---
name: me-tools
description: Git 仓库初始化与远端接入、CLI 安装、Windows PATH/ps1 排障、.zip 打包、ShellCheck/PSScriptAnalyzer/actionlint、uv/Python、Go 交叉编译与 Windows SQLite 报错、Android 便携构建。私有服务部署、Debian/宝塔/systemd、get.ktkk.net 安装接入、GitHub Releases 发版与更新。涉及发版或自动部署时，“推送代码”或“上传 Git”先核对授权。普通项目日常命令不触发。
---

# me-tools

- 新脚本默认 Python 标准库，不写 `.ps1`。临时环境用 `uv`/`uvx`。
- 脚本检查：sh/bash 用 ShellCheck，PowerShell 用 PSScriptAnalyzer，Actions 用 actionlint。
- 缺工具用项目/官方方案并注明；装新工具或改已装技能须授权。成功报摘要，失败留诊断；高频步骤入脚本及 README。

## 按需读

- [Git 初始化、仓库边界与远端接入](references/git-setup.md)
- [Windows 安装、dev、PATH、批处理与硬件加速、解压打包](references/windows-and-cli.md)
- [私有服务安装、发版、更新与恢复](references/server-deploy.md)
- [Go 交叉编译、Windows SQLite 路径、Android 构建](references/build-quirks.md)
