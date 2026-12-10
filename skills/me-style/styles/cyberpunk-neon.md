# Cyberpunk Neon（赛博朋克霓虹）

- **Slug**: `cyberpunk-neon`
- **类型**: visual · **分类**: expressive
- **关键词**: 赛博朋克、霓虹、未来、发光、游戏、科技

## 定位与设计哲学
未来感十足的赛博朋克风格，霓虹发光效果、深色背景、高科技感的 UI 元素。适合游戏、科技产品、创意工作室。

> A futuristic cyberpunk style with neon glow effects, dark backgrounds, and high-tech UI elements. Ideal for games, tech products, and creative studios.

Cyberpunk Neon 风格来源于赛博朋克科幻美学，通过霓虹发光、深色背景和高对比度创造未来感。

核心理念：
- 霓虹发光：核心元素使用发光效果突出
- 深色主导：近乎纯黑的背景让霓虹更加醒目
- 高科技感：使用网格、扫描线等元素增加科技感
- 色彩冲击：青色、品红、黄色等高饱和度颜色

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#00ffff`
- **Secondary**: `#0a0a0f`
- **Accent**: `#ff00ff` · `#ffff00` · `#00ff00` · `#ff0506`
- **typography**: `{"heading":"font-bold","body":"font-mono","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"text-xs"}}`
- **border**: `{"width":"border","color":"border-cyan-400/30","radius":"rounded-lg","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_0_10px_rgba(0,255,255,0.3)]","md":"shadow-[0_0_15px_rgba(0,255,255,0.4)]","lg":"shadow-[0_0_25px_rgba(0,255,255,0.5)]","none":"shadow-none","hover":"shadow-[0_0_30px_rgba(0,255,255,0.6)]","focus":"shadow-[0_0_20px_rgba(0,255,255,0.5)]","colore...`
- **spacing**: `{"section":"py-16 md:py-24","container":"px-4 md:px-8","card":"p-6","gap":{"sm":"gap-4","md":"gap-6","lg":"gap-8"}}`
- **colors**: `{"background":{"primary":"bg-[#0a0a0f]","secondary":"bg-gray-950","accent":["bg-cyan-400","bg-fuchsia-500","bg-yellow-400"]},"text":{"primary":"text-white","secondary":"text-cyan-400","muted":"text-gray-400"},"button":{"primary":"bg-cyan-400 text-black","secon...`

## 必须遵循（MUST / Do）
- 背景使用深色 bg-[#0a0a0f] 或 bg-gray-950
- 使用 shadow-[0_0_20px_rgba(0,255,255,0.5)] 创造发光效果
- 文字发光 [text-shadow:0_0_10px_currentColor]
- 边框发光 border border-cyan-400 shadow-[0_0_10px_rgba(0,255,255,0.3)]
- 使用扫描线背景效果增加科技感
- 按钮悬停增强发光 hover:shadow-[0_0_30px_rgba(0,255,255,0.7)]
- 渐变文字 bg-gradient-to-r from-cyan-400 to-purple-500 bg-clip-text text-transparent

## 风格红线（NEVER / Don't）
- 禁止使用浅色/白色背景
- 禁止使用低饱和度颜色
- 禁止使用暖色调（除非作为警告/错误色）
- 禁止圆角过大 rounded-2xl, rounded-3xl
- 禁止使用柔和/温暖的设计语言
