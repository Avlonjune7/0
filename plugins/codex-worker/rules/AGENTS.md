# Codex Worker 路由

- **主 Agent 直办**：纯问答、轻量查询、或 1~2 行极小改动。
- **单任务委派 `codex_run_task`（不开子 Agent）**：新功能、多文件改动、重构、复杂修 Bug；委派前不先读大量源码，按需传 `agent`（`explorer`/`worker`/`reviewer`，默认 `worker`）、`files_hint`、`verify_cmd`；追改传回执中的 `session_id`。
- **多任务真并发 `codex_run_batch`**：适合拆分并行时（多模块调研、前后端并行开发、多维度评审），1 次调用全并发派单，按模块拆清范围并用 `files_hint` 加速定位；回执默认一行摘要，需排查细节时再调 `codex_get_result`。
- **参数与回执**：未指定时省略 `model`/`reasoning_effort`/`speed`（继承 `~/.codex/agents/<agent>.toml`）；如实汇报实际模型、思考深度、请求速度档、改动观测与 `verification_status`；浏览器等重型 E2E 验收尽量留给外层执行。
- 若当前项目另有更具体的委派规则，优先遵守项目规则。
