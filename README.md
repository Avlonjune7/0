# 0 · 个人 Agent 工作台

> **把简单留给人，把复杂交给程序和 AI。**

## 四大技能包

Codex 与 Antigravity 共用 `~/.agents/skills`。四个技能包各自独立自包含、跨包零引用。日常仅 [0-docs](skills/0-docs/SKILL.md) 与 [0-ui](skills/0-ui/SKILL.md) 按需自动选用，其余两个仅在点名时展开，日常零常驻上下文消耗；换到未安装个人技能的电脑也能仅凭项目文档接手开发。

| 技能包 | Codex | Antigravity | 解决什么问题 |
| --- | --- | --- | --- |
| [0-docs · 项目文档与规格](skills/0-docs/SKILL.md) | 自动 / `$0-docs` | 自动 / `/0-docs` | 新建或接手项目的 `README.md` / `AGENTS.md` / `DESIGN.md` 建档（官网与开源项目按需含 `llms.txt`）、`SDD` 规格管理，以及代码变更后的文档同步与验链 |
| [0-ui · 前端大一统 (`ui-sdk`)](skills/0-ui/SKILL.md) | 自动 / `$0-ui` | 自动 / `/0-ui` | 锁定 `ui-sdk` 唯一底座，基于 `ui-sdk-admin` 完整框架起盘裁剪、`src/styles/theme.css` 纯换色、轻量 `DESIGN.md`、Agent-Ready 与真实浏览器验收 |
| [0-ops · 本机环境与服务交付](skills/0-ops/SKILL.md) | `$0-ops` | `/0-ops` | Linux 开发机（`gmk`）原生与容器隔离验收、Go 交叉编译与 Android 无头构建、进程 `RSS`/CPU 测量、GitHub Releases 与 `get.ktkk.net` 签名部署 |
| [0-audit · 独评、优化与复盘](skills/0-audit/SKILL.md) | `$0-audit` | `/0-audit` | 无历史独立只读评审、全仓结构/性能/重复文档优化（支持「只诊断」只读），以及 `session` 返工归因复盘 |

- **普通评审 vs 独立评审**：直接说「帮我评审代码」由当前 `session` 核查；点名 `/0-audit`（`$0-audit`）评审或明确说「请独立评审」会派生无历史只读评审 `subagent`，不限制有效问题报告数量。
- **工程与满血性能默认偏好**：所有前端交互底座唯一锁定 `ui-sdk`；新建管理后台统一基于 `ui-sdk-admin` 完整框架（本机 `~/project/ui-sdk-admin` 或 `Avlonjune7/ui-sdk-admin`，保留固定技术栈与原版设计体系，默认只换 `src/styles/theme.css` 主题配色，Go + Web 项目前端置 `web/`）；独立离线小工具用零构建原生 HTML/CSS/JS（复杂交互用 `@ui-sdk/web`）；存量项目沿用既有技术栈与公共组件。大规模编译、测试与独立排查默认吃满本机全核并发，跨模块重度探索与无文件交集的独立子任务优先并行 `subagent` 推进。

### 授权阶梯（什么时候会动手）

只要直接给出交付目标（含点名技能执行开发或交付任务），AI 默认 `E2E` 一镜到底完成方案、架构、选型、编码调试、测试纠错、真实入口验收与本地隔离提交：

| 你说 | Agent 做到哪一步 |
| --- | --- |
| 查一下列表为什么慢 / `$0-audit` 只诊断 | 只查原因并给实证，全程只读不改文件 |
| `/plan` / 先给个方案 | 全程 `read-only` 在会话内给方案与验证边界，不改文件 |
| 做个支持重试的导出 CLI / 把列表加速 | `E2E` 自主完成架构选型、实现、测试纠错与真实验收，只把本次改动隔离提交到当前本地分支（保留既有 `index` 与他处 `working tree` 改动） |
| 改完先别提交 | 完成实现与真实验收，改动保留在 `working tree` |

生产环境操作、真实交易、破坏性 Git 操作及外发敏感信息均需单独明确授权。本仓说「发布」或「更新 GitHub」默认通过总验收后提交、推送 `main` 并同步本机受管项。

## 提交保护

全局 Git `prepare-commit-msg` 钩子直接运行独立纯标准库可执行守卫 [guard.py](scripts/guard.py)（`0755`，部署于 `~/.local/share/agent-workstation/0/bin/git-guard.py`），在所有终端与客户端中自动拦截 `PRIVATE.md`、`ssh.md`、`.env.*`（不含 `.env.example`）、`.docker/config.json`、密钥及编辑器备份副本的新增或修改入库，放行删除。独立校验发行 `.tar.gz` / `.tar.xz` / `.zip` 归档可运行：

```bash
python -B scripts/guard.py --archive dist/app.tar.gz dist/app.zip
```

## 安装与同步

日常维护只用 [verify.py](scripts/verify.py) 与 [sync.py](scripts/sync.py) 两条命令（在仓库根目录用 Bash 执行）：

```bash
# 1. 运行全仓门禁（Ruff + 跨包零耦合技能审计 + 全核全量单测）
python -B scripts/verify.py

# 2. 只读巡检本机技能、角色与 Git 提交保护一致性（完全一致时静默返回 0）
python -B scripts/sync.py --check

# 3. 一键验收、备份旧版并同步到本机（保留第三方技能）
python -B scripts/sync.py
```

- **全局指引开关**：本机 `~/.codex/AGENTS.md` 与 `~/.gemini/config/AGENTS.md` 为空或不存在时，`sync.py` 默认尊重留空状态不覆盖；需要把仓内 [global/AGENTS.md](global/AGENTS.md) 正式写入双端时，运行 `python -B scripts/sync.py --enable-global`（也可随时手动复制或清空）。
- **Codex `subagent` 角色**：仅同步原生缺失的无历史独评角色 [reviewer.toml](agents/reviewer.toml)（`explorer` 与 `worker` 直接使用客户端原生内置角色）。
- **单一状态账本与一键回退**：受管项基线集中记录于 `~/.local/share/agent-workstation/0/state.json`（家目录零散落隐藏文件）；每次产生变更的同步都会在 `~/.local/share/agent-workstation/0/backups/` 下生成完整快照（自动滚动保留最近 10 份），输出 `Backup: <编号>`。回退只需运行 `python -B scripts/sync.py --rollback <编号>`。
- **外部独立工具**：本机验收依赖 Python 3.13+ 及 PATH 中的 `ruff` 与 `ast-grep`；官方 `ui-sdk` 与 `shadcn` 技能及 `CLI` 独立更新：
  ```bash
  npx skills@latest update -g ui-sdk shadcn
  npm install -g shadcn@latest
  ```

## 新模型发布后的复核口令

平时正常写业务项目即可，无需维护任何仓外优化提示词。新一代旗舰模型发布或客户端重大架构升级时，在本仓新开 `session` 发这一段：

> 按本仓 AGENTS.md 的跨模型从零复核规程，基于你当前的原生能力审视整个系统。先只读判断能否封版；确有高收益的减法或改进再给方案，等我明确委托后实施。

[系统维护规程](AGENTS.md) · [技能静态审计](scripts/audit_skills.py) · [行为回归与消融](evals/triggers.md) · [MIT License](LICENSE)
