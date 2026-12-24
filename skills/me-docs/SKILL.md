---
name: me-docs
description: 项目建档与交接、README/AGENTS.md 分工、规格编写与管理、文档与源码差异核对及同步（含架构、模块职责、核心业务、数据流、接口、配置与入口变化）。未影响文档事实的内部重构、仅润色字句或单独初始化 Git 时跳过。
---

# me-docs

`README.md` 面向使用者，`AGENTS.md` 面向接手的 Agent 与维护者，两边互链不重复。`PRIVATE.md`、`ssh.md` 等私有资料不索引、不迁移、不清理。

| 任务 | 参考 |
| --- | --- |
| 建档、交接与目录分工 | [文档分工](references/layout.md) |
| 规格编写、存放、状态与替代 | [规格管理](references/layout.md#规格管理) |
| 核对源码差异与文档同步 | [同步与验收](references/sync.md) |
| 新建根 README 模板 | [根 README 范例](assets/root-readme.md) |
| 私有服务快速安装说明 | [私有服务部署](../me-tools/references/server-deploy.md) |
| 完整接入联动 Git | [Git 接入](../me-tools/references/git-setup.md)（明确跳过 Git 时不动） |
| Windows 本机验收规则 | [本机验收](../me-tools/references/local-verify.md) |

接入项目默认只补启动与验收入口。本地相对链接与锚点校验：`python -B <技能目录>/scripts/check_links.py --root <项目根> <相对路径...>`。
