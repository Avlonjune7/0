---
name: 0-optimize
description: 全工程源码级降复杂度与性能优化：静态结构与动态性能双基线、4象限 Opportunities/Diagnostics/Passed 诊断，经拍板后分批原子重构并同口径复测。常规功能开发与局部小修不使用。
disable-model-invocation: true
---

# 0-optimize

从全局视角降复杂度与提性能。默认先只读测绘与出方案，确认后再改代码。

## 核心原则

1. **全局杠杆优先**：消除跨模块重复链路、无价值抽象与架构级 I/O / 锁 / 序列化瓶颈，不做无依据微观调优（如盲套 `memo`）。
2. **契约与免动区**：不静默破坏公共 API 与业务语义；列入 `Passed` 的模块禁顺手重构；确认无用的死代码/依赖一并清理。

## 1. 基线测绘（只读）

- 读项目根 `AGENTS.md` / `CLAUDE.md`，记录开工 `git status`。
- **静态快照**：运行 `python <本技能目录>/scripts/baseline_snapshot.py --out <before.json>`（若 `truncated: true` 须说明未全量扫描）。
- **动态基线**：按 [references/audit-profiles.md](references/audit-profiles.md) 采集适用象限指标（Web 禁测 dev server）。

## 2. 诊断、分批实施与复测

- 输出 4 象限体检总览（**Opportunities → Diagnostics → Passed**）与 Top N 原子批次（目标、AC、回滚方式），先大白话讲影响与待拍板项；跨 ≥ 3 模块或高风险方案按 `0-review` 复核后请用户批准。
- 按依赖从底层分批落地，每批独立可编译、测试全绿、可单独回滚；未达预期即回退。
- 收尾用同口径命令和 `baseline_snapshot.py --compare <before.json>` 输出改前/改后对比卡，按 `0-review` 做收尾评审，交付不超过 10 行。
