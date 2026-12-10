# VHS Aesthetic（VHS美学）

- **Slug**: `vhs-aesthetic`
- **类型**: visual · **分类**: retro
- **关键词**: vhs、retro、glitch、scanlines、nostalgia、80s、cassette、analog

## 定位与设计哲学
80-90年代VHS录像带视觉美学，色彩失真、扫描线噪点与信号故障效果。适合怀旧、复古科技、创意影像项目。

> 80-90s VHS tape visual aesthetics with color distortion, scanline noise, and signal glitch effects. Ideal for nostalgia, retro tech, and creative video projects.

VHS Aesthetic 再现了80-90年代VHS磁带的模拟温暖感与美丽缺陷。

核心理念：
- 扫描线叠加：所有内容区域使用 repeating-linear-gradient 水平扫描线
- RGB色差：文字使用品红和青色偏移的 text-shadow 模拟色彩分离
- 噪点纹理：低透明度的噪点/颗粒叠加层
- 信号故障：hover 时出现水平位移的 tracking 干扰效果
- VHS标记：REC指示灯、时间戳、计数器等录像带UI元素
- 单色字体：所有文字使用 monospace 字体，大写优先
- 极暗背景：黑色或深紫色背景最大化霓虹对比度

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#ff00ff`
- **Secondary**: `#000000`
- **Accent**: `#00ffff` · `#ffff00` · `#00ff00` · `#1a0a2e`
- **typography**: `{"heading":"font-mono font-bold uppercase tracking-wider","body":"font-mono text-sm","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body":"text-sm md:tex...`
- **border**: `{"width":"border","color":"border-[#ff00ff]/20","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_0_10px_rgba(255,0,255,0.2)]","md":"shadow-[0_0_20px_rgba(255,0,255,0.4)]","lg":"shadow-[0_0_40px_rgba(255,0,255,0.6)]","none":"shadow-none","hover":"shadow-[0_0_20px_rgba(255,0,255,0.3)]","focus":"shadow-[0_0_15px_rgba(0,255,255,0.4)]","colore...`
- **spacing**: `{"section":"py-16 md:py-24","container":"px-6 md:px-8","card":"p-6","gap":{"sm":"gap-4","md":"gap-6","lg":"gap-8"}}`
- **colors**: `{"background":{"primary":"bg-black","secondary":"bg-[#1a0a2e]","accent":["bg-[#ff00ff]/10","bg-[#00ffff]/10","bg-[#ffff00]/10"]},"text":{"primary":"text-white","secondary":"text-[#00ffff]","muted":"text-white/40"},"button":{"primary":"bg-[#ff00ff]/20 text-[#ff...`

## 必须遵循（MUST / Do）
- Apply horizontal scanline overlay on all content areas
- Use RGB color separation on text (magenta + cyan offset shadows)
- Add noise/grain texture overlay with low opacity
- Include VHS-style timestamps and REC indicators
- Use monospace fonts throughout
- Keep backgrounds dark (black or deep purple #1a0a2e)
- Add tracking distortion effects on hover
- Use uppercase text with wide letter-spacing for labels

## 风格红线（NEVER / Don't）
- Don't use clean, crisp typography
- Don't use light backgrounds
- Don't use modern sans-serif fonts
- Don't use smooth gradients
- Don't use rounded corners larger than 2px
- Don't use subtle, refined effects
