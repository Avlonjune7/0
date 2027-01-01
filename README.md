# 0 · 个人 Agent 工作台

人决定目标、重大取舍与授权，Agent 负责实施和验证。维护本仓先读[维护规程](AGENTS.md)，交付边界、个人偏好与需单独授权的操作见[全局指引](global/AGENTS.md)。

## 使用

Codex 与 Antigravity 共用 `~/.agents/skills`。手动调用分别用 `$技能名` 和 `/技能名`，自动选用范围见[技能清单](scripts/skill_catalog.py)。

| 技能 | 入口 |
| --- | --- |
| [0-docs](skills/0-docs/SKILL.md) | 项目建档、交接、SDD 规格、文档同步与验链 |
| [0-ui](skills/0-ui/SKILL.md) | 存量维护、静态页、管理后台起盘与浏览器验收 |
| [0-ops](skills/0-ops/SKILL.md) | 本机与容器验收、构建测量、GitHub 发布与 Debian 私服交付 |
| [0-audit](skills/0-audit/SKILL.md) | 独立评审、项目优化、只读诊断与会话复盘 |

普通评审由当前会话执行。要求独评可说「请独立评审」或 `$0-audit 评审这个项目`。Codex 仅额外安装[无历史独评角色](agents/reviewer.toml)，其余使用内置角色。

## 安装与同步

本机需 Python 3.13+，`ruff` 与 `ast-grep` 在 PATH 中。在仓库根目录按目的选择[验收](scripts/verify.py)或[同步](scripts/sync.py)。

| 命令 | 效果 |
| --- | --- |
| `python -B scripts/verify.py` | Ruff、技能审计和全核单测。[模型行为回归](evals/triggers.md)另跑 |
| `python -B scripts/sync.py --check` | 只读巡检受管内容和 Git 钩子，一致时静默返回 0 |
| `python -B scripts/sync.py` | 自动验收、备份、同步，保留第三方技能 |
| `python -B scripts/sync.py --enable-global` | 同步并启用双端全局指引。默认保留 `~/.codex/AGENTS.md` 与 `~/.gemini/config/AGENTS.md` 各自的空缺状态 |
| `python -B scripts/sync.py --rollback <编号>` | 按同步输出的备份编号回退。加 `--check` 只预览 |

`~/.local/share/agent-workstation/0/` 下的 `state.json` 记录同步基线，`backups/` 保留最近 10 份变更快照。只恢复有记录的受管钩子，手改冲突拒绝覆盖，不动其他 Git 配置。

外部 `ui-sdk`、`shadcn` 技能与 CLI 独立更新。

```bash
npx skills@latest update -g ui-sdk shadcn
npm install -g shadcn@latest
```

## 提交与归档保护

全局 `prepare-commit-msg` 钩子与发行归档共用 [guard.py](scripts/guard.py) 的[私有路径判定](tests/test_guard.py)。提交时拦截新增与修改，允许删除。归档另查条目及链接路径，敏感内容需另核。

```bash
git hook list --show-scope prepare-commit-msg  # Git 2.56+，核对全局 delivery-judge
python -B scripts/guard.py --archive dist/app.tar.gz dist/app.zip
```

模型或客户端大版本升级后可直接说「按[跨模型从零复核](AGENTS.md#跨模型从零复核)判断能否封版，先给方案」。

[MIT License](LICENSE)
