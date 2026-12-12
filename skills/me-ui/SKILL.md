---
name: me-ui
description: 个人 UI 设计系统与工作流（设计参考：84 品牌蓝本 + 151 套风格与布局）：新项目/独立页面/换肤视觉定调、React/Vue（shadcn/ui / shadcn-vue）组件选型或迁移、新建页面或公共组件、DESIGN.md、界面设计与评审、页面验收、浏览器排查及前端性能测量。仅改文案或沿用现成模式的小改不触发。
---

# 个人 UI 设计系统与工作流

以本次需求和根 `DESIGN.md` 为准。沿用项目组件与同级页面样式，有冲突先核对偏差，再确认全局调整还是局部例外。新项目或明确重新选型时用 shadcn（React 用 `shadcn/ui`，Vue 用 `shadcn-vue`）。

## 按任务选读

- 既有项目增量跳过选型。新页面看[个人风格红线](references/components.md#个人风格红线)，公共控件、迁移或设计规范查[组件与 Token](references/components.md)对应段。
- 页面验收、体验评审、浏览器排查或性能测量查[验证](references/verification.md)。纯排障和性能任务到此即可。
- 视觉构思、打磨或截图诊断查[视觉自评](references/visual-design.md)。新项目、大模块、重设计或精修按[工作流](references/workflow.md)对应场景执行。

## 需要定调时

新项目、换肤或获准独立定调的页面只选一份主参考。已定路径直接读取，仅有明确名称时在[品牌索引](brands-catalog.md)或[风格索引](styles-catalog.md)定位对应行，不重选。仅有需求或收到预览台复选指令时，按[选型流程](references/workflow.md#按场景选型)比较候选。按需读入选蓝本，不展开整份索引。

84 套品牌与 136 套风格可作主参考，后者含滚动叙事、视差杂志、横滚画廊。另有 15 套布局可按页面或区域叠加，注明用途。用户预览入口为 `D:\project\design-preview\dist\index.html`，实施无需加载。
