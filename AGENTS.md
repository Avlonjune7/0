本仓维护个人 Agent 工作流，仅记仓库维护约定。

- 跨项目约定放 [global/AGENTS.md](global/AGENTS.md)，专项归对应技能，Windows 本机验收归 [me-tools](skills/me-tools/SKILL.md)；能由项目或工具解决的在原处解决。
- 维护工作流保留用户决定、偏好、授权边界与有效验收条件；精简或迁移前确认仍有指引、工具或测试承接；以结果、效率、回归与越权衡量，不追字数或文件数。
- 日常维护免用业务项目 `me-tools` 流程；用法变化同步说明。文案查差异与引用，脚本验受影响行为，公共/跨模块变更及推送前跑 `python -B scripts/verify.py`，缺证据如实说明。
- 分发只用 [scripts/deploy.py](scripts/deploy.py)，按[安装与维护](README.md#安装与维护)用已验收完整提交哈希先 `--check --verbose`，无冲突且获授权再写入；跨技能引用联合验收。
- 临时文件与产物放仓外，验收禁写缓存。

本仓「发布」「发版本」「发布 GitHub 版本」「更新 GitHub」均指验收后提交并推送 `main`，默认同步本机受影响范围，不重复询问；只改本地、不同步或创建 Release/标签/发行包须明确指定。多仓分别核对授权。
