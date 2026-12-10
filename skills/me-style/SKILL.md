---
name: me-style
description: 个人 UI 视觉风格流派库（151 套：133 视觉 + 18 布局）：为新项目、独立页面或换肤锁定主视觉风格、物理 Token 与风格红线，与 me-ui 正交解耦。
---

# 个人 UI 视觉风格流派库（151 套）

## 职责边界
- **只管**：151 套美学流派的视觉方向、材质气质、物理 Token 与风格红线（`me-style/styles/` 与 `covers/` 为 AI 唯一真相源）。
- **不管**：大厂品牌 `DESIGN.md` 蓝本、组件骨架与页面验收（统一在 `me-ui`）。
- **两阶段预览**：先用独立离线工作台 `D:\project\design-preview\dist\index.html` 挑流派或大厂蓝本 → 再由 `0-build` 第 1 切片出单文件黄金骨架 HTML 确认。

## 选型规则
1. **定 1 个主风格**：从 [catalog.md](catalog.md) 检索，选定 **1 个**流派（`styles/<slug>.md`）。
2. **按需只读 1 份**：只读取选中的 `styles/<slug>.md`，严禁批量加载全库。
3. **局部借用（可选）**：确有需要时可配合 `me-ui` 的大厂蓝本，但必须**具体到页面或组件**。
4. **肉眼挑选**：本地浏览直接打开独立离线工作台 `D:\project\design-preview\dist\index.html`（AI 执行任务时无需读取）。
