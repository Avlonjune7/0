# Codex Worker 路由

- 主 Agent 直办小改、问答和进程排查。需要委派时直接用 codex_run_task，传目标、路径、不可丢的约束和验收条件。源码由 Codex 就地读。
- 独立任务一次 codex_run_batch 全部派发。有依赖的步骤按顺序交接。共享构建只传一次批次 verify_cmd。
- 有别的事可做时用 background；结束时按 run_id 长等一次，勿轮询或重新派单。追改用同一 session_id，只传增量。失败或摘要不够时按 task_id 取原文。
- 模型、深度、速度沿用角色配置。项目有更具体的规则时优先遵守。
