---
name: me-ui
description: 界面定调、页面和组件开发、DESIGN.md、shadcn/ui 与 UI SDK、视觉评审和浏览器验收。只改文案或原样复用组件时跳过。
---

# me-ui

## 个人偏好

偏好清晰、克制、少重复。后台通常全宽紧凑，常用操作和异常优先，少用装饰性渐变、毛玻璃和层层嵌套的卡片。已有项目以根 `DESIGN.md` 和已确认的设计为准。偏好不作硬性验收标准。换肤、改全站变量、新建或修改设计规范、迁移组件库须有对应授权。

## 技术选择

既有项目局部修改沿用项目技术栈和公共组件，不顺带迁移。独立静态页或轻量工具可用原生 HTML/CSS/JS。

新建正式业务系统和管理后台默认 React + TypeScript + Tailwind CSS + shadcn/ui。项目需要其他方案时说明取舍。选用 shadcn/ui 时交互底座只用 UI SDK。

用全局 CLI 执行 `shadcn init --base ui-sdk`，不为预设或排错换底座。按需从 `@shadcn` 取组件，PowerShell 查询示例 `shadcn search '@shadcn' -q dialog`。组件组合查官方 `shadcn` 的 UI SDK 规则，交互和测试查官方 `ui-sdk`，API 以项目版本为准。

## 按需参考

- [首次定调与换肤](references/workflow.md)。可以原创，需要范例再查[蓝本索引](catalog.md)。
- [工程设计模板](assets/design-template.md)。只整理规范时不改实现，不附带画廊或全量安装。
- [组件开发与迁移](references/components.md)。
- [实机验收与性能排查](references/verification.md)。
