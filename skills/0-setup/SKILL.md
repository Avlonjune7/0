---
name: 0-setup
description: 为新项目或已有代码库接入 Git、建立或补齐项目文档入口与开发约定，或集中核对文档与当前源码的漂移并修订过期说明。普通功能开发、局部修复和独立 UI 设计不使用。
disable-model-invocation: true
---

# 0-setup

## 选择一条路径

- **漂移核对**：集中核查文档时按 [doc-sync.md](references/doc-sync.md) 核实指定范围，跳过项目初始化。仅检查时只读。日常开发沿用当前任务，跨模块也无需另跑本技能。
- **深度建档**：明确要求全库模块或完整流程文档时用 [setup-guide.md](references/setup-guide.md)。
- **极简接入（默认）**：从根配置、入口和已有文档确认现状。复用本地 Git，缺失时见 [git-setup.md](references/git-setup.md)。只补根 `AGENTS.md` 和必要的 `README.md`，按需建其他文档。

## 接入与交付

- 说明范围后可写可逆文档。业务代码、依赖、提交、推送和远端接入另需授权。第三方仓库沿用上游约定。
- 沿用全局约定。根 `AGENTS.md` ≤25 行，只写项目用途、关键目录、特有约束和已核实的唯一总验收命令。格式、lint、类型交给 `verify`，未建命令标待建。
- 新建或修改文档后，用 `python <本技能目录>/scripts/check_links.py [--root <dir>] <md files...>` 校验本地链接。交付 ≤6 行，列模式、变更、证据与缺口。

## 仅新建或重写根 README 时

最多 120 行。标题与一句话定位（徽章 ≤3）→ 首屏证明（1 图或 ≤3 行输入输出）→ Quick Start → 高频用法与目录 → License（如有）。用事实与数字，省去背景、宣传语、致谢和 Star History。低频内容外链或折叠，命令省去提示符。
