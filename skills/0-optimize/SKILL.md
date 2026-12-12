---
name: 0-optimize
description: 全工程源码级降复杂度与性能优化：静态结构与动态性能双基线、4象限 Opportunities/Diagnostics/Passed 诊断，经拍板后分批原子重构并同口径复测。常规功能开发与局部小修不使用。
disable-model-invocation: true
---

# 0-optimize

仅用于全工程优化；单页卡顿在目标页面定向测量。默认先只读测绘与出方案，确认后再改代码。

## 核心原则

1. **全局杠杆优先**：优先合并重叠概念与跨页同构 UI/逻辑（列表行、卡片壳、分页、状态标、弹窗/菜单与状态字典），消除重复链路、死代码/依赖与 I/O/锁瓶颈，不做无依据微观调优。
2. **契约与免动区**：不静默破坏公共 API 与业务语义；`Passed` 模块禁顺手重构。

## 1. 基线测绘（只读）

- 读项目根 `AGENTS.md` / `CLAUDE.md`，记录开工 `git status`。
- **静态快照**：运行 `python <本技能目录>/scripts/baseline_snapshot.py --out <before.json>`（`truncated: true` 须说明）。
- **直接依赖核对**：按模块清单逐项比对直接依赖与源码、配置、脚本引用，复核无引用项的隐式加载和 peer 关系；量化锁文件收益时，用同一工具链在副本对照仅刷新锁文件与试删依赖的差额。
- **跨页同构查重**：横查跨页同构组件与状态字典，按字段名、可选性和类型比对跨文件结构（含未导出的接口和类型别名），再沿调用方核对业务语义。未覆盖的维度列为缺口，完成查重后再判 `Passed`。
- **动态基线**：按 [references/audit-profiles.md](references/audit-profiles.md) 采集适用象限指标（Web 禁测 dev server）。

## 2. 诊断、分批实施与复测

- 输出 4 象限体检总览（**Opportunities → Diagnostics → Passed**）与 Top N 原子批次（目标、AC、回滚方式），先大白话讲影响与待拍板项；L2 方案或用户点名独评时按 `0-review` 复核后请用户批准。
- 按依赖从底层分批落地，每批独立可编译、测试全绿、可单独回滚；未达预期即回退。
- 收尾复用最终代码上同配置、同用例及同范围的有效测量；仅补测缺失或受后续改动影响的指标。用同口径结果和 `baseline_snapshot.py --compare <before.json>` 输出改前/改后对比卡。常规改动由主会话核验，L2 或用户点名独评时按 `0-review` 独立评审。交付不超过 10 行。
