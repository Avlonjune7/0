# Codex Worker 路由

- 主 Agent 直办小改、问答和进程排查。需要委派时直接用 codex_run_task，传目标、路径、不可丢的约束和验收条件。源码由 Codex 就地读。
- 独立任务一次 codex_run_batch 全部派发。有依赖的步骤按顺序交接。共享构建只传一次批次 verify_cmd。
- 改文件或构建一律传 background=true，保留 run_id 并长等一次。等待被打断或收到补充要求时，先取原单；编号丢失时 codex_get_result 单传 workspace 找回。原单结束后才用 session_id 追加差异，勿重派。
- 模型、深度、速度沿用角色配置。项目有更具体的规则时优先遵守。
