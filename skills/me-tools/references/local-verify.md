# Windows 本机验收

适用于 Windows 开发机 `D:\project`；原生 Linux 或远端主机按目标环境与项目约定执行。

- 验收入口不明跑 `dev plan`；覆盖匹配用 `dev verify` 或对应专项，缺项另补。
- 优先用项目入口按实际依赖判断增量范围。复用前核对输入内容、工具链、配置、运行环境和已通过的用例。依赖不明、证据失效或缺项时补跑相关检查，无法界定影响时跑总验收。不能仅凭时间戳、命令成功或同名产物判定可复用。
- 找不到 `dev` 直接调 `D:\code\envs\bin\dev.cmd`；仅工具本身异常才跑 `dev doctor --deep`。
- 一次性构建、浏览器配置、解包和下载验证放 `dev run -- <命令>` 或 `dev verify` 自动回收的临时目录（`TEMP`/`DEV_TEMP`）。仅需长期留存的发行包放 `D:\code\releases\<项目>\<版本>`，不另存验证副本。
- 验已提交版本用 `dev run --snapshot <版本> -- <命令>` 隔离未提交改动；需 Git 历史改 `--checkout <版本>`。
- 验 Linux 运行态/安装脚本/`systemd` 用本机唯一 WSL2 `Debian`（Debian 13 x86-64，已开 `systemd`），在 `/tmp` 或 `/srv/ai-tests` 建隔离目录并配独立端口。
