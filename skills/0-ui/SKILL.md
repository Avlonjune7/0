---
name: 0-ui
description: 点名 0-ui 时使用。处理前端技术选型、管理后台起盘与重构、独立静态页和离线小工具、主题配色、DESIGN.md 与浏览器验收。
disable-model-invocation: true
---

# 0-ui

- **新建或获准迁移**的前端统一用 `ui-sdk` 交互原语。独立静态页和离线工具用原生 HTML/CSS/JS，复杂交互按精确版本引入 `@ui-sdk/web`。
- **存量日常维护**沿用项目技术栈、公共组件和 `DESIGN.md`，局部变更不扩大为框架迁移或全站换肤。

## 管理后台

唯一母版为 `D:\project\ui-sdk-admin`，缺失时克隆 `https://github.com/Avlonjune7/ui-sdk-admin.git` 到临时目录。新建纯前端放仓根，Go + Web 的 `go.mod` 放仓根、前端放 `web/`。

用 PowerShell 7.4+ 从母版目录 `$template` 导出已验收的完整 commit SHA `$commit` 到新目录 `$target`。存量迁移先导出到临时目录，禁止覆盖解包。

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $PSNativeCommandUseErrorActionPreference = $true
    if (!$template -or !$commit -or !$target) { throw '请指定母版、完整 commit SHA 和新目录' }
    $resolved = git -C $template rev-parse --verify --end-of-options "${commit}^{commit}"
    if ($resolved -cne $commit) { throw '请使用完整 commit SHA' }
    $directory = New-Item -ItemType Directory -Path $target
    git -C $template archive $commit | tar -xf - -C $directory.FullName
}
```

- **框架完整继承**。按快照的 `AGENTS.md` 和 `DESIGN.md` 沿用技术栈、lockfile 与 `shadcn/ui` 的 `--base ui-sdk`。新建和迁移都要保留样式、Context、布局、公共组件与全局控件、请求与错误处理、鉴权、hooks、根路由和受保护路由，禁止挑组件拼装或仿制。
- **业务按需接入**。通过配置、组合和扩展接入真实业务，裁掉无关演示、假数据和示例账号，同步 `src/components/layout/data/sidebar-data.ts`，检查残留依赖、死文件和断链路由。
- **默认只换色**。仅改 `src/styles/theme.css` 中 `:root` 和 `.dark` 的 OKLCH 语义变量。保留母版侧栏、紧凑间距、卡片边框、表格工具栏和表单交互，避免毛玻璃、装饰渐变和多余嵌套。其他调整须有明确业务需求。根目录 `DESIGN.md` 记录主题定位、裁剪与定制边界、控件选择和交互例外，色值直接引用主题文件。

## 组件与验收

新增或排查组件时，先从锁定版本的 `node_modules/@ui-sdk/*/docs/llms.txt` 查对应 API，按需参考官方 `ui-sdk`、`shadcn` 技能。

- **母版底座**。`shadcn info --json` 的 `config.base` 为 `ui-sdk`。`src/styles/index.css` 首行保留 `@import '@ui-sdk/core/layer.css';`，先于 Tailwind 加载。沿用内联状态变体，检查展开、选中样式。
- **禁止混用原语**。直接依赖和源码 import 均排除 `radix-ui`、`@radix-ui/*`、`@base-ui/*`、`react-aria`、`react-aria-components`、`@react-aria/*`、`reka-ui`、`cmdk`、`sonner`、`react-day-picker`、`input-otp`。
- **Agent-Ready**。交互控件有明确唯一的 accessible name，同行操作区分动作与目标。用组件事件同步状态，破坏性确认按钮标注 `data-agent-confirm="<具体操作后果>"`。按项目需要用 `registerTools` 暴露 WebMCP。
- **业务控件**。业务层复用 `src/components/ui/*` 和 `src/components/data-table/*`。获准接入静态门禁时将 [business-controls.yaml](assets/business-controls.yaml) 复制到 `checks/`，合理例外按路径精确豁免。

```powershell
ast-grep scan --rule checks/business-controls.yaml src/features src/routes
```

交付前跑通项目总验收。母版以 `pnpm check` 为唯一入口，单项仅用于排障，修复后重新验收。优先用 Harness 原生浏览器验证交互，无 GUI 时用项目无头浏览器测试。新建与迁移完整验证亮暗对比度、窄屏抽屉侧栏、LTR/RTL 键盘导航、DataTable 筛选与分页。局部改动补验自动测试未覆盖的受影响交互。
