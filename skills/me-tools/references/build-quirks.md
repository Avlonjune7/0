# Go 与 Android 便携构建

## Go 构建

- Windows 下，Go 测试使用 `file:` URI 打开临时 SQLite 数据库却报“无法打开”时，检查临时目录路径是否含 `#`。若路径未经 URI 转义，将当前测试进程的 `TMP`、`TEMP` 指向不含 `#` 的可写目录，再重跑失败用例。
- Windows 复用便携编译器跑 Go + SQLite 测试时，先用本轮的 CGO、编译器和链接参数编译并运行一个实际读写 SQLite 的定向测试（`go test -count=1`）。通过后再跑全套；若链接报 Zig 标准库文件缺失，换完整工具链重跑同一用例。
- 本机开发测试用宿主目标；部署 Debian 时先查明服务器架构再交叉编译 Linux 产物（含 CGO 时选兼容工具链）。目标平台变量仅在构建进程生效，部署后验证目标环境实际运行。

## Android 便携构建

- 无 Android Studio 时，将便携 JDK 与 `cmdline-tools` 解压到短根目录（用完即删），仅安装目标 `platforms`/`build-tools`；国内网络下用临时 `--init-script` 的 `beforeSettings` 原地将 `google()`/`mavenCentral()` 重写为阿里云镜像（不用 `settingsEvaluated` 追加），构建加 `--no-daemon`。模块自带 `repositories` 时先核对仓库模式，并分别确认插件与应用依赖的实际下载来源（不全局强改模式、不替换项目私有仓）。
