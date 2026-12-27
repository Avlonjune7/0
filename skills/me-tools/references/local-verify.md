# Windows 本机验收

仅适用 Windows 开发机的 `D:\project`。个人工具以本机为准，业务项目按部署和兼容目标验证。原生 Linux 或远端主机遵循目标环境和项目约定。

## 入口与覆盖

优先项目命令。入口不明先跑 `dev plan`，覆盖匹配才选 `dev verify` 或专项。找不到 `dev` 直接调 `D:\code\envs\bin\dev.cmd`，仅工具本身异常才跑 `dev doctor --deep`。

先做可能改变实现的专项，再按最终差异补验。核对输入、工具链、配置、环境和已通过用例。复用仍有效的覆盖，影响不明跑总验收。时间戳、成功退出或同名产物不足以证明可复用。

## 隔离方式

| 目标 | 做法 |
| --- | --- |
| 隔离未提交改动，仅验指定版本 | `dev run --snapshot <版本> -- <命令>`，需 Git 历史改用 `--checkout <版本>` |
| 一次性构建、浏览器配置、解包或下载验证 | 用 `dev run -- <命令>` 或 `dev verify` 自动回收的 `TEMP` / `DEV_TEMP`，仅需长期保存的发行包放 `D:\code\releases\<项目>\<版本>` |
| 验 Linux 运行态、安装脚本或 `systemd` | 用本机 WSL 2 `Debian`（Debian 13 x86-64，已开 `systemd`），在 `/tmp` 或 `/srv/ai-tests` 隔离目录、端口与数据，只清理本次资源 |
