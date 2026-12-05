# Codex Worker 路由

- **主 Agent 直办**：纯问答、轻量查询、或 1~2 行极小改动。
- **单任务委派 `codex_run_task`（不开子 Agent）**：新功能、多文件改动、重构、复杂修 Bug；委派前不先读大量源码，按需传 `agent`（`explorer`/`worker`/`reviewer`，默认 `worker`）、`files_hint`、`verify_cmd`（由服务端实跑验收）；追改只传回执给出的 `session_id`。
- **多任务真并发 `codex_run_batch`**：适合拆分并行时（多模块调研、前后端等互不重叠路径并行开发、多维度评审），1 次调用打包并发派单；并发写入任务必须传互不重叠的 `files_hint`。批次回执默认一行摘要，需排查细节时再调 `codex_get_result`。
- **参数与回执**：未指定时省略 `model`/`reasoning_effort`/`speed`（继承 `~/.codex/agents/<agent>.toml`）；如实汇报实际模型、思考深度、请求速度档、改动观测与 `verification_status`（`unverified` 不宣称已验收）；写入批次部分失败时必须列出已执行项与可能残留改动。
- 若当前项目另有更具体的委派规则，优先遵守项目规则。
