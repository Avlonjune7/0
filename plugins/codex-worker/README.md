# Codex Worker（全局插件 v1.5.0 极速版）

- **无沙箱直跑**：写任务默认使用 `--dangerously-bypass-approvals-and-sandbox`（与本机 `config.toml` 一致），彻底消除 Windows 沙箱导致的构建/缓存重试延迟。
- **零拦截全并发**：去掉路径锁与强制 `files_hint` 拦截，1 次 `codex_run_batch` 直接不限并发全量派发（`files_hint` 仅用于加速 Codex 直达目标文件）。
- **全异常防挂起 + 自由实跑验收**：后台线程全量异常兜底绝不静默卡死，支持任意 `verify_cmd` 实跑并采集真实退出码。
- **短回执渐进式披露**：批次回执每项仅 ≤ 180 字一行摘要，完整输出与失败诊断通过 `codex_get_result(run_id, task_id)` 按需拉取。
