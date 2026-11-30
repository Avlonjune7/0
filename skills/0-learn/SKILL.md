---
name: 0-learn
description: 复盘当前会话中的用户纠正、排障根因与最近会话的 Token/耗时效率体检，按严格落点路由提议沉淀或瘦身规则，经确认后自动审计并同步三端。
disable-model-invocation: true
---

# 0-learn

将已验证的经验收口到最合适的既有位置，并结合真实会话效率数据持续瘦身规则，避免零散 skill 泛滥与规则膨胀。默认只提议不直接改文件，确认后再落盘。

## 0. 会话效率体检与沉淀判断

1. **只统计当前会话**。Codex 直接运行 `python <本技能目录>/scripts/stats.py`，按 `CODEX_THREAD_ID` 选日志。Antigravity 用同一脚本加 `--transcript "<当前会话的 transcriptPath>"`，传入钩子提供的路径。无法定位时跳过数字，继续复盘。
   - 仅查 Codex 近期趋势时加 `-n 10`，可用 `--project <名>` 筛选。若有 `Peak(K) > 120`、`Fail >= 3`、技能误触发或多读无关文件，将其纳入效率优化提案。
2. **经验筛选**：仅保留**已经过实际验证**的内容：
   - 用户明确纠正的偏好、约束或边界（如部署方式、目录/命名约定）。
   - 试错后找到的根因解法（如环境/网络/工具链的特定坑及可靠绕过方式）。
   - 后续会反复使用的稳定流程、防错检查或能显著省上下文/降重试的规则修订。

一次性偶发问题、AI 已知常识、未验证的猜测且效率指标健康 → 输出 1 行效率体检摘要并说明无需沉淀后停止。

## 1. 落点路由（优先收口）

按顺序匹配首个适用落点，**不轻易新建独立 skill**：

| 经验类型 | 权威落点 | 写法要求 |
| --- | --- | --- |
| 全局工具、CLI、环境排障、构建部署 | `https://github.com/Avlonjune7/0` 的 `skills/me-tools/SKILL.md` 或其 `references/` | 沿用现有路由结构，具体场景经验写入 `references/` |
| 全局 UI、设计系统、页面验收 | `https://github.com/Avlonjune7/0` 的 `skills/me-ui/SKILL.md` 或其 `references/` | 沿用现有路由结构 |
| 全局沟通风格、通用代码/Git 纪律、护栏 | `https://github.com/Avlonjune7/codex-global-agent` 的 `AGENTS.md` / `hooks/` / `rules/` | 全局 `AGENTS.md` 控制在 ≤ 40 行，只放通用硬纪律，其余路由到 `me-*` |
| 单项目架构约束、红线 | 项目根 `AGENTS.md` 或 `GEMINI.md` | 上游开源仓已有 `AGENTS.md` 时写 `GEMINI.md` 防冲突 |
| 单项目重大技术决定 | `docs/decisions.md` | 遵循 `0-setup` 追加格式，不改写历史 |
| 单项目稳定命令/发布步骤 | 项目脚本 + 根 `README.md` | 优先固化为脚本，不另建项目 skill |

仅当同时满足「跨项目高频复用 + 独立多步骤流程 + 放入 `me-*` 会明显臃肿或触发冲突」时，才提议新建独立 skill。

## 2. 去重与篇幅检查

- 修改前先读目标文件，优先合并修订而非追加；涉及本机路径、CLI 或外部技能引用时，先实查本机环境并清理过期引用。
- **渐进式拆分红线**：
  - 入口 `SKILL.md`：路由型（`me-*`）超过 **30 行或约 800 字**只留通用原则与路由表；流程型（`0-*` 等）超过 **80 行或约 2500 字**将对照表、示例与模板下沉到 `references/` 或 `assets/`。
  - 单个 `references/*.md` 超过 **60 行或约 2000 字**，或混入 **≥ 2 个无关主题**时，按主题拆分为同级 `references/<主题>.md`（保持单层目录，不嵌套）；单条经验控制在 **1–3 行**，禁止压成超长单行。
  - 触线处置顺序：先合并/删过期条目 → 再下沉或拆 `references/` → 仅满足「跨项目高频 + 独立多步骤」时才提议新建 skill。
- 严禁写入真实密钥、域名、个人联系方式或项目敏感信息。

## 3. 提案、自动审计与三端同步

1. 输出精简提案：**1 行效率体检结论** + 每条经验的**目标文件、精确增删内容、选择该落点的理由**。
2. 等待用户明确确认（或删改意见）后再写入；确认提案即同时授权完成以下自动化闭环（无需二次确认）：
   - 涉及个人 skill（`me-*` / `0-*`）：在 `Avlonjune7/0` 写入后，运行 `python <本技能目录>/scripts/audit_skills.py` 校验篇幅红线、触发词与死链 → 提交推送 `main` → 运行 `python scripts/deploy.py` 同步到 cc-switch、Codex 与 Antigravity。
   - 涉及全局规则/护栏：在 `Avlonjune7/codex-global-agent` 写入后，运行 `python -B -m unittest discover -s tests` → 提交推送 `main` → 运行 `python scripts/install.py` 同步双端。
   - 单项目文档：写入并核对格式，不自动提交或推送。
