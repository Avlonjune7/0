---
name: 0-docs
description: 为具体项目选型建档、编写 handoff 交接、管理 SDD 规格，按需为官网或开源项目维护 llms.txt，并在代码改动使 README.md、AGENTS.md、DESIGN.md、llms.txt 或示例过期时同步。通用技术问答、仅读代码、纯文字润色、内部等价重构及单独初始化 Git 时跳过。
---

# 0-docs

让未安装个人 skill 的新 `session` 仅凭项目自身文件，就能定位真实入口、遵守业务不变量并完成验收。

- **契约与现状分离**：已批准的规格定义预期行为，源码反映当前实现。实现偏离已批 AC 且仅委托核对或修文档时，保留已批要求并如实报告偏差，不篡改规格迁就错误实现。
- **自包含与 SSOT**：沿用项目既有决定原地修订，全部文档使用项目内相对链接，不依赖个人 skill 路径，也不把本机私有笔记（如 `PRIVATE.md`、`ssh.md`）链入公开文档或清理移动。

| 当前任务 | 查阅章节 |
| --- | --- |
| 新项目建档、handoff 补档、官网/开源仓 `llms.txt` 与最小根目录护栏 | [根目录分工与护栏](references/guide.md#根目录分工与护栏) |
| 编写、批准或替代业务规格（本机 `.specs/` vs 入库 `docs/specs/`） | [SDD 规格管理](references/guide.md#sdd-规格管理) |
| 代码 `diff` 后反查同步说明与示例，或对照源码核查文档差异 | [按 diff 同步与验链](references/guide.md#按-diff-同步与验链) |
