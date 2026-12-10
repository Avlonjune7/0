# Notion Style（Notion 风格）

- **Slug**: `notion-style`
- **类型**: visual · **分类**: minimal
- **关键词**: Notion、文档、极简、清爽、工具、协作、笔记

## 定位与设计哲学
极简清爽的文档工具风格，强调内容可读性和功能性，使用微妙的边框、柔和的悬停效果和清晰的文字层级。

> A minimalist and clean document tool style emphasizing content readability and functionality, using subtle borders, gentle hover effects, and clear typographic hierarchy.

Notion Style 是一种源于 Notion 应用的极简设计风格，强调内容的可读性和功能的直观性。通过微妙的视觉元素和清晰的层级结构，让用户专注于内容本身。

核心理念：
- 内容优先：设计服务于内容，不喧宾夺主
- 功能清晰：每个元素都有明确的功能目的
- 微妙交互：悬停和点击反馈轻柔自然
- 层级分明：通过字体大小和颜色区分信息层级

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#37352f`
- **Secondary**: `#ffffff`
- **Accent**: `#2eaadc` · `#eb5757` · `#0f7b6c` · `#a083ff`
- **typography**: `{"heading":"font-semibold text-gray-900","body":"text-gray-700","mono":"font-mono text-gray-600 text-sm","sizes":{"hero":"text-4xl md:text-5xl","h1":"text-3xl md:text-4xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body":"text-base","small":"text-...`
- **border**: `{"width":"border","color":"border-gray-200","radius":"rounded-md","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-sm","md":"shadow-md","lg":"shadow-lg","none":"shadow-none","hover":"hover:shadow-md","focus":"focus:shadow-sm","colored":{}}`
- **spacing**: `{"section":"py-12 md:py-16","container":"px-4 md:px-6","card":"p-4 md:p-6","gap":{"sm":"gap-2","md":"gap-4","lg":"gap-6"}}`
- **colors**: `{"background":{"primary":"bg-white","secondary":"bg-[#f7f6f3]","accent":["bg-blue-50","bg-red-50","bg-green-50","bg-yellow-50"]},"text":{"primary":"text-[#37352f]","secondary":"text-gray-600","muted":"text-gray-400"},"button":{"primary":"bg-[#2eaadc] text-whit...`

## 必须遵循（MUST / Do）
- 使用 Notion 标志性的米色背景 #f7f6f3
- 使用微妙的边框 border-gray-200
- 悬停效果使用浅灰背景 hover:bg-gray-100
- 保持清晰的文字层级
- 使用系统字体栈确保可读性
- 图标使用简洁的线性风格
- 卡片使用 group 类，hover 时左侧拖拽手柄 ⋮⋮ 从 opacity-0 变为 opacity-100（Drag Handle Illusion，Notion 标志性 UX 模式）
- 悬停背景仅从 #f7f6f3 变为 #efedea（Block Highlighting，极低信噪比反馈）
- active 状态仅加深背景色至 #e3e1db，禁止任何位移或缩放（Micro-click，文档工具的克制触感）
- 所有过渡 duration-150，保持效率工具的即时响应感
- 按钮使用透明底色 bg-transparent，hover:bg-[#efedea] active:bg-[#e3e1db]（Ultimate Restraint，无浮起无缩放）

## 风格红线（NEVER / Don't）
- 禁止使用大圆角 rounded-2xl 或更大
- 禁止使用渐变背景
- 禁止使用重阴影
- 禁止使用过于鲜艳的颜色
- 禁止过度装饰
- 禁止任何 translate 或 scale 动画（破坏文档工具的阅读稳定性）
- 禁止 hover 时出现边框变化或阴影跳变（信噪比过高，干扰用户专注内容）
- 禁止按钮使用 hover:-translate-y-* 上浮效果（Notion 是平铺文档，无漂浮感）
