# Arcade CRT（街机CRT）

- **Slug**: `arcade-crt`
- **类型**: visual · **分类**: retro
- **关键词**: CRT、扫描线、复古游戏、街机、像素、霓虹、色差

## 定位与设计哲学
80-90年代街机显示器美学，包含扫描线、屏幕曲率、霓虹辉光和RGB色差效果。适合游戏、复古科技、创意项目。

> 80-90s arcade monitor aesthetics featuring scanlines, screen curvature, neon glow, and RGB chromatic aberration effects. Ideal for gaming, retro tech, and creative projects.

Arcade CRT 风格再现了80-90年代街机CRT显示器的怀旧辉光。

核心理念：
- 扫描线叠加：所有内容区域使用 repeating-linear-gradient 扫描线效果
- 霓虹辉光：关键元素使用 text-shadow/box-shadow 发光效果
- 像素字体：所有文字使用 monospace 字体
- 极暗背景：近乎纯黑的背景最大化霓虹对比度
- RGB色差：标题使用品红和青色偏移的 text-shadow
- 高饱和度：仅使用高饱和度霓虹色

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#39ff14`
- **Secondary**: `#050505`
- **Accent**: `#ff00ff` · `#00ffff` · `#ff2a2a` · `#FFFF00` · `#ff8533`
- **typography**: `{"heading":"font-mono font-bold uppercase tracking-[0.15em]","body":"font-mono text-sm","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body":"text-sm md:...`
- **border**: `{"width":"border-2","color":"border-[#39ff14]/40","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_0_10px_rgba(57,255,20,0.3)]","md":"shadow-[0_0_20px_rgba(57,255,20,0.5)]","lg":"shadow-[0_0_40px_rgba(57,255,20,0.8)]","none":"shadow-none","hover":"shadow-[0_0_30px_rgba(57,255,20,0.6)]","focus":"shadow-[0_0_15px_rgba(57,255,20,0.5)]","colore...`
- **spacing**: `{"section":"py-16 md:py-24","container":"px-4 md:px-8","card":"p-6","gap":{"sm":"gap-4","md":"gap-6","lg":"gap-8"}}`
- **colors**: `{"background":{"primary":"bg-[#050505]","secondary":"bg-[#0a0a0a]","accent":["bg-[#39ff14]/10","bg-[#ff00ff]/10","bg-[#00ffff]/10"]},"text":{"primary":"text-[#39ff14]","secondary":"text-[#00ffff]","muted":"text-[#39ff14]/50"},"button":{"primary":"bg-[#39ff14] ...`

## 必须遵循（MUST / Do）
- Use scanline overlay on all content areas
- Apply neon glow (text-shadow/box-shadow) to key elements
- Use monospace/pixel fonts for all text
- Keep backgrounds near-black to maximize neon contrast
- Add RGB chromatic aberration on headlines
- Use high-saturation neon colors only

## 风格红线（NEVER / Don't）
- Don't use pastel or muted colors
- Don't use serif or sans-serif body fonts
- Don't use rounded corners larger than 4px
- Don't use subtle shadows - only neon glows
- Don't use gradients that aren't neon-to-dark
