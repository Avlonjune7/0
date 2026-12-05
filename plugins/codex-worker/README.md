# Codex Worker（全局插件 v1.4.0 高效版）

- **前后端并发写（默认不限并发）**：互不重叠的 `files_hint` 可直接并行写，按绝对路径防同文件撞车；`max_concurrency=1` 支持串行改同一文件。
- **自由实跑 `verify_cmd`**：写任务可直接传任意项目测试/构建命令，服务端采集真实退出码返回 `verified` / `verify_failed` / `unverified`。
- **全异常防挂起 + 超时回收**：后台线程全量异常兜底（绝不静默卡死），单次/整批共用总截止时间（≤ 560s）并回收整棵子进程树。
- **短回执渐进式披露**：`codex_run_batch` 每项仅回 ≤ 180 字一行摘要，完整输出与失败诊断通过 `codex_get_result(run_id, task_id)` 按需展开。
