---
name: 0-ui
description: 点名 0-ui 时使用。基于最新版 satnaing/shadcn-admin 完整框架统一构建与验收管理后台，维护或核对轻量 DESIGN.md 设计契约，处理起盘裁剪、src/styles/theme.css 纯换色定制、公共组件一致性与真实浏览器实测。
disable-model-invocation: true
---

# 0-ui · Shadcn Admin 前端大一统

新建管理后台统一基于最新版 `satnaing/shadcn-admin` 完整框架（纯前端置项目根，Go + Web 项目置于 `web/`）；独立单页离线小工具采用 `zero-build` 原生 HTML/CSS/JS；存量老项目沿用既有 `DESIGN.md`、技术栈与公共组件（局部修改不扩成全站换肤，不擅自添加版本号展示或导入导出等未要求功能）。

## 1. 起盘拉取与框架裁剪

- **固定技术栈（禁擅自换底座）**：直接浅克隆上游最新 `https://github.com/satnaing/shadcn-admin.git` 并移除原 `.git`，原样沿用其固定技术栈（`pnpm` + React 19 + Vite + TypeScript + Tailwind CSS v4 + 原装 `shadcn/ui` Radix 组件 + TanStack Router / Query / Table + React Hook Form + Zod + Zustand），不改换其他 `headless` 底座。
- **留壳去假**：
  - **保留核心框架壳子**：`src/components/layout/`（`authenticated-layout`、`app-sidebar`、`header`、`main`、`nav-group`、`nav-user`、`top-nav`）、`src/components/ui/`、`src/components/data-table/`（`toolbar`、`faceted-filter`、`column-header`、`pagination`、`view-options`、`bulk-actions`）、全局 `CommandMenu` 搜索、亮暗切换、`src/routes/__root.tsx`、`_authenticated/route.tsx` 及错误页（按实际业务决定 `auth`、`dashboard`、`settings`、`users` 留存）。
  - **清理无关示例**：移除 `sidebar-sponsors.tsx` 及业务不需要的 Demo 模块（如 `src/features/{apps,chats,tasks}`、对应 `src/routes/_authenticated/*` 示例路由与 `@faker-js/faker` 假数据），同步更新 `src/components/layout/data/sidebar-data.ts` 导航菜单，并运行 `pnpm knip` 与 `pnpm build` 确认无死文件、无残留依赖与断链路由。

## 2. 原版设计体系、纯换色与 `DESIGN.md`

- **保留原版设计体系**：严格沿用 `shadcn-admin` 原版侧栏排布、紧凑间距层级、卡片边框、表格工具栏与表单交互范式；不混入毛玻璃（glassmorphism）、装饰性渐变或多余嵌套卡片。
- **色值唯一真源（`src/styles/theme.css`）**：默认**仅替换 `src/styles/theme.css` 中 `:root` 与 `.dark` 的 OKLCH 语义配色变量**（`--primary`、`--background`、`--card`、`--accent`、`--border`、`--ring`、`--sidebar-*`、`--chart-1..5`、`--radius`），其余视觉与结构仅在用户明确要求时按需调整。
- **轻量 `DESIGN.md` 契约**：根目录 `DESIGN.md` 记录项目主题定位、相对 `shadcn-admin` 原版的裁剪与定制边界、组件选用规则（如 `Dialog` vs `Sheet`）及关键交互状态约定（具体色值直接引用 `src/styles/theme.css` 为 SSOT，不重复手抄色值表）；仅要求编写或核对 `DESIGN.md` 时不改业务源码，实现偏离 `DESIGN.md` 时如实报告。

## 3. 控件统一与真实验收

- **公共控件复用**：新增基础组件使用官方 `shadcn` skill 与 `shadcn add`；业务层（`src/features`、`src/routes`）一律复用 `src/components/ui/*` 与 `src/components/data-table/*`。获准接入静态门禁时，可将 [business-controls.yaml](assets/business-controls.yaml) 复制进项目拦截业务层手写原生 `<select>`、`<textarea>`、checkbox/radio 及自制 `dialog` / `switch` 角色（`<input type="file">` 等合理例外按具体路径精确豁免）：

```powershell
ast-grep scan --rule checks/business-controls.yaml src/features src/routes
```

- **交互恢复与浏览器实测**：交互控件具备 `accessible name`，异步提交区分受理/处理中/完成（超时先核实原请求实际状态，报错保留已填输入）。交付前跑通 `pnpm lint` 与 `pnpm build`，并在真实浏览器实测亮/暗双态对比度、窄屏抽屉侧栏、完整键盘导航流与 `DataTable` 筛选分页交互。
