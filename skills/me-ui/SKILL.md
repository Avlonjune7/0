---
name: me-ui
description: 个人 UI 设计系统与工作流（设计参考：84 品牌蓝本 + 151 套风格与布局）：新项目/独立页面/换肤视觉定调、React/Vue（shadcn/ui / shadcn-vue）组件选型或迁移、新建页面或公共组件、DESIGN.md、界面设计与评审、页面验收、浏览器排查及前端性能测量。仅改文案或沿用现成模式的小改不触发。
---

# 个人 UI 设计系统与工作流

以用户本次要求和项目根 `DESIGN.md` 为准。新项目或明确重新选型时，强制统一使用 **shadcn（React 用 `shadcn/ui`，Vue 用 `shadcn-vue`）**；既有项目沿用现成体系不臆断迁移。

同级元素沿用项目规范和公共样式。用户要求与现状不一致时，先核对是否已有页面偏离规范；确需改变规范时，说明影响范围，确认全局调整或局部例外。

- **设计参考（严禁批量加载全库，按需只读选中的 1 份主参考；叠加可选布局时再按需读对应布局文档）**：
  - **品牌蓝本**（84 套，`brands/` 为唯一真相源）→ 查 [brands-catalog.md](brands-catalog.md)
  - **风格蓝本**（136 套：133 视觉风格 + 3 套完整视觉版式 `scrollytelling` / `parallax-editorial` / `horizontal-gallery`，`styles/` 为唯一真相源）→ 查 [styles-catalog.md](styles-catalog.md)
  - **可选布局参考**（15 套纯内容排布，见 [styles-catalog.md](styles-catalog.md)）：始终可选、不占主参考名额，借用时须注明用于具体页面或区域。
  - 独立离线工作台统一预览：`D:\project\design-preview\dist\index.html`（AI 执行任务时无需读取）
- **三层视觉统一机制**：
  1. **选型层**（仅新项目、明确换肤或获准独立定调的单页，单页例外仅作用于该页面）：从**品牌蓝本**或**风格蓝本**二选一作为唯一主参考（可选布局参考按需叠加并注明页面/区域）。
  2. **规范层**：用代表页单文件黄金骨架 HTML 补齐业务细节并肉眼确认 → 固化为目标项目根 `DESIGN.md` 与 `shadcn` 语义 Token。
  3. **执行层**（既有项目常规增量）：直接沿用项目根 `DESIGN.md` 与公共控件并跳过选型，按规范铺开并过实机验收。
- 新项目/大模块构思、重设计或局部精修节奏 → 读 [设计工作流](references/workflow.md)
- 构思代表页、打磨界面或解释截图为何失衡时，按页面任务查[视觉设计与自评](references/visual-design.md)；纯性能排查无需读。
- 新建页面或换风格，先看[个人风格红线](references/components.md#个人风格红线)。组件选型/迁移、公共控件复用、建立或调整 `DESIGN.md` 时读同文件。
- 实机验收、视觉/体验评审、浏览器排查或前端性能测量 → 读 [页面验证与评审](references/verification.md)
