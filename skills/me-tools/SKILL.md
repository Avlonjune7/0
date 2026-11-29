---
name: me-tools
description: CLI安装、Windows PATH/ps1排障、.zip上传打包（EdgeOne Pages）、ShellCheck/PSScriptAnalyzer/actionlint、uv/Python、Go交叉编译与Windows SQLite报错、Debian/宝塔/systemd/私有仓服务部署更新及Android便携构建。项目通过 GitHub Releases 更新时，用户说“推送代码”或“上传 Git”即核对发布条款。普通项目日常命令不触发。
---

# me-tools

- 查文档优先专用 CLI 或 Context7；独立 `.py` 用 `python`（回退 `uv run python`），临时环境用 `uv` / `uvx`。
- 改脚本按可用工具检查：sh/bash 用 ShellCheck，PowerShell 用 PSScriptAnalyzer，Actions 用 actionlint。
- 缺工具用项目/官方方案并说明缺口；装新工具或改已装技能须授权。高频步骤写入脚本和 README。

## 参考

- Windows 安装、PATH、`.ps1`/`.cmd`、解压与 `.zip` 打包 → [windows-and-cli.md](references/windows-and-cli.md)
- Debian/宝塔/systemd、`DynamicUser`、私有仓 `deploy.sh` → [server-deploy.md](references/server-deploy.md)
- Go Windows SQLite `#` 路径与交叉编译、Android 构建 → [build-quirks.md](references/build-quirks.md)
