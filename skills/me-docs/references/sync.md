# 源码与文档同步验收

改动前从已批规格或明确需求提取 AC，列出将过期的说明、示例和关键事实。按原入口、旧值、别名及上下游引用反查，不从已经改过的文件倒推范围。只更新当前版本，保留历史和已批规格。

每个可验收改动完成后，运行项目测试并核对这些事实。优先复用项目已有契约测试。在 Git 项目根用[同步检查](../scripts/check_sync.py)逐份验证本次更新，按实际 AC 替换示例。参数由执行者准备，不要求用户列文档。

```text
python -B <me-docs目录>/scripts/check_sync.py --base <起点提交> --expect README.md "前 50 条" --expect orders/README.md "未传时取 50" --expect docs/API.md "|limit|50|" --expect docs/operations.md "默认只给五十条" --expect examples/query.sh "?limit=" --forbid examples/query.sh "?pageSize="
```

- 每份应更新的文件都传 `--expect 文件 新文本`，需要排除的过时说法加 `--forbid 文件 旧文本`。可重复，按 UTF-8 正文做字面匹配。至少包含一份说明或验收记录（Markdown、MDX、RST、AsciiDoc 或 TXT）。纯重构用实际验证结论，不能靠空白或无关改动过关。
- 默认对照 HEAD 检查工作区，含未忽略的新文件。跨提交或在干净检出上验收，用 `--base` 指定任务起点。提交前加 `--staged` 复核实际暂存内容，不能借用未暂存或他人的改动。非 Git 项目对照改前快照逐项核实，不为检查初始化仓库。
- 不传事实时只检查常见源码变更是否伴随文档变化。脚本无法推断所有影响或业务语义。提交或交付前按最终差异反查遗漏，核对实现、测试结果与每处说明，再查链接。事实不符、范围不全或无法验证时不得报通过。
