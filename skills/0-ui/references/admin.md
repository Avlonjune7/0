# 管理后台母版继承与验收

## 起盘与获准迁移

唯一母版为 `~/project/ui-sdk-admin`，缺失时克隆 `https://github.com/Avlonjune7/ui-sdk-admin.git` 到临时目录。新建纯前端放仓根，Go + Web 的 `go.mod` 放仓根、前端放 `web/`。

从母版目录 `template` 选定完整 commit SHA `commit`，核对该 SHA 的 `pnpm check` 成功记录。缺证据时先在隔离副本检出同一 SHA，按 lockfile 安装依赖并补验。通过后导出到新目录 `target`，存量迁移先导出到临时目录，禁止覆盖解包。

```bash
set -euo pipefail
[[ "${commit:?}" == "$(git -C "${template:?}" rev-parse --verify --end-of-options "${commit}^{commit}")" ]]
mkdir -- "$target"
git -C "$template" archive "$commit" | tar -xf - -C "$target"
```

- **框架完整继承**。按快照的 `AGENTS.md` 和 `DESIGN.md` 沿用技术栈、lockfile 与 `shadcn/ui` 的 `--base ui-sdk`。新建和迁移都要保留样式、Context、布局、公共组件与全局控件、请求与错误处理、鉴权、hooks、根路由和受保护路由，禁止挑组件拼装或仿制。
- **业务按需接入**。通过配置、组合和扩展接入真实业务，裁掉无关演示、假数据和示例账号，同步 `src/components/layout/data/sidebar-data.ts`，检查残留依赖、死文件和断链路由。
- **默认只换色**。仅改 `src/styles/theme.css` 中 `:root` 和 `.dark` 的 OKLCH 语义变量。保留母版侧栏、紧凑间距、卡片边框、表格工具栏和表单交互，避免毛玻璃、装饰渐变和多余嵌套。其他调整须有明确业务需求。
- **交接**。在目标项目根 `DESIGN.md` 记录母版来源、完整 SHA、验收依据、主题定位、裁剪与定制边界、控件选择和交互例外，色值直接引用主题文件。

## 组件与验收

- **母版底座**。`shadcn info --json` 的 `config.base` 为 `ui-sdk`。`src/styles/index.css` 首行保留 `@import '@ui-sdk/core/layer.css';`，先于 Tailwind 加载。沿用内联状态变体，检查展开、选中样式。
- **业务控件**。业务层复用 `src/components/ui/*` 和 `src/components/data-table/*`。获准接入静态门禁时将 [business-controls.yaml](../assets/business-controls.yaml) 复制到 `checks/`，合理例外按路径精确豁免。

```bash
ast-grep scan --rule checks/business-controls.yaml src/features src/routes
```

母版以 `pnpm check` 为唯一总验收入口，单项仅用于排障，修复后重新验收。新建与迁移完整验证亮暗对比度、窄屏抽屉侧栏、LTR/RTL 键盘导航、DataTable 筛选与分页。
