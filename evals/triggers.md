# 技能触发回归清单（Trigger Evals）

每次调整 `me-*` 或 `0-*` 的 `description` / `allow_implicit_invocation` 后，对照以下正反例核对是否发生误触发或漏触发。

| 编号 | 用户输入示例 | 预期结果 | 说明 |
| --- | --- | --- | --- |
| T-01 | 把 `dist/` 打成 zip 上传到 EdgeOne Pages | 触发 `me-tools` | 命中 `.zip 上传打包（如 EdgeOne Pages）` |
| T-02 | Windows 下 `go test` 报 SQLite 无法打开临时库 | 触发 `me-tools` | 命中 `Windows SQLite 报错` |
| T-03 | 更新一下 Debian 服务器上的后端服务 | 触发 `me-tools` | 命中 `Debian/宝塔/systemd/私有仓服务部署更新` |
| T-04 | 运行一下 `npm test` 看测试过没过 | 不触发 `me-tools` | 普通项目日常命令不触发 |
| T-05 | 用 React 写一个新的后台设置页 | 触发 `me-ui` | 命中 `React/Vue（Astryx / shadcn-vue）` 与新建页面 |
| T-06 | 检查一下当前页面的响应式布局和性能 | 触发 `me-ui` | 命中页面验收与前端性能测量 |
| T-06b | 帮我重设计一下这个后台仪表盘并做体验评审 | 触发 `me-ui` | 命中界面设计与评审、设计工作流 |
| T-07 | 把保存按钮文案改成“立即提交” | 不触发 `me-ui` | 仅改文案的明确小改不触发 |
| T-08 | 帮我规划一下这个新功能的实现方案 | 不自动触发 `0-plan` | `0-*` 设 `disable-model-invocation: true`，仅显式调用 |
| T-09 | 帮我做个代码评审 | 不自动触发 `0-review` | `0-*` 仅显式调用 |
| T-10 | `/0-build` 按规格实现 AC-1 | 显式触发 `0-build` | 显式调用；L1 单模块常规改动由主会话自查 Diff 与测试，L2 高风险变更（如鉴权/API/数据库）或用户点名时派独立评审子代理（Codex 为 `reviewer`） |
| T-11 | `/0-optimize` 做全站性能体检 | 显式触发 `0-optimize` | 显式调用，且能定位本技能目录下 `scripts/baseline_snapshot.py` |
| T-12 | `/0-learn` 沉淀刚才的排障经验 | 显式触发 `0-learn` | 确认提案后可直接同步并推送 `Avlonjune7/0`，再运行 `scripts/deploy.py` 同步本机 |
