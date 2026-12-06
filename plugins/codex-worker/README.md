# Codex Worker 2.1.0

Antigravity 通过本机常驻 `codex app-server` 直接派单给 Codex CLI。模型、思考深度、速度和执行权限继续沿用本机角色配置。

| 场景 | 用法 |
| --- | --- |
| 一件事 | codex_run_task。默认立即返回 run_id。兼容需要同步最终回执的调用方请显式传 background=false。 |
| 独立工作 | codex_run_batch 默认同时启动全部子任务，每批最多 100 项。共享验收写在批次 verify_cmd，全部子任务完成后只运行一次。相同的子项命令会自动跳过。 |
| 边跑边做别的事 | 默认先拿 run_id。用 codex_get_result 传 run_id 和 wait_seconds（最长 560 秒）等待结果。插件不主动唤醒宿主。 |
| 只依赖一个子任务 | 传 run_id、task_id、wait_seconds、brief=true。该项完成就返回摘要；省略 brief 可取原文。批次验收仍看整批最终回执。 |
| 更多细节 | codex_get_result 传 run_id 和 task_id。单任务用 task，批次用子任务 id，批次验收用 @batch。详情保留 Codex 最终原文、会话 ID、实际可识别的模型参数及可用的失败诊断。验收日志保留末尾最多 25 行、1200 字。 |
| 等待被打断、用户补充要求 | 用原 run_id 等待；编号丢失时给 codex_get_result 单传 workspace，按任务描述找回编号。返回本进程内该项目的在途任务及最近 3 个完成回执。完成后仅在确需追加修改时传 session_id 和增量要求。 |
| 看 Git 状态 | 默认派单和收尾都不跑 Git。显式传 include_git=true 后，仅在收尾读取工作区状态，含既有改动。 |

完全相同的在途参数在同一个 MCP 服务进程内共用一次执行，同步和后台模式可以互相接续。已完成后再次派单会重新执行。服务在内存保留最近 32 个已完成任务或批次；重启会清空回执。请在同一服务内用 run_id 取结果。

派单只能保留或收紧角色的沙箱权限。单项 verify_cmd 沿用该任务的实际权限，批次共享验收取所有子项中最严格的权限。受限验收通过 Codex 沙箱执行；沙箱不可用时验收失败。需要写构建产物的验收应放在已授权写入的任务中。

startup_ms 从服务进入单个子任务到 CLI 进程启动，elapsed_ms 为该子任务含验收的总耗时。两者均不含宿主排队。并发受本机资源和模型服务配额影响。

单任务详情的 codex_ms 和 verify_ms 分别计量 CLI 运行和服务端验收。
