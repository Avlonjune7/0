---
name: me-ui
description: 界面定调、页面和组件开发、DESIGN.md、shadcn/ui 与 UI SDK、视觉评审和浏览器验收。只改文案或原样复用组件时跳过。
---

# me-ui

## 个人偏好

偏好清晰、克制、少重复。后台默认全宽紧凑，常用操作和异常优先，少用装饰性渐变、毛玻璃和层层嵌套卡片。已有项目以根 `DESIGN.md` 和已确认设计为准；偏好不作硬性验收标准。换肤、改全站变量、新建或修改设计规范、迁移组件库须有对应授权。

## 技术选择与分工

既有项目局部修改沿用原技术栈和公共组件，不顺带迁移。独立静态页或轻量离线工具用原生 HTML/CSS/JS。

新建正式业务系统和管理后台默认 React + TypeScript + Tailwind CSS + shadcn/ui。交互底座只用 UI SDK，不为预设或排错换底座。确需其他方案时先说明取舍。

- 新建设计规范时使用 Google DESIGN.md，格式以本机 `designmd spec` 为准，正文用中文。参考[项目示例](assets/design-template.md)，按[规范与实现核对](references/workflow.md#设计规范与实现核对)验证。只整理规范时不改源码、不建画廊、不全量装组件。
- 组件选用与组合查官方 `shadcn` 技能。全局 CLI 初始化用 `shadcn init --base ui-sdk`，按需取组件，PowerShell 查询示例 `shadcn search '@shadcn' -q dialog`。
- 交互原语与可访问性测试查官方 `ui-sdk` 技能，API 以项目实装版本为准。

官方技能和 CLI 直接使用原版。个人约定只在本工作流维护。

## 按需参考

- [定调、代表页确认与蓝本检索](references/workflow.md)（可直接原创，需范例再查[蓝本索引](catalog.md)）。
- [UI SDK 组件规范与工程检查](references/components.md#工程检查)（初始化、迁移或评审时核对底座、依赖与样式层顺序，并在真实浏览器验证受影响视图与交互；性能测量使用发布构建）。
