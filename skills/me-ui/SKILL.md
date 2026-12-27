---
name: me-ui
description: 界面定调、交互流程设计与可用性走查、页面或组件开发、控件一致性检查、制定或核对 DESIGN.md、视觉评审与浏览器验收。只改文案、原样复用已有公共组件或读规范了解项目时跳过。
---

# me-ui

按用户任务决定信息主次、布局和操作路径。遵守项目根 `DESIGN.md` 和已确认设计，局部改动不扩至全站。

## 设计

- 偏好清晰克制，后台通常全宽紧凑，突出高频操作和异常，少用装饰渐变、毛玻璃和嵌套卡片。
- 可原创，也可组合布局、风格和品牌。点名蓝本按文件名查对应片段。只借布局就读 `layouts/` 下文件开头的排布与响应式段落。选型时搜索[索引](catalog.md)匹配行，定调、融合和规范校验见[设计工作流](references/workflow.md)。
- 区分已受理、处理中和已完成。结果不明先核实原操作，禁用按钮不能保证幂等。危险操作说明对象、范围和后果。出错保留输入，给出恢复或撤销路径。
- 新建规范按 Google `DESIGN.md` 格式写中文正文，见 `designmd spec` 和[示例](assets/design-template.md)。只写规范不改源码。

## 实现与验收

- 既有项目沿用原栈，先查同类入口，复用公共组件。原型用能验证关键交互的最小实现。
- 独立静态页和离线工具默认原生 HTML/CSS/JS，零构建。新业务系统或后台默认 React + TypeScript + Tailwind CSS + shadcn/ui（`shadcn init --base ui-sdk`），另选时说明取舍。
- 只讨论设计不预读工程资料。开发公共控件见[组件实现](references/components.md#组件实现)。统一或核查控件、接入模板或 UI SDK 时查[工程检查](references/components.md#工程检查)。
- 查询、添加或排查 shadcn 组件用官方 `shadcn` 技能与 CLI。涉及 UI SDK 原语、交互或无障碍测试查 `ui-sdk`。以实装 API 为准，不改官方技能和 CLI。
- 复用项目验收，在真实浏览器核对受影响的屏宽、视觉、悬停、按下、焦点、键盘操作和 WCAG 2.1 AA 对比度。性能用发布构建测。点名执行后按[结果清单](../me-tools/references/results.md)汇报。
