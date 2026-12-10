# Holographic（全息渐变）

- **Slug**: `holographic`
- **类型**: visual · **分类**: expressive
- **关键词**: holographic、iridescent、rainbow、prismatic、gradient、spectrum、foil、全息、虹彩、棱镜

## 定位与设计哲学
彩虹光谱虹彩渐变美学，模拟全息投影的棱镜折射与动态光效，营造超凡脱俗的虹彩体验。

> Rainbow spectrum iridescent gradient aesthetics simulating holographic prismatic refraction and dynamic light effects for an otherworldly iridescent experience.

Holographic（全息渐变）模拟全息箔片的棱镜之美——彩虹光谱渐变随视角变化而流转，营造超凡脱俗的虹彩体验。

核心理念：
- 棱镜折射：多色光谱渐变，3个以上色停
- 宇宙深空：深色背景让全息元素跃然而出
- 动态光效：渐变位移动画模拟全息箔片的角度变化
- 半透明层叠：玻璃质感卡片配合背景模糊

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#a855f7`
- **Secondary**: `#0a0a1f`
- **Accent**: `#ff0080` · `#ffd700` · `#00d4ff` · `#00ff88` · `#6366f1`
- **typography**: `{"heading":"font-sans font-bold","body":"font-sans text-sm","mono":"font-mono","sizes":{"hero":"text-5xl md:text-7xl lg:text-8xl","h1":"text-4xl md:text-6xl","h2":"text-2xl md:text-4xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"text-xs"...`
- **border**: `{"width":"border","color":"border-white/10","radius":"rounded-2xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_0_15px_rgba(147,51,234,0.2)]","md":"shadow-[0_0_25px_rgba(147,51,234,0.4)]","lg":"shadow-[0_0_50px_rgba(147,51,234,0.6)]","none":"shadow-none","hover":"shadow-[0_0_30px_rgba(147,51,234,0.4)]","focus":"shadow-[0_0_20px_rgba(147,51,234,0.4)]","c...`
- **spacing**: `{"section":"py-16 px-6 md:px-8","container":"px-4 md:px-8","card":"p-6","gap":{"sm":"gap-4","md":"gap-6","lg":"gap-8"}}`
- **colors**: `{"background":{"primary":"bg-[#0a0a1f]","secondary":"bg-[#1a0b2e]","accent":["bg-purple-500/10","bg-pink-500/10","bg-cyan-500/10"]},"text":{"primary":"text-white","secondary":"text-white/70","muted":"text-white/40"},"button":{"primary":"bg-gradient-to-r from-[...`

## 必须遵循（MUST / Do）
- Use multi-color gradient backgrounds (linear-gradient with 3+ color stops)
- Apply background-size animation for moving gradient effects
- Use semi-transparent cards over dark cosmic backgrounds
- Add prismatic box-shadow with multiple colored glows
- Include holographic sticker badges with full spectrum gradients
- Use dark purple/navy backgrounds (#0a0a1f, #1a0b2e) to make holographic elements pop
- Spectrum Shift: use bg-[length:200%_auto] on gradient buttons + hover:bg-right for lateral color flow (simulates angle-dependent holographic foil)
- Prismatic Glow: buttons hover to multi-color shadow hover:shadow-[0_0_40px_rgba(0,212,255,0.6),0_0_20px_rgba(255,0,128,0.4)]
- Buttons must have active:scale-95 + focus:ring-2 focus:ring-purple-400 focus:ring-offset-2 focus:ring-offset-[#0a0a1f]
- Card gradient text uses bg-[length:200%_auto] + group-hover:bg-right for synchronized color shift

## 风格红线（NEVER / Don't）
- Don't use flat solid colors without gradient
- Don't use light/white backgrounds (kills the holographic effect)
- Don't use muted or desaturated colors
- Don't use sharp corners without any glow
- Don't use more than 2 non-gradient elements in a row
- Don't omit active:scale-95 from buttons (no tactile confirmation)
- Don't use focus:ring without focus:ring-offset-[#0a0a1f] (ring invisible on dark cosmic background)
