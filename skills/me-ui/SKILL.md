---
name: me-ui
description: 界面定调、页面和组件开发、DESIGN.md、shadcn/ui 与 UI SDK、视觉评审和浏览器验收。只改文案或原样复用组件时跳过。
---

# me-ui

## 个人偏好

偏好清晰、克制、少重复。后台默认全宽紧凑，常用操作和异常优先，少用装饰性渐变、毛玻璃和层层嵌套卡片。已有项目以根 `DESIGN.md` 和已确认设计为准；偏好不作硬性验收标准。换肤、改全站变量、新建或修改设计规范、迁移组件库须有对应授权。

## 技术选择

既有项目局部修改沿用原技术栈和公共组件，不顺带迁移。独立静态页或轻量离线工具用原生 HTML/CSS/JS。

新建正式业务系统和管理后台默认 React + TypeScript + Tailwind CSS + shadcn/ui，交互底座只用 UI SDK（项目需其他方案时先说明取舍）。使用全局 CLI 执行 `shadcn init --base ui-sdk`，不为预设或排错换底座；按需从 `@shadcn` 取组件，PowerShell 查询示例 `shadcn search '@shadcn' -q dialog`。组件组合查官方 `shadcn` 技能，行为原语与可访问性测试查官方 `ui-sdk` 技能，API 以项目实装版本为准。

## 按需参考

- [定调、代表页确认与蓝本检索](references/workflow.md)（可直接原创，需范例再查[蓝本索引](catalog.md)）。
- [工程设计模板](assets/design-template.md)（只整理规范时不改源码、不建画廊、不全量装组件）。
- [UI SDK 组件规范与工程检查](references/components.md#工程检查)（初始化、迁移或评审时核对底座、依赖与样式层顺序，并在真实浏览器验证受影响视图与交互；性能测量使用发布构建）。
