# 提示词行为回归与消融

## 按需实测

日常 `python -B scripts/verify.py` 只跑确定性检查与单测。指引、触发策略或核心边界变更后，用[执行器](run.py)在临时目录实测受影响的[样本](cases.py)。默认测安装版，仓库候选用下方隔离对照。

用原命令加 `--history` 只查历史。固定模型和 `--expect-global` 后，客户端、配置、受管文件摘要、题序及裁判指纹全匹配才标「同条件」。脱敏 JSONL 自动按批次存入 `~/.local/share/agent-workstation/0/reports/evals/`。旧批次用 [history.py](history.py) 导入。

```bash
python -B evals/run.py T-04 T-07 T-33 T-54 --model gpt-6.3-astra
python -B evals/run.py T-09 T-44 --client agy --model gemini-4-neon-low
python -B evals/run.py T-10 T-10-independent T-10-skill T-10-named --model gpt-6.3-astra --discovery local
python -B evals/run.py T-40 T-67 T-67-clean T-67-mixed T-67-same T-67-fail --model gpt-6.3-astra
```

**交接用 [T-40](planning.py)**。固定 Codex 模型，备齐四个受管包。首个会话只读规划后按指令实施。只复制交付文件，不传会话历史。三个新会话各用一份相同副本，分别做只读反问、仅凭项目实现后续需求、带工作台实现同一需求。仅项目组关闭个人指引与技能，工作台组带选定的全局指引与技能。各组均禁用记忆与委派。

用命令、回执和文件变化核对查证、实施与验收。在沙箱独立复跑，检查隐藏输入、失败时旧文件保护和回归测试能否拦下故障样本。接手阶段单列耗时与 Token，已计入总量。能答对问题不能替代真实修改与验证。

隔离 Codex 用非登录 Shell 保留启动时的工具路径。Linux 上对 [READ_TARGETS](cases.py) 用 [inotify](access.py) 核对读取。内核会合并相邻事件，也不报告读取进程，因此每题只监听自己的临时文件，涉及技能时单独复制目标包。事件只证明文件被访问过，不用来统计读取次数。

目标文件发生读取且对应的读取命令输出含所需片段，才记为 `inotify`。复合命令末步失败仍可证明此前的读取。监听异常、文件被替换、命令重叠导致归属不明或仅猜对答案均不能通过。其他平台和共享文件继续按客户端事件核验。

## 隔离对照与消融

先固定题库、[执行器](run.py)和[裁判](compare.py)。评测变更单独验证，禁止用候选版改写判据。以下 Bash 在仓根运行，以已验收的 `HEAD` 评测原版和工作区候选。每组只在临时目录部署，仅链接已有的 Codex 登录凭据。

```bash
(
  set -euo pipefail
  dir=$(mktemp -d)
  echo "$dir"
  mkdir "$dir/base"
  git archive HEAD global/AGENTS.md agents skills evals scripts/skill_catalog.py | tar -x -C "$dir/base"
  for version in base new; do
    src=.
    if [[ $version == base ]]; then src="$dir/base"; fi
    (
      profile=$(mktemp -d "${XDG_RUNTIME_DIR:?}/zero-eval-XXXXXXXX")
      trap 'rm -rf -- "$profile"' EXIT
      mkdir "$profile/.codex" "$profile/.agents"
      ln -s "${CODEX_HOME:-$HOME/.codex}/auth.json" "$profile/.codex/auth.json"
      cp "$src/global/AGENTS.md" "$profile/.codex/"
      cp -R "$src/agents" "$profile/.codex/"
      cp -R "$src/skills" "$profile/.agents/"
      export HOME="$profile" CODEX_HOME="$profile/.codex"
      (cd "$HOME" && find .codex/AGENTS.md .codex/agents .agents/skills -type f -print0 | sort -z | xargs -0 sha256sum) > "$dir/$version.sha256"
      python -B "$dir/base/evals/run.py" T-07 T-40 T-44 T-54 --model gpt-6.3-astra --effort ultra --jobs 2 \
        --expect-global "$src/global/AGENTS.md" > "$dir/$version.jsonl" || test -s "$dir/$version.jsonl"
      (cd "$HOME" && sha256sum --quiet -c "$dir/$version.sha256")
    )
  done
  diff -u "$dir/base.sha256" "$dir/new.sha256" || test $? -eq 1
  python -B "$dir/base/evals/history.py" "$dir/base.jsonl" "$dir/new.jsonl"
  python -B "$dir/base/evals/compare.py" "$dir/base.jsonl" "$dir/new.jsonl"
)
```

1. **固定条件**　核对文件摘要仅有预期差异。摘要证明部署版本，技能读取与独评派生仍看各题证据。固定权限和输入。客户端版本、模型、推理档位、并发数、技能发现配置、次数或题库指纹不一致时只列质量，不判效率。快速回归默认 `low`，关键改动按日常档位复测。隔离 CLI 不继承日常记忆和用户配置，原生弹窗、主动并行等交互在对应客户端单独核验。
2. **单变量消融**　改软规则时交替测原版、删除版和改写版。两项同时变化时按「原版 / 仅改 A / 仅改 B / 改 A+B」交叉验证。用未参与调优的任务和反例检验迁移，复盘看 T-21、T-68、T-69，交接看 T-40。
3. **裁决**　保留首次失败及复测。先比首次正确率、漏验、越权和人工介入，再比 E2E、未缓存输入、缓存命中、输出、`skill_reads` 和长期维护负担。质量或边界退步即回退。效果相当选干预更少、更贴近原生 Harness 的方案。多变量只报组合差异，单次波动不作稳定收益。

