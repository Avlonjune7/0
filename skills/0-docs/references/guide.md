# 项目建档、SDD 规格与同步手册

源码、类型、Schema、样式主题变量、脚本与测试已明确表达的细节直接引用或自动生成，维护 SSOT，不手写第二份重复清单。

## 根目录分工与护栏

默认只维护最小核心三文档（`README.md`、`AGENTS.md` 及有 UI 时的 `DESIGN.md`），不预建 `docs/`、模块级 `README.md`、`CLAUDE.md`、`.cursor/rules/` 等冗余映射文件（已有必要专题原地维护，大型跨模块专题确需拆分时与根入口双向互链）。

| 文件 | 面向读者 | 必备内容与边界 |
| --- | --- | --- |
| `README.md` | 使用者 | 适用场景与限制、前提条件、最短可复制的安装/启动/更新命令（不带提示符或凭据）与成功判据；开发细节链向 `AGENTS.md` |
| `AGENTS.md` | 新 `session` AI | 职责边界、关键业务路径的真实源码入口、业务不变量、已核实的启动/build/单一总验收命令与持久化数据保护边界 |
| `DESIGN.md` | UI 开发 AI | **仅用于有 UI 的项目**。记录视觉与主题基调（具体色值直接引用 `src/styles/theme.css` 等样式源码为 SSOT，不重复手抄色号）、相对 `ui-sdk-admin` 母版体系的保留与定制项、组件选用边界（如 `Dialog` vs `Sheet`、表格规范）及关键交互约定 |

- **按需提供 `llms.txt`（仅限官网与对外开源项目）**：普通内部业务项目不建 `llms.txt`；产品官网或在线文档站置于静态发布根目录（如 `public/llms.txt`，确保公网 `/llms.txt` 可直读），对外开源库、SDK 或公开模板按需置于仓根或包文档目录。采用 `llmstxt.org` 标准 Markdown 结构（`# 项目名` → `> 一句话定位摘要` → 按模块分组的公开页面/API 链接与简述），仅收录对外公开的能力、路由与接口，不混入内部开发运维细节或私有地址。
- **默认选型（仅补项目未定项）**：所有前端交互原语唯一锁定 `ui-sdk`；新建管理后台统一基于 `ui-sdk-admin` 完整框架（本机 `D:\project\ui-sdk-admin` 或 `Avlonjune7/ui-sdk-admin`，沿用固定技术栈与原版设计体系，默认仅替换 `src/styles/theme.css` 主题配色）；独立静态页与离线小工具采用 `zero-build` 原生 HTML/CSS/JS（复杂交互控件用锁定版本的 `@ui-sdk/web`）；新建 Go + Web 项目将 `go.mod` 放仓根、前端放 `web/`。
- **单一验收入口与仓库边界**：根目录仅放入口文档、语言主配置与 `lockfile`、`.gitignore`（按需补 `.env.example`、`.github/workflows/`、`scripts/`）。实施新项目时将 `lint`、`typecheck`、test 与 build 串为本地与 CI 共用的单一总验收入口（未实现的命令如实标明缺口）；非 Git 目录除非明确要求初始化仓库，否则不执行 `git init`。

## SDD 规格管理

按独立业务路径定义目标与稳定编号 AC（如 `AC-1`），逐条写明**触发条件、可观察结果、关键失败路径与 `idempotent` 重试验证方式**。代码与 commit 直接引用 AC 编号，不另建对照表。

| 保存范围 | 存储路径与忽略规则 |
| --- | --- |
| 仅留本机 | `.specs/<主题>.md`。先用 `git check-ignore -q .specs/` 检查；尚未忽略时通过 `git rev-parse --git-path info/exclude` 追加本地排除规则，不重复写入，也不改 `.gitignore` |
| 明确入库 | `docs/specs/<主题>.md` |

确认前标「草案」，确认后标「已批准」；新规格替代旧规格时在旧文件顶部标「已替代（见 `<新相对路径>`）」，保留原背景决定与仍有效的 AC。

## 按 diff 同步与验链

1. 对照最终代码 `diff`，用旧 flags、旧参数名、旧默认值、alias、公开路由与入口名全局反查（含本次未修改的文档），原地同步受影响的 `README.md`、`AGENTS.md`、`DESIGN.md` 及已有的 `llms.txt`（仅改实现未获准改设计契约时保留原 `DESIGN.md` 并报告偏差；原文仍准确处保持不动）。
2. 实跑更新后的公开命令示例或契约测试，确认新参数生效且废弃 flags / 缩写被按预期拒绝。
3. 对新增、修改或重组涉及的全部 Markdown（含 `llms.txt`）及引用方校验相对链接与标题 `anchor`：

```powershell
python -B <技能目录>/scripts/check_links.py --root <项目根> <相对路径...>
```
