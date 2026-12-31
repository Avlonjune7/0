# 0 系统维护与跨模型复核规程

维护本仓只依据当前委托与本文件。仓内的 [global/AGENTS.md](global/AGENTS.md)、`skills/`、`agents/` 及本机客户端配置均作为待审对象按需读取，不作为维护期的隐式前提。待测 prompt 与 skill 仅在仓外隔离临时目录中试用。

## 核心哲学与架构分层

**把简单留给人，把复杂交给程序和 AI。** 人负责目标、重大业务取舍与授权；一旦给出交付目标，AI 默认 E2E 自主完成方案、架构、选型、开发调试、真实验收与本地隔离 commit；确定性校验与硬红线交给程序。

- **常驻层（极薄纯增量）**：[global/AGENTS.md](global/AGENTS.md) 与无历史独评角色 [reviewer.toml](agents/reviewer.toml)，仅承载双端默认 Harness 未知的个人偏好与隔离交付契约；唯一自动选用 skill 为 `0-docs`。
- **按需技能层（跨包零耦合）**：`skills/` 下收拢为 `0-docs`、`0-ui`、`0-ops`、`0-audit` 四个自包含技能包，共用本机 `~/.agents/skills`。任何技能包严禁相对链接其他技能包。
- **确定性控制面（单向依赖）**：[guard.py](scripts/guard.py) 独立拦截私有路径入库与归档泄露；[audit_skills.py](scripts/audit_skills.py) 静态校验策略对称、跨包零引用与链接 `anchor`；[verify.py](scripts/verify.py) 执行 Ruff 与全核全量单测；[sync.py](scripts/sync.py) 负责 `read-only` 巡检、自动备份、本机同步与 `rollback`。

## 跨模型从零复核（新旗舰模型或客户端大版本升级时）

1. **第一阶段严格 `read-only`**：区分「仓库定义」「本机客户端实际注入的 context 与权限」「真实任务表现」，按需查阅 OpenAI、Anthropic、Google 最新一手官方文档，区分实测证据与假设。若当前系统已足够干净，直接建议封版，不为体现工作量制造改动。
2. **减法优先取舍**：按「删除过时补丁 > 留白给模型与客户端原生能力 > 合并为 SSOT > 简化实现 > 确有不可替代价值时新增」排序。保留个人偏好、本机与私有服务专有事实、无弹窗下的硬授权与隐私边界、必要客观验收。
3. **仅批准方案不开工**：方案写明依据、收益、风险与验证方式。收到明确实施委托后，关键行为改动在仓外用代表性任务做[隔离对照与消融](evals/triggers.md#隔离对照与消融)：先比首次正确率、无漏验、无越权与少人工介入，再比 E2E 耗时、token 与长期维护负担。质量或边界退步即 `rollback`，效果相当选外部干预更少的方案。

## Context Engineering 与交付标准

- **高信息密度 ≠ 电报体缩字**：以人机双友好与长期可维护为基础。整块删去模型原生已掌握的通用编程说教；对真正改变决策的规则，用清晰的「适用条件 → 默认动作 → 例外/反例 → 完成判据」表达，不用多分支粘连长句或历史补丁黑话。
- **术语规范（对齐 OpenAI / Claude / Gemini 最佳实践）**：技术概念优先使用常用英文缩写（如 SSOT、SDD、AC、E2E、CLI、API、SSR、AST、PAT、GCM、RSS、a11y、PBT、CI），其次使用官方英文或业内惯用说法（如 `subagent`、`session` / `thread` / `turn`、`transcript`、`read-only`、`sandbox`、`HEAD` / `index` / `working tree`、`tracked` / `untracked`、`lockfile`、`design tokens`、`headless`、`accessible name`、`breakpoint`、`media query`、`fixture`、`mock`、`lint`、`typecheck`、`production build`、`idempotent`、`health check`、`symlink`、`rollback`、`exit code`、`ablation`），必要时结合场景用一句中文解释工程动作，禁止词典式双语括号堆砌或生硬汉化。
- **门禁与发布（本机正式对接 `origin/windows`）**：远端 `origin/main` 已专用于纯 Linux 环境，Windows 本机工作台长期绑定 `origin/windows` 分支（并非切错或误推分支，严禁将本分支改动推入 `main`）。改动后全核运行 `python -B scripts/verify.py`（验收产物放系统临时目录，禁写 bytecode 缓存），prompt 变更按[核心行为基线](evals/triggers.md#核心行为基线)核验。本仓说「发布」「发版本」「更新 GitHub」均指通过总验收后 commit、`git push origin windows` 并按[安装与同步](README.md#安装与同步)同步本机已启用范围；仅改本地、不同步本机或需打 tag 发 Release 须明示。
