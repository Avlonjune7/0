---
name: 0-optimize
description: 全工程降复杂度与性能优化，或单独扫描项目结构、排查工作区清理候选。按范围只读诊断，确认后再改动。常规开发和局部小修不使用。
disable-model-invocation: true
---

# 0-optimize

只查结构或清理候选时做[工作区扫描](references/workspace.md)即停，跳过性能测量。

## 只读诊断

复用项目基线，从完整任务的入口与等待定位高频或秒级开销，单页卡顿只测目标页。

- Agent 项目查常驻指令、技能、参考、工具返回、分工与重复验收。同任务先核质量，再比读取量、工具轮次和耗时。用 [stats.py](../0-learn/scripts/stats.py) 定位长输出、重复读和非零退出，回看原例。字符数或局部计时不能证明整体提速。
- 资源影响决策时按[测量口径](references/audit-profiles.md#进程与并发)实测 CPU 时间、峰值内存及并发吞吐量。
- 静态快照用 `python <本技能目录>/scripts/baseline_snapshot.py --out <before.json>`，注明截断。按[场景](references/audit-profiles.md)选动态指标，Web 测生产构建。
- 对照源码、配置与脚本逐项查直接依赖、隐式加载和 peer 关系。在副本用同工具链仅刷新锁文件，扣除这部分变化。
- UI 跨页查组件和状态字典，按字段、可选性、类型（含未导出别名）与调用语义比对。列明缺口，查重后再判 `Passed`。

## 取舍与复测

先报业务影响和待拍板项，再列适用的四象限结果（Opportunities → Diagnostics → Passed），按收益排批次、目标、AC 和回滚方式。

批准后按依赖分批实施，保留公共契约与业务语义，跳过已达标的非热点。每批独立构建、测试和回滚，未达预期回退本批，补测缺失和受影响项。用 `baseline_snapshot.py --compare <before.json>` 与同口径实测简明交付前后对比。
