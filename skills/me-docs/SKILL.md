---
name: me-docs
description: 项目建档与交接、规格管理、文档重组、专门核对文档与实现，或确认用法、接口、配置、业务规则、架构、模块职责、数据流或开发部署入口变化后同步说明与示例。读文档了解项目、纯润色、未改变文档事实的内部重构、单独初始化 Git 跳过。
---

# me-docs

已接入[交付门禁](../me-tools/references/delivery.md)时，改动前登记，交付时核对残留旧参数与引用。

只核对就报告差异，不写文件。接入现有项目默认只补启动与验收入口，优先更新原文。`PRIVATE.md`、`ssh.md` 等私有资料不索引、不迁移、不清理。

| 当前任务 | 按需查阅 |
| --- | --- |
| 核对源码与文档，或随实现更新现有说明和示例 | [同步与验收](references/sync.md) |
| 建档、交接、文档归属不明、合并或重组、决定是否新增文档 | [文档分工](references/layout.md) |
| 写规格、保存或替代旧版 | [规格管理](references/layout.md#规格管理) |
| 新写用户说明或开发交接，需要参考结构 | [README 范例](assets/root-readme.md) 或 [AGENTS 范例](assets/root-agents.md) |
| 私有服务快速安装说明 | [一键安装交付](../me-tools/references/server-deploy.md#一键安装交付) |
| 明确要求完整接入且未排除 Git | [Git 接入](../me-tools/references/git-setup.md)，仅整理文档不初始化仓库 |
| 交接时需核实 Windows 验收入口、覆盖或缓存复用 | [本机验收](../me-tools/references/local-verify.md) |
