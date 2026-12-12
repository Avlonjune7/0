---
name: me-tools
description: Git 仓库初始化与远端接入、CLI安装、Windows PATH/ps1排障、.zip上传打包（EdgeOne Pages）、ShellCheck/PSScriptAnalyzer/actionlint、uv/Python、Go交叉编译与Windows SQLite报错、Debian/宝塔/systemd/私有仓服务部署更新及Android便携构建。项目通过 GitHub Releases 更新时，用户说“推送代码”或“上传 Git”即核对发布条款。普通项目日常命令不触发。
---

# me-tools

- 按需读参考；新脚本默认标准库 `.py`（`python` /`uv`，不写 `.ps1`），临时环境用 `uv`/`uvx`。
- 脚本检查：sh/bash 用 ShellCheck，PowerShell 用 PSScriptAnalyzer，Actions 用 actionlint。
- 缺工具用项目/官方方案并注明；装新工具或改已装技能须授权。成功报摘要，失败留诊断；高频步骤入脚本及 README。

## 按需读

- 初始化 Git、确认仓库边界或接入远端 → [Git 接入](references/git-setup.md)
- Windows 本机 `dev`、安装、PATH、`.ps1`/`.cmd`、解压与 `.zip` 打包 → [windows-and-cli.md](references/windows-and-cli.md)
- Releases 推送、Debian/宝塔/systemd、`DynamicUser`、私有仓 `deploy.sh` → [部署](references/server-deploy.md)
- Go Windows SQLite `#` 路径与交叉编译、Android 构建 → [build-quirks.md](references/build-quirks.md)
