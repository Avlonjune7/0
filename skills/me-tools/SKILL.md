---
name: me-tools
description: 应用个人工具偏好，适用于 CLI 或技能安装、Windows PATH 与 .ps1 脚本排障、.zip 上传打包（如 EdgeOne Pages）、脚本静态检查（ShellCheck / PSScriptAnalyzer / actionlint）、uv/Python 环境、Go 交叉编译与 Windows SQLite 报错、Debian/宝塔/systemd/私有仓服务部署更新及 Android 便携构建。普通项目日常命令不触发本技能。
---

# me-tools

## 工具选择

- 查文档优先已有专用 CLI 或 Context7；独立 `.py` 脚本直接用 `python`（旧进程 PATH 未刷新时回退 `uv run python`），临时 Python 环境用 `uv` / `uvx`。
- 修改脚本且工具可用时定向检查：sh/bash 用 ShellCheck，PowerShell 用 PSScriptAnalyzer，GitHub Actions 用 actionlint。
- 缺少指定工具或技能时降级复用项目/官方能力并说明缺口；安装新工具或修改已安装技能须有明确授权，安装同名技能前先确认可否复用。反复执行的稳定步骤按需固化到脚本并记入项目 README。

## 按需参考

- Windows 安装、PATH 排障、`.ps1`/`.cmd`、深层解压与 `.zip` 打包 → 读 [Windows 安装、PATH 与打包](references/windows-and-cli.md)
- Debian/宝塔/systemd、`DynamicUser`、`/root/deploy/`、私有仓 `deploy.sh` 首次部署与升级 → 读 [服务器部署与升级](references/server-deploy.md)
- Go Windows SQLite `#` 路径与交叉编译、Android 便携构建 → 读 [Go 与 Android 便携构建](references/build-quirks.md)
