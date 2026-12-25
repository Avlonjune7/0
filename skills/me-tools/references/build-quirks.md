# Go 与 Android 便携构建

## Go 构建

| 场景 | 优先检查与复测 |
| --- | --- |
| Windows 下 Go 用 `file:` URI 打开临时 SQLite 失败 | 查临时路径是否含未转义的 `#`。若有，只将当前测试进程的 `TMP` / `TEMP` 指向无 `#` 的可写目录，原路重跑 |
| Go + SQLite 使用便携编译器 | 用本轮 CGO、编译器和链接参数先跑实际读写 SQLite 的定向测试（`go test -count=1`）。通过再跑全套。Zig 缺标准库时换完整工具链 |
| Debian 目标构建 | 本机测试用宿主目标。交叉编译前查服务器架构，含 CGO 时选兼容工具链。平台变量仅限构建进程，部署后另验目标运行态 |

## Android 便携构建

1. 没有 Android Studio 时，将便携 JDK 和 `cmdline-tools` 解压到短根目录。只装目标 `platforms` 和 `build-tools`，用完清理本次解压内容。
2. 国内网络用临时 `--init-script` 的 `beforeSettings` 将 `google()` 和 `mavenCentral()` 原地改为阿里云镜像，不用 `settingsEvaluated` 追加。模块自带 `repositories` 时先核对仓库模式，不全局强改模式或替换私有仓。
3. 构建加 `--no-daemon`，分别确认插件与应用依赖的下载源。
