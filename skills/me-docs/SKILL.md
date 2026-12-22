---
name: me-docs
description: 接口、配置、权限或用法变化时同步说明和示例。项目接入、建档、重写 README、整理文档或对照源码查错。跳过无行为变化的小改。
---

# me-docs

只核对就报告差异。获准同步时按[行为变化](references/sync.md)查受影响的说明、示例和项目约定。区分过期说明、实现缺陷和未决冲突，保留历史及已批要求。

接入默认只补启动和[验收入口](../me-tools/references/verify.md)。完整接入才联动 [Git 接入](../me-tools/references/git-setup.md)，明确跳过 Git 时不动。建档或整理按[文档分工](references/layout.md)保留独有信息并修复引用。PRIVATE.md、ssh.md 等私有资料不索引、不迁移、不清理。

按需取用[根 README](assets/root-readme.md)、[模块说明](assets/module-readme.md)、[工作约定](assets/workflow.md)或[私有服务安装说明](../me-tools/references/server-deploy.md)。本地链接检查用 `python -B <技能目录>/scripts/check_links.py --root <项目根> <相对路径...>`。
