本仓库维护个人 Agent 工作流。跨项目约定只改 `global/AGENTS.md`，此处只放维护本仓库的约定。
纯文案、标题和格式小改只查差异与受影响引用。技能指令、规则或脚本改动跑相关测试，影响公共行为、跨模块或推送前用 `python -B scripts/verify.py` 总验收。
同步本机前后用 `python -B scripts/deploy.py --check` 核对差异。
