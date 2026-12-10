---
name: me-ui
description: 个人 UI 设计工作流：React/Vue（shadcn/ui / shadcn-vue）组件选型或迁移、新建页面或公共组件、DESIGN.md、界面设计与评审、页面验收、浏览器排查及前端性能测量。仅改文案或沿用现成模式的小改不触发。
---

# 个人 UI 设计工作流

以用户本次要求和项目根 `DESIGN.md` 为准。新项目或明确重新选型时，强制统一使用 **shadcn（React 用 `shadcn/ui`，Vue 用 `shadcn-vue`）**；既有项目沿用现成体系不臆断迁移。

同级元素沿用项目规范和公共样式。用户要求与现状不一致时，先核对是否已有页面偏离规范；确需改变规范时，说明影响范围，确认全局调整或局部例外。

- 参考大厂品牌规范（84 套原始 `DESIGN.md`，含 12 套精选）→ 按需查 [brands-catalog.md](brands-catalog.md) 只读选中的 1 份，或用 [preview.html](preview.html) 浏览；选美学流派用 `me-style`。
- 新项目/大模块构思、重设计或局部精修节奏 → 读 [设计工作流](references/workflow.md)
- 构思代表页、打磨界面或解释截图为何失衡时，按页面任务查[视觉设计与自评](references/visual-design.md)；纯性能排查无需读。
- 新建页面或换风格，先看[个人风格红线](references/components.md#个人风格红线)。组件选型/迁移、公共控件复用、建立或调整 `DESIGN.md` 时读同文件。
- 实机验收、视觉/体验评审、浏览器排查或前端性能测量 → 读 [页面验证与评审](references/verification.md)
