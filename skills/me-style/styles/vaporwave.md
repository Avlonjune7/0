# Neon Retro（霓虹复古）

- **Slug**: `vaporwave`
- **类型**: visual · **分类**: retro
- **关键词**: 蒸汽波、复古未来、霓虹、80年代、故障艺术、赛博、合成波、赛博朋克、vaporwave、synthwave、cyberpunk

## 定位与设计哲学
80-90年代复古未来主义美学，粉紫渐变、霓虹色彩、故障艺术效果。包含蒸汽波、合成波、赛博朋克三种变体。

> 80s-90s retro-futuristic aesthetics with pink-purple gradients, neon colors, and glitch art effects. Includes Vaporwave, Synthwave, and Cyberpunk variants.

Vaporwave（蒸汽波）是一种源于2010年代初的网络亚文化美学，融合了80-90年代的消费主义符号、日本文化元素和早期互联网美学。

核心理念：
- 怀旧感：对80-90年代商业美学的戏仿和致敬
- 超现实：希腊雕塑、棕榈树、日落等超现实元素组合
- 霓虹色彩：粉色、青色、紫色的渐变组合
- 故障美学：VHS 故障、扫描线、色差效果

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#ff71ce`
- **Secondary**: `#01cdfe`
- **Accent**: `#05ffa1` · `#b967ff` · `#fffb96` · `#47d9ff`
- **typography**: `{"heading":"font-bold tracking-wide","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-4xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"text-xs md:t...`
- **border**: `{"width":"border","color":"border-[#ff71ce]/50","radius":"rounded-xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_0_8px_rgba(255,113,206,0.4)] md:shadow-[0_0_12px_rgba(255,113,206,0.4)]","md":"shadow-[0_0_16px_rgba(255,113,206,0.5)] md:shadow-[0_0_24px_rgba(255,113,206,0.5)]","lg":"shadow-[0_0_24px_rgba(255,113,206,0.6)] md:shadow-[0_0_40px_rgba(255,113,2...`
- **spacing**: `{"section":"py-12 md:py-20 lg:py-28","container":"px-4 md:px-8 lg:px-12","card":"p-5 md:p-8","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#1a0a2e]","secondary":"bg-[#16082a]","accent":["bg-[#ff71ce]","bg-[#01cdfe]","bg-[#b967ff]","bg-[#05ffa1]"]},"text":{"primary":"text-[#ff71ce]","secondary":"text-[#01cdfe]","muted":"text-[#b967ff]/70"},"button":{"primary":"bg-grad...`

## 必须遵循（MUST / Do）
- 使用粉紫青渐变 bg-gradient-to-r from-pink-500 via-purple-500 to-cyan-500
- 添加霓虹发光效果 shadow-[0_0_20px_rgba(255,113,206,0.5)]
- 使用故障/扫描线效果作为装饰
- 融入日文文字或希腊雕塑元素
- 使用网格线背景营造复古感
- 字体使用粗体或像素风格
- hover 引入迷幻扭曲：轻微旋转、位移与渐变流动
- 点击使用错误弹窗式错位位移，营造旧系统 glitch 反馈
- 霓虹光晕强调粉+青双色散射，形成 Aesthetic 重影效果

## 风格红线（NEVER / Don't）
- 禁止使用单调的灰色配色
- 禁止使用过于现代简约的设计
- 禁止省略霓虹发光效果
- 禁止使用过于正式的字体
- 禁止仅用单色 glow，必须体现粉青双色发光重影
- 禁止所有交互都过快，hover 需保留漂浮式慢节奏
