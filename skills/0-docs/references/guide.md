# 项目建档、SDD 规格与同步手册

源码、类型、Schema、脚本与测试已明确表达的细节直接引用或自动生成，维护 SSOT，不手写第二份重复清单。

## 根目录分工与护栏

默认只维护最小核心文档，不预建 `docs/`、模块级 `README.md`、`CLAUDE.md`、`.cursor/rules/`、`llms.txt` 等冗余文件（已有必要专题原地维护，大型跨模块专题确需拆分时与根入口双向互链）。

| 文件 | 面向读者 | 必备内容与边界 |
| --- | --- | --- |
| `README.md` | 使用者 | 适用场景与限制、前提条件、最短可复制的安装/启动/更新命令（不带提示符或凭据）与成功判据；开发细节链向 `AGENTS.md` |
| `AGENTS.md` | 新 `session` AI | 职责边界、关键业务路径的真实源码入口、业务不变量、已核实的启动/build/单一总验收命令与持久化数据保护边界 |
| `DESIGN.md` | UI 开发 AI | **仅用于有 UI 的项目**。记录语义化 `design tokens`（Google `DESIGN.md` 头部 YAML + 中文边界说明）、公共组件来源、窄屏 `breakpoint`、键盘流与超时恢复约定 |

- **默认选型（仅补项目未定项）**：独立静态页与离线小工具采用 `zero-build` 原生 HTML/CSS/JS；新建业务系统或后台默认 React + TypeScript + Tailwind CSS + `shadcn/ui`（`shadcn init --base ui-sdk`）；新建 Go + Web 项目将 `go.mod` 放仓根、前端放 `web/`。
- **单一验收入口与仓库边界**：根目录仅放入口文档、语言主配置与 `lockfile`、`.gitignore`（按需补 `.env.example`、`.github/workflows/`、`scripts/`）。实施新项目时将 `lint`、`typecheck`、test 与 build 串为本地与 CI 共用的单一总验收入口（未实现的命令如实标明缺口）；非 Git 目录除非明确要求初始化仓库，否则不执行 `git init`。

## SDD 规格管理

按独立业务路径定义目标与稳定编号 AC（如 `AC-1`），逐条写明**触发条件、可观察结果、关键失败路径与 `idempotent` 重试验证方式**。代码与 commit 直接引用 AC 编号，不另建对照表。

| 保存范围 | 存储路径与忽略规则 |
| --- | --- |
| 仅留本机 | `.specs/<主题>.md`。先用 `git check-ignore -q .specs/` 检查；尚未忽略时通过 `git rev-parse --git-path info/exclude` 追加本地排除规则，不重复写入，也不改 `.gitignore` |
| 明确入库 | `docs/specs/<主题>.md` |

确认前标「草案」，确认后标「已批准」；新规格替代旧规格时在旧文件顶部标「已替代（见 `<新相对路径>`）」，保留原背景决定与仍有效的 AC。

## 按 diff 同步与验链

1. 对照最终代码 `diff`，用旧 flags、旧参数名、旧默认值、alias 与入口名全局反查（含本次未修改的文档），原地同步受影响的 `README.md`、`AGENTS.md` 与 `DESIGN.md`（仅改实现未获准改设计时保留原 `DESIGN.md` 并报告偏差；原文仍准确处保持不动）。
2. 实跑更新后的公开命令示例或契约测试，确认新参数生效且废弃 flags / 缩写被按预期拒绝。
3. 对新增、修改或重组涉及的全部 Markdown 及引用方校验相对链接与标题 `anchor`：

```powershell
python -B <技能目录>/scripts/check_links.py --root <项目根> <相对路径...>
```
