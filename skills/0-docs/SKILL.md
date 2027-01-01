---
name: 0-docs
description: 为具体项目建档、编写 handoff 交接、管理 SDD 规格，按需为官网或开源项目维护 llms.txt，并在代码改动使 README.md、AGENTS.md、DESIGN.md、llms.txt 或示例过期时同步。通用技术问答、仅读代码、纯文字润色、内部等价重构及单独初始化 Git 时跳过。
---

# 0-docs

让无历史 Agent 无需个人技能，仅凭任务、项目与已授权环境就能确认目标、找到真实入口、理解不变量及原因、判定修改边界、执行验收并识别失败。

- **契约**　已批规格定义预期，源码反映现状。未经授权不改已批 AC 或设计契约来迁就实现，发现偏差如实报告。只核对不写入。
- **SSOT**　原地补齐影响决策的缺口。源码、Schema、类型、主题、脚本或测试能可靠表达的细节直接引用或生成。项目内用相对链接，不依赖个人路径。私有笔记（如 `PRIVATE.md`、`ssh.md`）不链入公开文档，不清理或移动。

仅查任务对应章节。

- [建档、交接与公开项目 llms.txt](references/guide.md#根目录分工与护栏)
- [本机或入库的 SDD 规格、批准与替代](references/guide.md#sdd-规格管理)
- [按 diff 核对或同步文档、示例与链接](references/guide.md#按-diff-同步与验链)
