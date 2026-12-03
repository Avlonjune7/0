---
name: 0-setup
description: 为新项目或已有代码库接入 Git、建立或补齐项目文档入口与开发约定，或集中核对文档与当前源码的漂移并修订过期说明。普通功能开发、局部修复和独立 UI 设计不使用。
disable-model-invocation: true
---

# 0-setup

让后续会话快速定位运行入口、约束与命令，并保持文档与源码一致。个人项目默认极简，不制造多余文档链条。

## 模式

未指明模式时默认 **极简接入**：
- **极简接入（个人项目默认）**：复用或接入本地 Git，只补齐 **1 个精简 `AGENTS.md`（≤ 25 行：项目用途、唯一总验收命令 `verify`、关键目录与硬红线）** 和必要 `README.md`；不预建 `docs/workflow.md`、`docs/decisions.md`、`docs/specs/` 或 `docs/tasks/`。
- **深度建档（中大型项目按需）**：明确要求全库模块文档或完整流程文档时，按 [setup-guide.md](references/setup-guide.md) 执行。
- **漂移核对与同步**：检查或同步过期文档时，按 [doc-sync.md](references/doc-sync.md) 执行，跳过初始化。

说明范围后直接写入可逆文档；业务代码、依赖、提交、推送和远端接入不默认执行。

## 执行步骤

1. **查现状**：只读项目根配置（`package.json` / `go.mod` / `pyproject.toml` 等）、入口文件和已有文档，不全量扫描源码；缺少本地 Git 时读 [git-setup.md](references/git-setup.md)。
2. **写文档**：仅创建有内容的文件；已有 `AGENTS.md` / `CLAUDE.md` 按现状复用，上游开源仓已有 `AGENTS.md` 时写 `GEMINI.md`；不虚构未核实的技术栈或命令。
3. **核对交付**：
   - 运行 `python <本技能目录>/scripts/check_links.py [--root <dir>] <md files...>` 核验本地链接。
   - 交付不超过 6 行：模式、新建/更新项、核对方式、遗留缺口。完成即停止。

## 根 README 规范（80–120 行）

- **5 段式**：① 标题 + 一句话事实定位（徽章 ≤3 或不放）→ ② 首屏证明（1 图或 ≤3 行输入输出对照）→ ③ Quick Start（复制即用的最短安装/运行命令）→ ④ 核心用法/目录（仅 80% 高频项，其余外链 `docs/` 或折进 `<details>`）→ ⑤ License（有则一行带过）。
- **铁律**：去形容词写事实/数字；砍背景故事、设计哲学、致谢与 Star History；代码块不带 `$` / `#` 提示符；能用列表/表格不写段落（单条 1–2 行）。
