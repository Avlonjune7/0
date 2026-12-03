---
name: 0-learn
description: 复盘当前会话中的用户纠正、排障根因与最近会话的 Token/耗时效率体检，按严格落点路由提议沉淀或瘦身规则，经确认后自动审计并同步多端。
disable-model-invocation: true
---

# 0-learn

仅显式复盘时统计会话，日常交付跳过。**默认只提议不改文件，确认后再落盘。**

## 1. 效率体检与筛选
- **只统计当前会话**：Codex 跑 `python <本技能目录>/scripts/stats.py`（Antigravity 加 `--transcript "<transcriptPath>"`）；查趋势与冷规则加 `-n 30`。
- 先看是否重复纠正或需要手工返工；对比同客户端、同模型、同类任务的耗时与累计输入 Token。峰值、缓存和失败次数用于定位原因。
- 重复纠正或一次代价明显的失误，留一条脱敏原话和可观察的预期结果，随测试或提案保存。改后用原例复测，记录是否仍需提醒；未实测就标明。偶发且代价低的情况一句带过。

## 2. 落点路由（优先代码裁判，不轻易新建 skill）
1. **能固化为项目单测、Lint 或 `verify` 裁判的硬约束** → 优先写进项目代码（0 上下文消耗）。
2. **跨项目经验（统一归口 `Avlonjune7/0`）**：
   - 工具/CLI/环境/部署 → `skills/me-tools/`（具体场景放 `references/`）
   - UI/设计系统/验收 → `skills/me-ui/`
   - 全局硬纪律/护栏/子代理 → `AGENTS.md`（≤ 25 行）/ `hooks/` / `rules/` / `agents/`
3. **单项目约定**：架构红线写项目根 `AGENTS.md`（上游已有则写 `GEMINI.md`）；稳定命令固化到项目脚本 + `README.md`；如项目维护 `docs/decisions.md` 则按其格式追加。
4. 仅当「跨项目高频 + 独立多步骤 + 放 `me-*` 会冲突/臃肿」同时满足时，才提议新建 skill。

## 3. 反膨胀红线、提案与同步闭环
- **去重与防震荡**：改前先 `git pull`、读目标文件并看 `git log -n 5 -- <目标文件>`；**能合就合、能删就删**（单条 ≤ 2 行 / 120 字；不手改副本，删/覆盖本机配置或 `.bak` 前核对独有字段与跨端兼容）；禁写敏感信息，提交写清根因（`rsi(<scope>): ...`）。
- **提案格式**：1 行效率体检 + 每条「目标文件、`改前 → 改后（净增 ±X 字）`、精确增删、理由」+ **1 条可删/可合并瘦身项**（目标净增 ≤ 0，确需净增须说明）。
- **确认即授权闭环**：
  - `Avlonjune7/0`：写入 → `python -B -m unittest discover -s tests -b` + `python skills/0-learn/scripts/audit_skills.py` → 推送 `main` → `python scripts/deploy.py` 同步多端。
  - 单项目文档：写入并核对格式，不自动提交或推送。
