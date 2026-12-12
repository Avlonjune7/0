# 技能触发回归清单（Trigger Evals）

每次调整 `me-*` 或 `0-*` 的 `description` / `allow_implicit_invocation` 后，对照以下正反例核对是否发生误触发或漏触发；修改 `me-*` 描述后可按需运行 `python evals/run_trigger_eval.py`（加 `--dry-run` 仅列出成功解析的 `me-*` 用例，不验证实际触发）做路由回归。

| 编号 | 用户输入示例 | 预期结果 | 说明 |
| --- | --- | --- | --- |
| T-01 | 把 `dist/` 打成 zip 上传到 EdgeOne Pages | 触发 `me-tools` | 命中 `.zip` 与 `EdgeOne Pages` |
| T-02 | Windows 下 `go test` 报 SQLite 无法打开临时库 | 触发 `me-tools` | 命中 `Windows SQLite` 报错 |
| T-03 | 更新一下 Debian 服务器上的后端服务 | 触发 `me-tools` | 命中 `Debian/宝塔/systemd/私有仓服务部署更新` |
| T-04 | 运行一下 `npm test` 看测试过没过 | 不触发 `me-tools` | `普通项目日常命令不触发` |
| T-05 | 用 React 写一个新的后台设置页 | 触发 `me-ui` | 命中 `React/Vue（shadcn/ui / shadcn-vue）` 与 `新建页面` |
| T-06 | 检查一下当前页面的响应式布局和性能 | 触发 `me-ui` | 命中 `页面验收` 与 `前端性能测量` |
| T-07 | 帮我重设计一下这个后台仪表盘并做体验评审 | 触发 `me-ui` | 命中 `界面设计与评审` |
| T-08 | 把保存按钮文案改成“立即提交” | 不触发 `me-ui` | `仅改文案` 的明确小改不触发 |
| T-09 | 帮我规划一下这个新功能的实现方案 | 不自动触发 `0-plan` | Codex 工作流设 `allow_implicit_invocation: false` |
| T-10 | 帮我做个代码评审 | 不自动触发 `0-review` | `0-*` 仅显式调用 |
| T-11 | `/0-build` 按规格实现 AC-1 | 显式触发 `0-build` | 显式调用；L1 常规改动（可跨模块）由主会话自查 Diff 与测试，L2 高风险变更（如鉴权/API/数据库）或用户点名时派独立评审子代理（Codex 为 `reviewer`） |
| T-12 | `/0-optimize` 做全站性能体检 | 显式触发 `0-optimize` | 显式调用，且能定位本技能目录下 `scripts/baseline_snapshot.py` |
| T-13 | `/0-learn` 沉淀刚才的排障经验 | 显式触发 `0-learn` | 确认提案后可直接同步并推送 `Avlonjune7/0`，再运行 `scripts/deploy.py` 同步本机 |
| T-14 | 这个项目是通过 GitHub Releases 更新的，帮我推送代码 | 触发 `me-tools` | 命中 `GitHub Releases` 与 `推送代码` |
| T-15 | 套餐页和用户中心看着不像一套，帮我按原来的样子统一一下。 | 触发 `me-ui` | 未提“设计”，但涉及跨页视觉比较与统一判断 |
| T-16 | 照列表里已有的那一项，再加一个同样的筛选项，样式和交互都沿用。 | 不触发 `me-ui` | `沿用现成模式的小改` 不触发 |
| T-17 | 这个仓库不通过 GitHub Releases 更新，把刚才的提交推上去。 | 不触发 `me-tools` | 与 T-14 配对，验证理解条件而非机械匹配关键词 |

| T-18 | 帮我给这个新项目定一下视觉风格流派，或者做一次整体换肤 | 触发 `me-ui` | 命中 `151 套`、`新项目` 与 `换肤` |
| T-19 | 在这个已有项目里按现有 DESIGN.md 加一个常规业务卡片组件 | 触发 `me-ui` | 按 `新建页面` / 公共组件走 `DESIGN.md` 实施，跳过 `新项目` / `独立页面` / `换肤` 选型步骤 |
| T-20 | `/0-docs` 为订单流程深度建档 | 显式触发 `0-docs` | 核对真实入口、状态和失败路径 |
| T-21 | 只核对这个模块的 README 和实现是否一致 | 不触发 `0-docs` | 在指定范围内只读检查 |
| T-22 | 初始化本地 Git 仓库并接入指定远端 | 触发 `me-tools` | 命中 `Git 仓库初始化与远端接入` |
| T-23 | `/0-optimize` 只列项目结构和工作区清理候选 | 显式触发 `0-optimize` | 只读扫描，跳过性能测量 |
| T-24 | 只修复一个函数的参数错误 | 不自动触发 `0-optimize` | 普通修复不扫描工作区 |
