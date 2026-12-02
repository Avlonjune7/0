---
name: 0-learn
description: 复盘当前会话中的用户纠正、排障根因与最近会话的 Token/耗时效率体检，按严格落点路由提议沉淀或瘦身规则，经确认后自动审计并同步多端。
disable-model-invocation: true
---

# 0-learn

将已验证经验收口到既有位置，结合会话效率数据持续瘦身规则。**默认只提议不改文件，确认后再落盘。**

## 1. 效率体检与筛选
- **只统计当前会话**：Codex 运行 `python <本技能目录>/scripts/stats.py`；Antigravity 加 `--transcript "<transcriptPath>"`；无法定位则跳过数字继续复盘。查 Codex 近期趋势加 `-n 10`（可 `--project <名>`）。
- 发现 `Peak(K) > 120`、`Fail >= 3`、技能误触发或多读无关文件，纳入瘦身/优化提案。
- **仅沉淀已验证项**：用户明确纠正、试错得出的根因解法、高复用且省上下文的规则修订。偶发问题、常识、未验证猜测且指标健康 → 输出 1 行体检摘要后停止。

## 2. 落点路由（优先代码裁判，不轻易新建 skill）
1. **能固化为项目单测、Lint 或 `verify` 裁判的硬约束** → 优先写进项目代码（0 上下文消耗）。
2. **跨项目经验（统一归口 `Avlonjune7/0`）**：
   - 工具/CLI/环境/部署 → `skills/me-tools/`（具体场景放 `references/`）
   - UI/设计系统/验收 → `skills/me-ui/`
   - 全局硬纪律/护栏/子代理 → `AGENTS.md`（≤ 25 行）/ `hooks/` / `rules/` / `agents/`
3. **单项目约定**：架构红线写项目根 `AGENTS.md`（上游已有则写 `GEMINI.md`）；稳定命令固化到项目脚本 + `README.md`；如项目维护 `docs/decisions.md` 则按其格式追加。
4. 仅当「跨项目高频 + 独立多步骤 + 放 `me-*` 会冲突/臃肿」同时满足时，才提议新建 skill。

## 3. 反膨胀红线、提案与同步闭环
- **去重与控长**：改前先读目标文件，**能合并就合并，能删就删**（清理已被代码裁判或新模型覆盖的旧项）；单条新沉淀控制在 **1–2 行（≤ 120 字）**；实查本机引用，严禁写入敏感信息。总篇幅红线由 `audit_skills.py` 硬拦截。
- **提案格式**：1 行效率体检结论 + 每条的「目标文件、`改前 → 改后（净增 ±X 字）`、精确增删内容、落点理由」。
- **确认即授权闭环**：
  - 涉及 `Avlonjune7/0`：写入 → `python -B -m unittest discover -s tests` + `python skills/0-learn/scripts/audit_skills.py` → 提交推送 `main` → `python scripts/deploy.py` 一键同步多端。
  - 单项目文档：写入并核对格式，不自动提交或推送。
