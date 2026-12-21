---
name: 0-optimize
description: 全工程降复杂度与性能优化，或单独扫描项目结构、排查工作区清理候选。按范围只读诊断，确认后再改动。常规开发和局部小修不使用。
disable-model-invocation: true
---

# 0-optimize

只查结构或清理候选时做[工作区扫描](references/workspace.md)即停，跳过性能测量。

## 只读诊断

复用项目基线，从完整任务的入口与等待定位高频或秒级开销，单页卡顿只测目标页。

- Agent 项目查常驻指令、技能、参考、工具返回、分工与重复验收。同条件先比质量、返工、漏验、越权和人工介入，再比端到端耗时、Token 和维护成本。用 [stats.py](../0-learn/scripts/stats.py) 定位长输出、重复读和非零退出，回看原例。字符数或局部计时不能证明整体提速。
- 资源影响决策时按[测量口径](references/audit-profiles.md#进程与并发)实测 CPU 时间、峰值内存及并发吞吐量。
- 需要对比项目结构时用 `python -B <本技能目录>/scripts/baseline_snapshot.py --out <before.json>`，注明截断。按[场景](references/audit-profiles.md)选动态指标，Web 测生产构建。
- 精简依赖时对照源码、配置与脚本查直接依赖、隐式加载和 peer 关系。在副本用同工具链仅刷新锁文件，扣除这部分变化。
- UI 跨页查组件和状态字典，按字段、可选性、类型（含未导出别名）与调用语义比对。列明已查范围和缺口。

## 取舍与复测

按影响说明证据、收益、风险和验证方式，区分已证实与待验证。批准后按依赖实施，保留契约、语义和回滚路径。同条件复测原场景，排除减验造成的假收益，质量退步不采纳。结构快照用 `baseline_snapshot.py --compare <before.json>` 对比。
