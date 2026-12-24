# UI SDK 组件规范

## 工程检查

仅用于采用 UI SDK 的项目；初始化或迁移时核对底座、依赖与样式层，按项目复杂度决定是否接入 `lint`/`verify`（正反例验证，保留已有必验）。

- 在组件目录跑 `shadcn info --json`，失败或 `config.base` 非 `ui-sdk` 即报错（不凭配置名猜）。
- 拦截其他底座或第二套组件库的直接依赖与源码导入（含未声明导入，仅间接依赖放行）：`radix-ui`、`@radix-ui/*`、`@base-ui/*`、`react-aria`、`react-aria-components`、`@react-aria/*`、`reka-ui`。
- 按 `components.json` 的 `tailwind.css` 查全局样式入口：首行优先 `@import "@ui-sdk/core/layer.css";`，确保实际首层为 `ui-sdk` 且在 Tailwind 导入之前，缺失或错序即失败（`@layer ui-sdk;` 仅声明顺序，不替代 SSR 首屏样式）。
- 获准迁移后在公共组件层统一实现，不留双底座；同步受影响单测与浏览器脚本后跑总验收。

## 组件实现

- 颜色、字号、圆角、描边与尺寸映射到语义 Token；交互状态与动效归公共组件，业务页不硬编码或逐页覆盖。
- 按频率、选项数与上下文选控件，同类操作跨页一致；现成组件不够用 UI SDK 原语组合。
- 控件具备可访问名称，校验与错误关联字段，状态不只靠颜色区分；危险操作写清对象与后果；动效尊重减少动态偏好。
