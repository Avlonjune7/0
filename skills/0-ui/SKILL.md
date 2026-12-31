---
name: 0-ui
description: 点名 0-ui 时使用。处理前端技术选型、管理后台起盘与重构、独立静态页和离线小工具、主题配色、DESIGN.md 与浏览器验收。
disable-model-invocation: true
---

# 0-ui · 前端大一统（`ui-sdk` 唯一底座 + `ui-sdk-admin`）

所有前端项目的交互原语唯一锁定 `ui-sdk`，管理后台以 `ui-sdk-admin` 为唯一应用框架母版（新建纯前端项目置仓根；Go + Web 项目的 `go.mod` 放仓根、前端放 `web/`）。独立静态页与离线小工具采用 `zero-build` 原生 HTML/CSS/JS，需 Select / Dialog / Popover / Tabs 等复杂交互行为时使用锁定精确版本的 `@ui-sdk/web`。未委托框架迁移的存量项目日常维护沿用既有 `DESIGN.md`、技术栈与公共组件，局部修改不扩成全站换肤。

## 1. 框架完整继承与业务按需裁剪/迁移

新建项目完整复制母版后裁剪，存量后台重构完整替换框架层后按需迁入业务——**两者最终必须共享完全一致的母版框架底座**；严禁通过零散挑组件、手写仿制样式或重新拼装来替代母版框架，业务差异优先通过配置、组合与扩展实现：

- **母版拉取与框架整套继承**：从本机 `~/project/ui-sdk-admin` 或浅克隆 `https://github.com/Avlonjune7/ui-sdk-admin.git` 获取母版（移除原 `.git`），沿用固定技术栈（`pnpm` + React 19 + Vite + TypeScript + Tailwind CSS v4 + `shadcn/ui` `--base ui-sdk` + TanStack Router / Query / Table + React Hook Form + Zod + Zustand）。通过程序原样批量复制完整继承框架层（`src/styles/`、`src/context/`、`src/components/{layout,ui,data-table}/`、全局 `CommandMenu` / `ConfigDrawer` / `NotificationBell` / `ConfirmDialog` / `<Can>`、`src/lib/` 请求与错误底座、`src/stores/auth-store.ts`、`src/hooks/`、`src/routes/__root.tsx`、`_authenticated/route.tsx` 及 `errors`），减少 AI 重新手写壳层的偏差与上下文消耗。
- **业务按需迁移与去假验净**：新建项目直接清理不需要的示例模块（如 `apps`、`chats`、`tasks` 等演示页、假数据及演示账号）；存量后台迁移将真实业务页面、表单、API、权限、路由与数据模型按需接入新框架层。更新 `src/components/layout/data/sidebar-data.ts` 菜单后运行 `pnpm knip` 与 `pnpm build`（或 `pnpm check`）确认无死文件、无残留依赖与断链路由。

## 2. `ui-sdk` 唯一底座硬门禁

新增或排查组件优先查阅项目内 `node_modules/@ui-sdk/*/docs/llms.txt`，协同本机官方 `shadcn` 与 `ui-sdk` 技能满足以下纯净度标准：

| 核对维度 | 通过标准 |
| --- | --- |
| 底座配置 | `shadcn info --json` 返回 `config.base` 为 `ui-sdk` |
| 零异构原语残留 | 直接依赖与源码 `import` 均不含其他无样式原语包：`radix-ui`、`@radix-ui/*`、`@base-ui/*`、`react-aria`、`react-aria-components`、`@react-aria/*`、`reka-ui`、`cmdk`、`sonner`、`react-day-picker`、`input-otp` |
| 全局样式层顺序 | `src/styles/index.css` 首行在 Tailwind 之前导入 `@import "@ui-sdk/core/layer.css";`，并包含 `@import "shadcn/tailwind.css";` |
| 组合与状态写法 | 自定义触发器统一用 `render={<Button />}`（禁 `asChild` 与 `nativeButton`），不包裹冗余 `TooltipProvider` / `DirectionProvider`，布尔状态选择器使用 `data-open:` / `data-checked:` / `data-[selected]:` |

## 3. 原版设计体系、纯换色与 `DESIGN.md`

- **保留原版设计体系**：严格沿用母版侧栏排布、紧凑间距层级、卡片边框、表格工具栏与表单交互范式；不混入毛玻璃（glassmorphism）、装饰性渐变或多余嵌套卡片。
- **色值唯一真源（`src/styles/theme.css`）**：默认**仅替换 `src/styles/theme.css` 中 `:root` 与 `.dark` 的 OKLCH 语义配色变量**（`--primary`、`--background`、`--card`、`--accent`、`--border`、`--ring`、`--sidebar-*`、`--chart-1..5`、`--radius`），其余视觉与结构仅按明确业务需求调整。
- **轻量 `DESIGN.md` 契约**：根目录 `DESIGN.md` 记录项目主题定位、相对母版的裁剪与定制边界、组件选用规则（如 `Dialog` vs `Sheet`）及异常交互约定（具体色值直接指向 `src/styles/theme.css` 为 SSOT，不重复手抄色值表）。

## 4. 控件一致性、Agent-Ready 与真机验收

- **业务层控件复用**：业务代码（`src/features`、`src/routes`）一律复用 `src/components/ui/*` 与 `src/components/data-table/*`。获准接入静态门禁时，可将 [business-controls.yaml](assets/business-controls.yaml) 复制进项目拦截手写原生 `<select>`、`<textarea>`、checkbox/radio 及自制 `dialog` / `switch` 角色（`<input type="file">` 等合理例外按具体路径精确豁免）：

```bash
ast-grep scan --rule checks/business-controls.yaml src/features src/routes
```

- **默认 Agent-Ready**：每个交互控件具备唯一清晰的 `accessible name`（同行操作按钮带动作动词以区分目标），业务状态通过 `onValueChange` 同步而非仅绑 DOM `onClick`/`onKeyDown`，破坏性确认按钮（如最终确认删除、扣款、发布）标注 `data-agent-confirm="<具体操作后果>"`；是否对外调用 `registerTools` 暴露浏览器 WebMCP 按项目需求决定。
- **总门禁与原生浏览器验收**：交付前跑通项目单一总门禁（母版为 `pnpm check`，或按项目脚本覆盖 `lint` / `typecheck` / `knip` / `test` / `build`），并优先使用 Harness 原生内置浏览器实测亮/暗双态对比度、窄屏抽屉侧栏、LTR/RTL 键盘导航流与 `DataTable` 筛选分页交互（无 GUI 的纯 CLI 环境以项目无头浏览器测试为准）。
