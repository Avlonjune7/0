---
name: me-ui
description: 个人 UI 设计工作流：React/Vue（shadcn/ui / shadcn-vue）组件选型或迁移、新建页面或公共组件、DESIGN.md、界面设计与评审、页面验收、浏览器排查及前端性能测量。仅改文案或沿用现成模式的小改不触发。
---

# 个人 UI 设计工作流

以用户本次要求和项目根 `DESIGN.md` 为准。新项目或明确重新选型时，强制统一使用 **shadcn（React 用 `shadcn/ui`，Vue 用 `shadcn-vue`）**；既有项目沿用现成体系不臆断迁移。

同级元素沿用项目规范和公共样式。用户要求与现状不一致时，先核对是否已有页面偏离规范；确需改变规范时，说明影响范围，确认全局调整或局部例外。

- 参考大厂品牌规范（84 套原始 `DESIGN.md`，含 12 套精选，`me-ui/brands/` 为 AI 唯一真相源）→ 按需查 [brands-catalog.md](brands-catalog.md) 只读选中的 1 份，或用独立离线工作台 `D:\project\design-preview\dist\index.html` 浏览；选美学流派用 `me-style`。
- **三层视觉统一机制**：
  1. **选型层**：项目启动或明确换肤时，在 `D:\project\design-preview\dist\index.html` 挑定 **1 套主规范**（品牌蓝本或 `me-style` 流派，按需局部借用具体到页面/组件）。
  2. **规范层**：先出最小单文件黄金骨架 HTML 肉眼确认 → 固化为目标项目根 `DESIGN.md` 与 `shadcn` 语义 Token。
  3. **执行层**：后续增量页面与组件一律只认该项目根 `DESIGN.md` 与公共控件，并过实机验收，不中途重新挑风格。
- 新项目/大模块构思、重设计或局部精修节奏 → 读 [设计工作流](references/workflow.md)
- 构思代表页、打磨界面或解释截图为何失衡时，按页面任务查[视觉设计与自评](references/visual-design.md)；纯性能排查无需读。
- 新建页面或换风格，先看[个人风格红线](references/components.md#个人风格红线)。组件选型/迁移、公共控件复用、建立或调整 `DESIGN.md` 时读同文件。
- 实机验收、视觉/体验评审、浏览器排查或前端性能测量 → 读 [页面验证与评审](references/verification.md)
