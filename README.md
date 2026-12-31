# 0 · 个人 Agent 工作台

> **把简单留给人，把复杂交给程序和 AI。**

## 四大技能包

Codex 与 Antigravity 共用 `~/.agents/skills`。按[技能清单](scripts/skill_catalog.py)决定哪些技能可自动选用。手动调用时，Codex 用 `$技能名`，Antigravity 用 `/技能名`。

| 技能 | 适用任务 |
| --- | --- |
| [0-docs](skills/0-docs/SKILL.md) | 项目建档、SDD 规格管理、文档同步与验链 |
| [0-ui](skills/0-ui/SKILL.md) | 前端选型、管理后台起盘、离线小工具、主题与浏览器验收 |
| [0-ops](skills/0-ops/SKILL.md) | 本机构建、容器验收、资源测量、发布与私有服务交付 |
| [0-audit](skills/0-audit/SKILL.md) | 独立评审、项目优化、只读诊断与会话复盘 |

沟通决策、评审分工、编译并发、局域网预览与提交策略见[全局指引](global/AGENTS.md)。例如，普通评审可说「帮我评审代码」，指定独评可说「请独立评审」或 `$0-audit 评审这个项目`。

### 授权范围

| 你说 | Agent 做到哪一步 |
| --- | --- |
| 查一下列表为什么慢 / `$0-audit` 只诊断 | 只查原因并给实证，全程只读不改文件 |
| `/plan` / 先给个方案 | 全程 `read-only` 在会话内给方案与验证边界，不改文件 |
| 做个支持重试的导出 CLI / 把列表加速 | `E2E` 自主完成架构选型、实现、测试纠错与真实验收，按全局指引提交 |
| 改完先别提交 | 完成实现与真实验收，改动保留在 `working tree` |

生产环境操作、真实交易、破坏性 Git 操作及外发敏感信息均需单独明确授权。本仓发布范围见[维护规程](AGENTS.md#context-engineering-与交付标准)。

## 提交保护

全局 Git `prepare-commit-msg` 钩子直接运行独立纯标准库可执行守卫 [guard.py](scripts/guard.py)（`0755`，部署于 `~/.local/share/agent-workstation/0/bin/git-guard.py`），拦截 `PRIVATE.md`、`ssh.md`、`.env.*`（不含 `.env.example`）、`.docker/config.json`、密钥及编辑器备份副本的新增或修改入库，放行删除。可用 Git 2.56+ 的 `git hook list --show-scope prepare-commit-msg` 核对全局 `delivery-judge` 是否生效。独立校验发行 `.tar.gz` / `.tar.xz` / `.zip` 归档可运行：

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
- **备份与回退**：`~/.local/share/agent-workstation/0/` 下的 `state.json` 记录基线，`backups/` 保留最近 10 份变更快照。同步修改受管文件或 Git 钩子时输出 `Backup: <编号>`。用 `python -B scripts/sync.py --rollback <编号>` 回退，加 `--check` 可只读预览。仅恢复快照记录的受管钩子，保留其他 Git 配置。钩子被手改后拒绝覆盖，旧快照未记录的钩子保持原状。
- **外部独立工具**：本机验收依赖 Python 3.13+ 及 PATH 中的 `ruff` 与 `ast-grep`；官方 `ui-sdk` 与 `shadcn` 技能及 `CLI` 独立更新：
  ```bash
  npx skills@latest update -g ui-sdk shadcn
  npm install -g shadcn@latest
  ```

## 新模型发布后的复核口令

平时正常写业务项目即可，无需维护任何仓外优化提示词。新一代旗舰模型发布或客户端重大架构升级时，在本仓新开 `session` 发这一段：

> 按本仓 AGENTS.md 的跨模型从零复核规程，基于你当前的原生能力审视整个系统。先只读判断能否封版；确有高收益的减法或改进再给方案，等我明确委托后实施。

[系统维护规程](AGENTS.md) · [技能静态审计](scripts/audit_skills.py) · [行为回归与消融](evals/triggers.md) · [MIT License](LICENSE)
