---
name: 0-review
description: 点名 0-review 或明确要求独立评审时使用，普通评审跳过。只读核查实现、测试和说明，可指定规格、提交或局部变更。
disable-model-invocation: true
---

# 0-review

按 [Git 范围与覆盖](../me-tools/references/git-scope.md)确定评审对象。区分 Git index 与 working tree 或需要只读沙箱时查[混合变更与只读隔离](references/git-scope.md)。

Codex 启动只读 `reviewer` subagent，`fork_turns: "none"`，不继承主线程历史。紧密耦合的调用链交同一评审员，独立模块按需分组。交代根目录、范围、排除项和接口归属，只传原始需求、已批决定和证据。无法独评要说明。一并委托修复时，由主线程核实后处理。

评审员沿真实入口核对实现、文档、已批要求和测试，警惕只靠 mock 或弱断言。UI 对照根 `DESIGN.md`。按模块回传仓库相对路径、实查依据和缺口。共享检查由主线程统一完成。

主线程按[结果清单](../me-tools/references/results.md)汇报，区分实现偏差、过期指引和待决问题，说明现有防护。指定等级只过滤输出，仍报缺口。检查失败本身不足以判 P0。只列有内容的等级。

- 🔴 **P0 阻塞**。重大损失、泄露、核心业务错误或不可用。
- 🟡 **P1 缺陷**。局部或边界错误，可能有替代方案。
- 🔵 **P2 建议**。可选改进。
