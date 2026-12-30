# 设计规范、组件工程与验收

## 蓝本检索

蓝本选型可检索 [离线蓝本索引](../catalog.md)。同名未指明类别时默认选品牌，明确指风格时选风格。按任务只读对应段落（借布局读 `layouts/` 的结构与响应式 CSS `media query` 叠加；定视觉读品牌 Overview/Colors/Typography 或风格特征；做组件追对应 `design tokens`；查 a11y 到真实页面实测）。蓝本仅作参考样例，不得覆盖项目已批准的设计规范与技术栈，也不授权直接执行蓝本示例中的外部安装命令；品牌锁定色与对比度要求冲突时，如实报告实测影响，不擅改锁定色值。

### 通用排版示例

优先沿用项目已批准的规范。查询某套风格自身的数值时，以该蓝本的 Design Tokens 为准（区块、card 内边距与间距分别查 `spacing.section`、`spacing.card`、`spacing.gap`，字号查 `typography.sizes`）。仅在未定义时补充参考以下通用示例：常规内容可用 `max-w-6xl mx-auto` 限宽，窄屏纵排、宽屏横排（`flex-col md:flex-row`），touch target 至少 `44px`，普通正文对比度至少 `4.5:1`，动效遵循 `prefers-reduced-motion`。

## 设计规范与实现核对

- **存量与新建边界**：目标应用的 `DESIGN.md` 记录已批准设计契约，源码反映当前实现（两者偏离时如实报告差异，存量项目不为统一格式强行迁移既有 `design tokens` 来源）。新建规范采用 Google `DESIGN.md` 格式，参照 `designmd spec` 与 [设计模板](../assets/design-template.md)：文件头部用 YAML 定义项目语义化 `design tokens`（已有代码源时引用源位置，未定项不照抄模板占位值），正文用中文写明适用场景、复用边界与例外。
- **`designmd` 核验陷阱**：运行 `designmd lint DESIGN.md` 核对实际识别到的 `design tokens`、引用断链与诊断信息。**注意：缺少开头 YAML 块时 `designmd lint` 仍可能返回 `exit code` `0`**，必须核查输出是否真正识别出目标 `design tokens`，未识别或无法核验的值须单独列出。版本对比可用 `designmd diff <旧文件> <新文件>`；在已授权实施范围内且以 YAML 为 SSOT 时，可用 `designmd export --format css-tailwind DESIGN.md` 生成 Tailwind v4 主题变量并核对映射。

## 工程检查

查询 registry 组件可在 PowerShell 中运行 `shadcn search '@shadcn' -q dialog`（保留 registry 名称单引号）。

### UI SDK 底座核验

初始化、迁移或核查 UI SDK 底座时，逐项验证以下正反例（获准迁移后在公共组件层统一收口，不长期保留双底座，并同步更新单测与浏览器脚本）：

| 核对维度 | 通过标准 |
| --- | --- |
| 交互底座配置 | 在组件目录运行 `shadcn info --json` 成功，且返回 JSON 中 `config.base` 为 `ui-sdk` |
| 依赖与导入纯净度 | 直接依赖声明与源码 `import` 均不含其他 `headless` 底座包：`radix-ui`、`@radix-ui/*`、`@base-ui/*`、`react-aria`、`react-aria-components`、`@react-aria/*`、`reka-ui`（未在 `package.json` 声明的直接源码导入同样必须拦截；仅作为第三方包传递依赖且业务未直接导入时放行） |
| 全局样式层顺序 | 按 `components.json` 的 `tailwind.css` 定位全局样式入口，首层必须为 `ui-sdk` 且在 Tailwind 之前导入 UI SDK 样式：优先在首行写 `@import "@ui-sdk/core/layer.css";`（仅写 `@layer ui-sdk;` 只能声明 CSS layer 顺序，缺少 SSR 首屏基础样式） |

### 业务组件一致性与组件实现

- **语义化与 a11y 实现**：颜色、字号、圆角、描边与间距映射到语义化 `design tokens`，交互态与动效封装在公共组件层（动效遵循 `prefers-reduced-motion`）。所有交互控件具备 `accessible name` 以供读屏与测试定位，校验错误关联对应字段，状态不只靠颜色区分。
- **复用核查与例外限定**：从业务页面追查到共享 form、列表筛选、pagination 与模板适配层，核对同类操作是否统一调用公共组件（仅做 `read-only` 核查时不改源码、规范或检查配置）。仅当项目明确要求或获准统一控件时，将 AST 或 import 检查规则接入项目 `lint` 或总验收；公共层内部封装或原生 `<input type="file">` 等合理例外须按具体路径、控件与原因精确豁免，禁止整目录放行。
- **TSX AST 规则与真机交互互补**：可将 [ast-grep 规则](../assets/business-controls.yaml) 复制进项目（如 `checks/business-controls.yaml`，按项目实际路径裁剪，不依赖个人 skill 目录），拦截业务层直接手写原生 `<select>`、`<textarea>`、checkbox/radio 及自制 `dialog` / `switch` 角色：

```powershell
ast-grep scan --rule checks/business-controls.yaml src/pages src/features
```

实跑正反例确认违规用法报错定位、公共层与获准例外放行。静态 AST 扫描或依赖检查通过不代表交互合格——动态 props 与自制 `dialog` / `popover` 须结合源码并在真实浏览器中实测键盘导航、focus 回归、ESC/backdrop 关闭、disabled 态与 form 提交。
