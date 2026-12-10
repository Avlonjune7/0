# GitHub Style（GitHub 风格）

- **Slug**: `github-style`
- **类型**: visual · **分类**: modern
- **关键词**: GitHub、开发者、代码、简洁、灰度、蓝色、设计系统

## 定位与设计哲学
GitHub设计语言风格，简洁的界面层次、柔和的灰度系统、蓝色交互色、等宽代码字体与开发者友好的信息架构。

> GitHub design language style with clean interface hierarchy, a refined grayscale system, blue interactive color, monospace code fonts, and developer-friendly information architecture.

GitHub Style 是一种源于 GitHub 平台的设计语言，为全球数以千万计的开发者提供清晰、高效、无干扰的工作界面。它的设计哲学是"让内容说话"。

核心理念：
- 内容至上：代码和文档是主角，UI 是配角。所有设计决策都服务于内容的可读性和可操作性
- 灰度系统：精细的灰度层级构建视觉层次——从 #1f2328（文字）到 #f6f8fa（背景），每一级灰色都有明确的语义角色
- 蓝色交互：#0969da 作为唯一的主交互色，在灰色世界中精准引导用户注意力
- 功能色语义：绿色代表成功/合并，黄色代表警告/等待，红色代表危险/删除——每种颜色都有明确含义

这种风格适用于开发者工具、代码平台、技术文档、项目管理和任何面向技术受众的产品。

GitHub 的设计证明了一个道理：在信息密集的场景中，克制的视觉设计反而能创造最好的用户体验。每一个像素的装饰都必须有明确的功能理由，否则就不应该存在。

## 色彩与物理 Token
- **Primary**: `#0969da`
- **Secondary**: `#ffffff`
- **Accent**: `#1f883d` · `#9a6700` · `#cf222e` · `#1d7f98`
- **typography**: `{"heading":"font-semibold text-[#1f2328]","body":"text-sm text-[#1f2328]","mono":"font-mono text-sm text-[#1f2328]","sizes":{"hero":"text-3xl md:text-4xl","h1":"text-2xl md:text-3xl","h2":"text-xl md:text-2xl","h3":"text-lg md:text-xl","body":"text-sm","small"...`
- **border**: `{"width":"border","color":"border-[#d0d7de]","radius":"rounded-md","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_1px_0_rgba(27,31,36,0.04)]","md":"shadow-[0_1px_3px_rgba(27,31,36,0.12)]","lg":"shadow-[0_3px_6px_rgba(140,149,159,0.15)]","none":"shadow-none","hover":"hover:shadow-[0_1px_3px_rgba(27,31,36,0.12)]","focus":"focus:shadow-[0_0_0_3px_rgba(9,105,...`
- **spacing**: `{"section":"py-6 md:py-8","container":"px-4 md:px-6","card":"p-3 md:p-4","gap":{"sm":"gap-2","md":"gap-3","lg":"gap-4"}}`
- **colors**: `{"background":{"primary":"bg-white","secondary":"bg-[#f6f8fa]","accent":["bg-[#0969da]","bg-[#1f883d]","bg-[#cf222e]"]},"text":{"primary":"text-[#1f2328]","secondary":"text-[#656d76]","muted":"text-[#8b949e]"},"button":{"primary":"bg-[#1f883d] text-white borde...`

## 必须遵循（MUST / Do）
- 使用 GitHub 蓝 #0969da 作为主交互色
- 背景使用白色 #ffffff 和浅灰 bg-[#f6f8fa]
- 文字使用 #1f2328（深灰）和 #656d76（次要灰）
- 边框统一使用 border-[#d0d7de]
- 圆角使用 rounded-md（6px），保持一致性
- 代码块使用等宽字体 font-mono 和 bg-[#f6f8fa]
- 使用功能色语义：green #1f883d, yellow #9a6700, red #cf222e
- 保持紧凑但清晰的间距

## 风格红线（NEVER / Don't）
- 禁止使用渐变背景或彩色装饰
- 禁止使用重阴影 shadow-lg, shadow-xl
- 禁止使用非语义化的装饰色彩
- 禁止使用衬线字体
- 禁止使用过大的字体或过宽的间距
- 禁止使用动感十足的动画效果
