---
name: 0-audit
description: 点名 0-audit 时使用。未指定模式时先弹出模式选择。
disable-model-invocation: true
---

# 0-audit

仅点名或只给范围时，用 Harness 原生选择框一次询问「请选择模式」，按以下顺序列出三项。无选择框时用文字。选定前不扫描、不派生 subagent，跳过、关闭或未回复均不执行。模式明确时不再问，只读对应指引。

1. [独立评审](references/review.md)　点名本技能评审即独评，全程只读。同文件混改或需强制只读时加读[隔离指引](references/git-isolation.md)。
2. [项目优化](references/optimization.md)　选定即授权实施与验收。「只诊断」或仅要优化方案时只读取证，禁跑写入或清理命令。
3. [会话复盘](references/retrospective.md)　默认只读提案，明确委托写入才落盘。

评审与优化按指定范围核查，局部诊断沿问题及关联数据流取证。未限定时从 Git 仓根覆盖当前分支全部 tracked 文件，区分 `HEAD`、`index` 与 `working tree`，untracked 仅点名时查。非 Git 项目沿项目说明与构建入口核查。
