---
name: me-ui
description: 个人 UI 设计系统与工作流（设计参考：84 品牌蓝本 + 151 套风格与布局）：新项目/独立页面/换肤视觉定调、React + shadcn/ui（ui-sdk）组件开发、新建页面或组件（含沿用 DESIGN.md 新增的业务组件）、界面设计与评审、页面验收、浏览器排查及前端性能测量。仅改文案或沿用现成模式的小改（如复用已有组件加一项）不触发。
---

# 个人 UI 设计系统与工作流

按需求和根 `DESIGN.md` 复用组件与同级样式。冲突先核对偏差，确认全局调整或局部例外。唯一前端技术体系为 `React + TypeScript + Tailwind CSS + shadcn/ui`（`--base ui-sdk`），组件 CLI 与底层行为直接调用已安装的官方 `shadcn` / `ui-sdk` Skill 与官方文档。

## 按任务选读

- 既有项目增量跳过视觉定调。新页面看[个人风格红线](references/components.md#个人风格红线)，唯一底座门禁、公共控件或设计规范查[组件与 Token](references/components.md)对应段。
- 页面验收、体验评审、浏览器排查或性能测量查[验证](references/verification.md)。纯排障和性能任务到此即可。
- 视觉构思、打磨或截图诊断查[视觉自评](references/visual-design.md)。新项目、大模块、重设计或精修按[工作流](references/workflow.md)对应场景执行。

## 需要定调时

新项目、换肤或获准独立定调时只选一份主参考。已定路径直接读，已知名称只查[品牌](brands-catalog.md)或[风格](styles-catalog.md)对应行，不重选。仅有需求或预览台复选时按[选型流程](references/workflow.md#按场景选型)比较，只读入选蓝本。

84 套品牌与 136 套风格可作主参考，后者含滚动叙事、视差杂志、横滚画廊。另有 15 套布局可按页面或区域叠加，注明用途。用户预览入口为 `D:\project\design-preview\dist\index.html`，实施无需加载。
