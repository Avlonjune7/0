# Synthwave（合成波）

- **Slug**: `synthwave`
- **类型**: visual · **分类**: retro
- **关键词**: 合成波、80年代、霓虹、复古未来、网格、日落

## 定位与设计哲学
80年代复古未来主义音乐美学，霓虹粉紫配色、网格地平线、日落渐变和复古科技感，充满怀旧的未来想象。

> 80s retro-futuristic music aesthetic with neon pink-purple palette, grid horizon, sunset gradients, and vintage tech feel -- brimming with nostalgic visions of the future.

Synthwave（合成波）是一种源于2000年代中期的电子音乐流派和视觉美学，致敬80年代的科幻电影、电子游戏和合成器音乐。

核心理念：
- 复古未来：对80年代未来想象的怀旧
- 霓虹美学：粉色、紫色、青色的霓虹灯效果
- 网格地平线：透视网格延伸至地平线
- 日落渐变：橙粉紫的日落天空

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#ff00ff`
- **Secondary**: `#00ffff`
- **Accent**: `#ff6ec7` · `#7b68ee` · `#ff1493` · `#f67d50`
- **typography**: `{"heading":"font-bold tracking-widest uppercase","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-4xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"...`
- **border**: `{"width":"border","color":"border-[#ff00ff]/50","radius":"rounded-lg","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_0_8px_rgba(255,0,255,0.4)] md:shadow-[0_0_12px_rgba(255,0,255,0.4)]","md":"shadow-[0_0_16px_rgba(255,0,255,0.5)] md:shadow-[0_0_24px_rgba(255,0,255,0.5)]","lg":"shadow-[0_0_24px_rgba(255,0,255,0.6)] md:shadow-[0_0_40px_rgba(255,0,255,0.6)]","n...`
- **spacing**: `{"section":"py-12 md:py-20 lg:py-28","container":"px-4 md:px-8 lg:px-12","card":"p-5 md:p-8","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#0a0a1a]","secondary":"bg-[#1a0a2e]","accent":["bg-[#ff00ff]","bg-[#00ffff]","bg-[#a020f0]","bg-[#ff1493]"]},"text":{"primary":"text-[#ff00ff]","secondary":"text-[#00ffff]","muted":"text-[#a020f0]/70"},"button":{"primary":"bg-grad...`

## 必须遵循（MUST / Do）
- 使用粉紫青霓虹配色
- 添加透视网格背景
- 使用日落渐变（橙→粉→紫）
- 添加霓虹发光效果
- 使用复古风格字体
- 添加太阳/山脉剪影元素
- Arcade Pulse: neon border and glow elements use `hover:animate-pulse` or flicker on hover — the arcade machine's CRT screen energizes when touched
- Multidimensional Neon: button uses simultaneous inset cyan + outer pink shadows `shadow-[0_0_15px_rgba(255,0,255,0.4),inset_0_0_10px_rgba(0,255,255,0.2)]` — two neon tubes glow from opposite directions, intensify together on hover
- Virtual Grid Shift: background pixel grid uses `group-hover:opacity-30 group-hover:scale-110 transition-all duration-500` — the virtual space expands as the player approaches
- Overvoltage Press: active state causes power surge `active:scale-90 active:bg-white active:text-black active:shadow-[0_0_50px_#ffffff]` — all neon goes white as the circuit overloads at the moment of contact

## 风格红线（NEVER / Don't）
- 禁止使用明亮的白色背景
- 禁止使用现代简约的设计
- 禁止省略霓虹发光效果
- 禁止使用过于正式的字体
- 禁止使用单向霓虹光（Multidimensional Neon 要求 inset + outer 双向同时发光）
- 禁止 Virtual Grid 在非 group-hover 时变化（网格只在玩家接近时才激活）
