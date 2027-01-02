---
name: 0-ui
description: 点名 0-ui 时使用。处理前端技术选型、管理后台起盘与重构、独立静态页和离线小工具、主题配色、DESIGN.md 与浏览器验收。
disable-model-invocation: true
---

# 0-ui

- **存量维护**　沿用项目技术栈、公共组件和 `DESIGN.md`，局部修改不扩大为迁移或全站换肤。
- **新建或获准迁移**　交互原语统一用 `ui-sdk`。独立静态页和离线工具用原生 HTML/CSS/JS，复杂交互按精确版本引入 `@ui-sdk/web`。
- **管理后台**　新建、获准迁移或涉及母版主题、控件及验收约定时，先读[母版继承与验收](references/admin.md)。其他任务跳过。
- **shadcn/ui 项目**　基础组件必须复用项目已有实现。缺少时先从官方 registry 引入匹配当前底座的源码，再做必要微调。业务组件组合已有组件及变体，禁止手写仿制或绕过组件层直接封装同类原语。只有核实官方组件及其组合都无法满足时，才在公共层补缺，记录缺口和范围。查询失败不算缺失。

## UI SDK 项目

新增或排查组件时，先查锁定版本的 `node_modules/@ui-sdk/*/docs/llms.txt` 和对应 API，按需参考官方 `ui-sdk`、`shadcn` 技能。

直接依赖和源码 import 均排除 `radix-ui`、`@radix-ui/*`、`@base-ui/*`、`react-aria`、`react-aria-components`、`@react-aria/*`、`reka-ui`、`cmdk`、`sonner`、`react-day-picker`、`input-otp`。

## 通用交互与验收

控件有明确唯一的 accessible name，同行操作区分动作与目标。用组件事件同步状态，破坏性确认按钮标注 `data-agent-confirm="<具体操作后果>"`。按项目需要用 `registerTools` 暴露 WebMCP。

交付前跑通项目总验收。优先用 Harness 原生浏览器验证交互，无 GUI 时用项目无头浏览器测试。局部改动补验自动测试未覆盖的受影响交互。
