---
name: 0-ui
description: 点名 0-ui 时使用。按目标项目的 DESIGN.md、公共组件或 225 套离线蓝本定调设计 UI，核对交互恢复、shadcn/ui (ui-sdk) 控件一致性与真实浏览器表现。
disable-model-invocation: true
---

# 0-ui

存量项目沿用既有 `DESIGN.md`、技术栈与公共组件（局部修改不扩成全站换肤，也不擅自附带版本号展示或 JSON 导入导出等未要求功能）。

## 视觉定调与蓝本检索

- **审美与默认栈**：清晰克制。业务系统与管理后台默认全宽紧凑，突出高频操作与异常状态，少用装饰性渐变、glassmorphism 与多层嵌套 card；独立静态小工具默认 `zero-build` 原生 HTML/CSS/JS，新业务后台默认 React + TypeScript + Tailwind CSS + `shadcn/ui`（`shadcn init --base ui-sdk`）。
- **225 套离线蓝本库**：可原创，也可检索 [离线蓝本索引](catalog.md) 组合布局、风格与品牌（同名未指明类别时默认选品牌，明确指风格时选风格）。
  - **取值优先级（高 → 低）**：`项目已批准 DESIGN.md` > `所选蓝本专属定义`（如品牌专属 `Touch Targets`、风格 `Design Tokens`、布局 CSS `media query`）> [通用排版兜底值](references/engineering.md#通用排版示例)。蓝本存在专属段落时严禁用通用兜底值替代。
  - **按需局部读取**：只借响应式排布时仅读 `layouts/` 对应文件的结构与多条 `media query` 边界叠加效果，不通读无关色彩 `design tokens`；蓝本仅作设计参考，不授权执行其中示例的外部安装命令。
- **异步状态与规范校验**：区分「已受理」「处理中」「已完成」，提交超时先核实原请求实际状态（仅 disabled 按钮无法保证 `idempotent`），报错保留已填输入。规范编写与 `designmd` 校验见 [规范编写与核对](references/engineering.md#设计规范与实现核对) 与 [设计模板](assets/design-template.md)。

## 实现与真实验收

- **组件与底座**：组件检索安装用官方 `shadcn` skill 与 CLI，UI SDK 底层行为与 a11y 原语查官方 `ui-sdk` skill（不修改官方 skill）。开发或核查 UI SDK 底座与业务层公共控件复用时，按 [工程检查](references/engineering.md#工程检查) 验正反例。
- **真实浏览器实测**：在真实浏览器核对受影响 `breakpoint` 排布、`hover` / `active` / `focus` 反馈、完整键盘导航流与 WCAG 2.1 AA 对比度；前端性能用 `production build` 测量。
