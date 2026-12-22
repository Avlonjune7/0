---
name: me-ui
description: 个人 UI 设计系统与工作流（84 品牌蓝本 + 151 套风格与布局）：前端初始化、shadcn/ui 注册表查询与组件开发、UI SDK 底座检查与迁移、新项目/独立页面/换肤定调、新建页面或组件、界面评审、页面验收、浏览器排查及前端性能测量。仅改文案或原样复用已有组件不触发。
---

# 个人 UI 设计系统与工作流

唯一前端体系为 React + TypeScript + Tailwind CSS + shadcn/ui，交互底座只用 UI SDK。本机统一使用全局 `shadcn`，初始化用 `shadcn init --base ui-sdk`。执行官方示例时保留子命令和参数，跳过临时下载，预设不得改变底座。视觉沿用根 `DESIGN.md` 与同级样式，冲突时先确认调整范围。

## 按任务选读

- 初始化、组件开发、注册表查询与迁移按[组件与底座门禁](references/components.md#唯一技术体系与强制门禁)执行。既有项目增量跳过视觉定调。新页面看[个人风格红线](references/components.md#个人风格红线)。
- 页面验收、体验评审、浏览器排查或性能测量查[验证](references/verification.md)。纯排障和性能任务到此即可。
- 视觉构思、打磨或截图诊断查[视觉自评](references/visual-design.md)。新项目、大模块、重设计或精修按[工作流](references/workflow.md)对应场景执行。

## 需要定调时

新项目、换肤或获准独立定调时，按实际需求选择主参考，保持整体视觉一致。已定路径直接读，已知名称只查[品牌](brands-catalog.md)或[风格](styles-catalog.md)对应行，不重选。仅有需求或预览台复选时按[选型流程](references/workflow.md#按场景选型)比较，只读入选蓝本。

84 套品牌与 136 套风格可作主参考，后者含滚动叙事、视差杂志、横滚画廊。另有 15 套布局可按页面或区域叠加，注明用途。用户预览入口为 `D:\project\design-preview\dist\index.html`，实施无需加载。
