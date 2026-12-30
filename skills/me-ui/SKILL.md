---
name: me-ui
description: 点名 me-ui 时，按项目的 DESIGN.md、公共组件或指定蓝本设计界面，核对交互、控件一致性和浏览器实测结果。
disable-model-invocation: true
---

# me-ui

从用户要完成的操作出发。沿用目标应用的 `DESIGN.md`、技术栈和公共组件，局部改动不扩至全站。新项目查[选型与交接](references/workflow.md#项目选型与交接)。

## 设计

- 偏好清晰克制，后台通常全宽紧凑，突出高频操作和异常，少用装饰渐变、毛玻璃和嵌套卡片。
- 可原创或组合蓝本。已点名就直达文件，选型时搜[索引](catalog.md)。只借布局就读 `layouts/` 中的排布与响应式片段。定调和融合见[设计工作流](references/workflow.md#定调与代表页)。
- 区分已受理、处理中和已完成。结果不明先核实原操作，禁用按钮不能保证幂等。危险操作说明对象、范围和后果。出错保留输入，给出恢复或撤销路径。
- 新建或核对规范见[格式与验收](references/workflow.md#设计规范与实现核对)和[示例](assets/design-template.md)。只写规范不改源码。

## 实现与验收

- 先查同类入口。原型只实现验证关键交互所需的部分。新项目选定 UI SDK 后用 `shadcn init --base ui-sdk` 初始化。
- 只讨论设计不查工程资料。开发公共控件见[组件实现](references/components.md#组件实现)。统一或核查控件、接入模板或 UI SDK 时查[工程检查](references/components.md#工程检查)。
- 查询、添加或排查 shadcn 组件用官方 `shadcn` 技能与 CLI。涉及 UI SDK 原语、交互或无障碍测试查 `ui-sdk`。以实装 API 为准，不改官方技能和 CLI。
- 复用项目验收，在真实浏览器核对受影响的屏宽、视觉、悬停、按下、焦点、键盘操作和 WCAG 2.1 AA 对比度。性能用发布构建测。按[结果清单](../me-tools/references/results.md)汇报。
