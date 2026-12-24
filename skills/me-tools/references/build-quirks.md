# Go 与 Android 便携构建

## Go 构建

- Windows 下 Go 测试用 `file:` URI 打开临时 SQLite 报“无法打开”时，查临时路径是否含 `#`；未转义则将当前测试进程 `TMP`/`TEMP` 指向无 `#` 可写目录重跑。
- 复用便携编译器跑 Go + SQLite 测试，先用本轮 CGO/编译器/链接参数跑通一个实际读写 SQLite 的定向测试（`go test -count=1`）再跑全套；报 Zig 标准库缺失则换完整工具链。
- 本机测试用宿主目标；部署 Debian 先查服务器架构再交叉编译（含 CGO 选兼容工具链），平台变量仅限构建进程，部署后实测目标环境。

## Android 便携构建

- 无 Android Studio 时，将便携 JDK 与 `cmdline-tools` 解压到短根目录（用完即删），仅装目标 `platforms`/`build-tools`；国内网络用临时 `--init-script` 的 `beforeSettings` 原地将 `google()`/`mavenCentral()` 改写为阿里云镜像（不用 `settingsEvaluated` 追加），构建加 `--no-daemon`。模块自带 `repositories` 先核对仓库模式并分别确认插件与应用依赖下载源（不全局强改模式、不替换项目私有仓）。
