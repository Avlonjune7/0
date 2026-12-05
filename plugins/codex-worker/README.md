# Codex Worker（全局插件 v1.3.1 封版）

- **按绝对路径并发写（默认不限并发）**：前后端等互不重叠路径可并行写；跨父子工作区、大小写同路径或漏填 `files_hint` 自动拦截；`max_concurrency=1` 支持串行改同一文件。
- **批准测试入口自动验收**：`verify_cmd` 仅允许 `workspace-write` 写任务调用（只读角色禁止触发），且仅放行 `settings.json` 中 `approved_verify_cmds` 白名单前缀（无 shell 拼接），返回 `verified` / `verify_failed` / `unverified`。
- **全链路统一截止时间**：单任务与整批的排队、Codex 执行与验收共用总截止时间（≤ 560s，低于 MCP 600s 超时），超时回收整棵子进程树。
- **短回执渐进式披露**：`codex_run_batch` 派发前拦截重复 `id`，每项仅回 ≤ 180 字一行摘要；完整回复与失败诊断（`verify_output` / `error` / `diagnostic`）均可通过 `codex_get_result(run_id, task_id)` 按需取回。
- **严格续聊**：仅接受已登记的明确 `session_id`，未知会话与跨项目/跨角色续聊直接拒绝。
