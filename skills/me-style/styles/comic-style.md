# Comic Style（漫画风格）

- **Slug**: `comic-style`
- **类型**: visual · **分类**: expressive
- **关键词**: 漫画、manga、网点、对话气泡、分镜、动作线、墨线

## 定位与设计哲学
灵感源自漫画书和日式漫画的设计风格，浓重的墨线边框、网点填充、对话气泡、动作线和分镜面板布局，充满故事感和视觉冲击力。

> A design style inspired by comic books and manga, featuring heavy ink-line borders, halftone fills, speech bubbles, action lines, and panel layouts, full of narrative and visual impact.

Comic Style 是一种源自漫画书和日式漫画的设计风格，通过浓重的墨线边框、半调网点、对话气泡和动态线条，将界面变成生动的漫画面板。

核心理念：
- 墨线感：使用粗重的黑色边框勾勒元素轮廓
- 网点效果：使用 halftone dots 模拟漫画印刷质感
- 动态感：通过速度线和动作线表达能量与运动
- 叙事性：每个区块都像漫画的一帧，讲述故事
- 情绪爆发：交互要像 POW! BAM! 一样夸张有力

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#1a1a1a`
- **Secondary**: `#ffffff`
- **Accent**: `#ff3333` · `#ffcc00` · `#3366ff` · `#33cc33`
- **typography**: `{"heading":"font-black uppercase tracking-wide","body":"font-sans font-bold","mono":"font-mono","sizes":{"hero":"text-5xl md:text-7xl lg:text-8xl","h1":"text-4xl md:text-5xl","h2":"text-2xl md:text-4xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base",...`
- **border**: `{"width":"border-4","color":"border-[#1a1a1a]","radius":"rounded-lg","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[3px_3px_0px_0px_rgba(26,26,26,1)] md:shadow-[4px_4px_0px_0px_rgba(26,26,26,1)]","md":"shadow-[4px_4px_0px_0px_rgba(26,26,26,1)] md:shadow-[6px_6px_0px_0px_rgba(26,26,26,1)]","lg":"shadow-[6px_6px_0px_0px_rgba(26,26,26,1)] md:shadow-[10px_10px_0p...`
- **spacing**: `{"section":"py-10 md:py-20 lg:py-28","container":"px-4 md:px-8 lg:px-12","card":"p-4 md:p-6","gap":{"sm":"gap-2 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-8"}}`
- **colors**: `{"background":{"primary":"bg-[#fffef0]","secondary":"bg-[#1a1a1a]","accent":["bg-[#ef4444]","bg-[#3b82f6]","bg-[#facc15]","bg-[#22c55e]"]},"text":{"primary":"text-[#1a1a1a]","secondary":"text-white","muted":"text-[#4a4a4a]"},"button":{"primary":"bg-[#ef4444] t...`

## 必须遵循（MUST / Do）
- 使用粗黑色边框 border-4 border-black 模拟墨线
- 使用硬边阴影 shadow-[4px_4px_0_#000] 模拟印刷偏移
- 使用对话气泡形状展示信息
- 使用半调网点作为背景纹理
- 文字使用大写粗体 uppercase font-black
- 按钮使用夸张的悬停效果
- hover 时 scale-110 + rotate(-3deg)，像漫画音效气泡弹出
- group-hover 时隐藏的 NEW! 标签从 scale-0 弹出 scale-100
- active 时阴影瞬间归零，制造墨水压迫感
- hover 时背景网点（radial-gradient）浮现（group-hover:opacity-20）

## 风格红线（NEVER / Don't）
- 禁止使用过细的边框 border
- 禁止使用渐变作为主要视觉效果
- 禁止使用过于正式的排版
- 禁止缺少动态感和能量感
- 禁止使用圆角（rounded-lg, rounded-xl），对话气泡除外
- 禁止使用过长的 duration（最长 duration-100）
