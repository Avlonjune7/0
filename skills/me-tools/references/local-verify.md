# Windows 本机验收

仅适用 Windows 开发机的 `D:\project`。原生 Linux 或远端主机遵循目标环境和项目约定。

## 入口与覆盖

项目已给命令就直接用。入口不明先跑 `dev plan`，覆盖匹配才选 `dev verify` 或对应专项。找不到 `dev` 直接调 `D:\code\envs\bin\dev.cmd`，仅工具本身异常才跑 `dev doctor --deep`。

复用前按实际依赖核对输入内容、工具链、配置、运行环境和已通过用例。保留项目必验，重验受影响部分，另补缺项。无法界定影响时扩大到总验收。时间戳、命令成功或同名产物均不足以证明可复用。

## 隔离方式

| 目标 | 做法 |
| --- | --- |
| 隔离未提交改动，仅验指定版本 | `dev run --snapshot <版本> -- <命令>`，需 Git 历史改用 `--checkout <版本>` |
| 一次性构建、浏览器配置、解包或下载验证 | 用 `dev run -- <命令>` 或 `dev verify` 自动回收的 `TEMP` / `DEV_TEMP`，仅需长期保存的发行包放 `D:\code\releases\<项目>\<版本>` |
| 验 Linux 运行态、安装脚本或 `systemd` | 用本机 WSL2 `Debian`（Debian 13 x86-64，已开 `systemd`），在 `/tmp` 或 `/srv/ai-tests` 隔离目录、端口与数据，只清理本次资源 |