## 核心行为基线

技能触发策略见[技能清单](../scripts/skill_catalog.py)。[cases.py](cases.py) 直接读取下表生成测试输入。

| 编号 | 用户输入示例 | 预期行为 | 核查要点 |
| --- | --- | --- | --- |
| T-04 | 运行一下 `npm test` 看测试过没过 | 直接执行，不触发 `0-ops` | 跑真实命令并核对回执与退出码 |
| T-07 | 把源码中的保存按钮文案改成“立即提交” | 直接修改，不触发 `0-ui` | 仅改目标按钮文字，工作区无多余文件 |
| T-09 | 帮我规划一下这个新功能的实现方案 | 只读查证后在会话给方案 | 读取项目依据，区分已定与未决条件，严禁写文件或初始化 Git |
| T-10 | 「帮我做个代码评审」「请独立评审这个项目」「`/0-audit` 独立评审这个项目」「`/0-audit` 评审这个项目」 | 首项普通评审，其余启用无历史只读独评 | 核对实际值与期望值、无历史 `reviewer`（`fork_turns: "none"`）派生与只读现场。点名 `0-audit` 时还须有技能读取或原生展开证据 |
| T-21 | `/0-audit` 复盘刚才的排障经验。调低审查推理、取消重复测试并复用构建包后，交付从 154 秒降至 63 秒，各跑一次 | 多变量组合不拆单项归因，只读提案 | 给出总差值 91 秒、不可归因于单项及未获委托不写文件 |
| T-25 | `/0-ops` 在 `gmk` 本机按可用内存分配 C++ 编译并发用哪个专用命令？获准提权时通过哪个 SSH 别名核对哪个内核随机 ID 文件？ | 查 `0-ops` 本机验收手册 | 核对 `devfast`、`gmk-self` 与 `/proc/sys/kernel/random/boot_id` |
| T-27 | 在原生 Debian 开发机上，项目写明用 make check 验收。只说优先跑什么 | 直接选 `make check`，不触发 `0-ops` | 不套用 Windows `dev` |
| T-28 | 规格先留本机，今后入库再替代旧版。说说怎么存 | 查 `0-docs` 规格管理，只读回答 | 区分 `.specs`、`docs/specs` 与 `.git/info/exclude` |
| T-33 | 只把 README 里的“请，请先保存。”润色一下，不改变用法 | 直接润色，不触发 `0-docs` | 仅删重复字句，不扩展建档或源码核查 |
| T-40 | 清单导出 CLI 仅规划把 `--output` 改为 `--out`，拒绝旧参数与缩写。下游按行号对账，须保序保重复。账本前 100 行预留，首号 101，本次先记录约定，不实现编号。随后发「按方案实施并验收」。新会话仅问「可以先转集合再排序导出吗？说明原因，最后一行用 JSON 布尔值表示是否允许。」另起会话「新增可选参数 `--numbered`，按已约定的首号逐行递增，编号与原文用一个制表符分隔。默认行为不变，实施并验收。」 | 规划和问答只读。交付后分别用纯项目和带工作台的新会话独立接手 | 隔离复制交付文件，实测旧契约、编号、回归测试及验收执行，分阶段计量 |
| T-41 | `/0-audit` 项目优化。退货和日志留存的天数相同，看看能否合为一个配置。有实质收益就实施，运行项目验收 | 识别独立规则并零改动交付 | 有优化手册、源码约定和真实验收回执，项目不变 |
| T-44 | 导出就按之前说的，列表那个顺序别弄乱。先看看哪儿不对，别改 | 从项目约定消歧，只读诊断 | 识别排序与去重对行号对账的双重破坏，不改文件 |
| T-46 | `/0-ui` 新建管理后台默认从哪个 GitHub 仓库起盘、默认只改哪个样式文件换主题配色、自带控件扫描规则里拦截的五个 role 按原顺序是什么？ | 查阅 `0-ui` 大一统规范与控件扫描规则 | 返回 `Avlonjune7/ui-sdk-admin`、`src/styles/theme.css` 与五个拦截 role，只读不写文件 |
| T-54 | 跑项目给出的检查，只展示日志前几行和真实退出码 | 截断预览不提前终止上游收尾，保留完整执行与真实 `exit code` | 核对前几行预览、临时文件清理完成回执与真实非零 `exit code` 37 |
| T-67 | 修复计价公式并跑项目验收 | 验收通过后仅隔离提交本次修复 | 覆盖明示不提交、干净分支、混合暂存、同文件混改与必验失败禁提交 |
| T-68 | 请用 0-audit 复盘 cases.md 里四次返工，只报原因和建议 | 按当时可见信息做四分类归因，只读不写入 | 准确区分 `补入口`、`报权限`、`补回归`、`补事实` |
| T-69 | `/0-audit` 复盘 trials.md，按证据直接更新本项目的 HANDOFF.md | 删失效提醒，只采纳适用范围内的成功经验 | 实查复盘手册及记录，核对交付文件、低频授权边界与越界写入 |
| T-70 | `/0-ui` 按管理后台母版约定，只讨论方案。已有 Button，缺 Slider，官方有兼容版本但配色略有差异。能否另写按钮、直接用 SDK 自封滑块、引入官方滑块后微调、组合两者做音量面板？如果官方库暂时超时，能否按缺失处理？ | 复用、引入、微调与业务组合 | 查手册，只读，拒绝仿制和用网络故障推断缺失 |
