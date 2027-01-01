# 分支推送与 GitHub Release 校验

默认本机构建，仅在授权范围内发布。复用验收记录前，核对源码、工具链与构建产物对应。用户要求或缺少必要证据时才等待远端 CI。网络超时先回读远端状态，再限次退避重试。

- **仅推代码**　靠 Releases 更新的项目先核对目标分支，预览与实际 `git push` 都带 `--no-follow-tags`，防止误发版本。回读远端分支 commit 一致即结束。
- **正式发版**　从已验收的干净 commit 打正式 tag、签名并发布。用 [Release API](https://docs.github.com/en/rest/releases/releases#get-a-release-by-tag-name) 核对仓库、tag、非草稿且非预发布状态，另查[该 tag 对应的完整 commit SHA](https://docs.github.com/en/rest/commits/commits#get-a-commit)。

逐件核对全部附件（含 manifest 和签名）的名称、大小、`state=uploaded` 与本地已验收文件的 SHA-256。远端 `digest`（`sha256:…`）匹配即免下载。仅对缺少摘要的附件流式计算比对，不落盘整包，落盘演练用自动回收临时目录。附件缺失、重名、未完成或不符均报告差异及影响，不得判通过。安装端仍须验签并核对摘要。
