# 设计规范、组件工程与验收

## 蓝本检索

检索 [离线蓝本索引](../catalog.md) 后按任务只读目标段落：借排布读 `layouts/` 的结构与响应式 CSS `media query` 叠加；定视觉读品牌 Overview / Colors / Typography 或风格特征；查间距与字号读该蓝本 `Design Tokens`（`spacing.section`、`spacing.card`、`spacing.gap`、`typography.sizes`）；查触控尺寸读品牌专属 `Touch Targets` 段。品牌锁定色与对比度要求冲突时，如实报告实测影响，不擅改锁定色值。

### 通用排版示例

仅当项目已批准规范与所选蓝本均未定义时，补充采用通用兜底值：touch target 至少 `44px`，普通正文对比度至少 `4.5:1`，动效遵循 `prefers-reduced-motion`。

## 设计规范与实现核对

- **存量与新建边界**：`DESIGN.md` 记录已批准设计契约，源码反映当前实现（偏离时如实报告差异，存量项目不强迁既有 `design tokens` 来源）。新建规范采用 Google `DESIGN.md` 格式，参照 `designmd spec` 与 [设计模板](../assets/design-template.md)：头部 YAML 定义语义化 `design tokens`（未定项不照抄模板占位值），正文写适用场景与例外。
- **`designmd` 核验陷阱**：运行 `designmd lint DESIGN.md` 时，**缺少开头 YAML 块仍可能返回 `exit code` `0`**，必须核查输出是否真正识别出目标 `design tokens`。版本对比用 `designmd diff <旧> <新>`；以 YAML 为 SSOT 时可用 `designmd export --format css-tailwind DESIGN.md` 生成 Tailwind v4 主题变量。

## 工程检查

查询 registry 组件可在 PowerShell 中运行 `shadcn search '@shadcn' -q dialog`（保留单引号）。

### UI SDK 底座核验

初始化、迁移或核查 UI SDK 底座时逐项验证（迁移后在公共组件层统一收口，不长期保留双底座）：

| 核对维度 | 通过标准 |
| --- | --- |
| 交互底座配置 | 组件目录运行 `shadcn info --json` 返回 `config.base` 为 `ui-sdk` |
| 依赖与导入纯净度 | 直接依赖与源码 `import` 均不含其他 `headless` 底座包：`radix-ui`、`@radix-ui/*`、`@base-ui/*`、`react-aria`、`react-aria-components`、`@react-aria/*`、`reka-ui`（仅作为第三方传递依赖且业务未直接导入时放行） |
| 全局样式层顺序 | `components.json` 指向的全局样式入口须在 Tailwind 之前导入 `@import "@ui-sdk/core/layer.css";`（仅写 `@layer ui-sdk;` 缺少 SSR 首屏基础样式） |

### 业务组件一致性

- **复用核查与精确豁免**：交互控件须具备 `accessible name`，校验错误关联字段且状态不只靠颜色区分。核查业务页、共享 form、筛选与 pagination 是否统一复用公共组件；获准接入检查时将 [ast-grep 规则](../assets/business-controls.yaml) 复制进项目（如 `checks/business-controls.yaml`）拦截业务层手写原生 `<select>`、`<textarea>`、checkbox/radio 及自制 `dialog` / `switch` 角色（`<input type="file">` 等合理例外按具体路径与控件精确豁免，禁整目录放行）：

```powershell
ast-grep scan --rule checks/business-controls.yaml src/pages src/features
```

静态扫描通过后，动态 props 与浮层控件仍须在真实浏览器实测键盘流、focus 回归、ESC/backdrop 关闭、disabled 态与 form 提交。
