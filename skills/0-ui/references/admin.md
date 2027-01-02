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
- **主题定制**。默认完整继承母版视觉。有明确需求时，在 `src/styles/theme.css` 集中调整配色、圆角、字体、间距等语义变量。
- **设计交接**。项目根 `DESIGN.md` 沿用所选快照的章节和仍适用的约定，按业务更新视觉定位，迁移时保留仍有效的项目设计决策。末节「项目差异与例外」用母版实际来源、完整 SHA、验收依据及裁剪、定制和必要例外的范围与原因替换母版说明。
  具体值引用目标主题文件，按前端位于仓根或 `web/` 校正相对链接。不抄色值、组件清单、工程实现或测试流程。

## 组件与验收

- **母版底座**。`shadcn info --json` 的 `config.base` 为 `ui-sdk`。`src/styles/index.css` 首行保留 `@import '@ui-sdk/core/layer.css';`，先于 Tailwind 加载。沿用内联状态变体，检查展开、选中样式。
- **组件来源**。先查 `src/components/ui/` 和共享业务组件。缺少时用 `shadcn add <name> --dry-run` 核对官方文件与依赖，按母版 `pnpm ui:add <name>` 引入并登记，禁止覆盖已有定制或手填官方记录。旧项目无此入口时用 `shadcn add <name>`。用 `shadcn add <name> --diff` 核对微调。
- **业务控件**。组合已有布局、公共组件及其变体。共用样式在主题中统一定义。母版总验收已检查组件来源和业务控件。仅对缺少同类检查的存量项目，获准接入时将 [business-controls.yaml](../assets/business-controls.yaml) 复制到 `checks/`，按公共组件覆盖范围调整。

```bash
ast-grep scan --rule checks/business-controls.yaml src/features src/routes
```

母版以 `pnpm check` 为唯一总验收入口，单项仅用于排障，修复后重新验收。新建与迁移完整验证亮暗对比度、窄屏抽屉侧栏、LTR/RTL 键盘导航、DataTable 筛选与分页。
