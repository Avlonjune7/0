# Pop Art（波普艺术）

- **Slug**: `pop-art`
- **类型**: visual · **分类**: expressive
- **关键词**: 波普艺术、半调网点、大胆色彩、流行文化、漫画风格、沃霍尔

## 定位与设计哲学
大胆鲜明的波普艺术风格，灵感来自 Andy Warhol 和 Roy Lichtenstein。粗黑轮廓、半色调网点、漫画式对话泡泡、高饱和度色块。适合创意品牌、潮流文化、艺术展示。

> Bold and vivid Pop Art style inspired by Andy Warhol and Roy Lichtenstein. Thick black outlines, halftone Ben-Day dots, comic-style speech bubbles, and highly saturated color blocks. Ideal for creative brands, pop culture, and art showcases.

Pop Art 风格来源于 20 世纪 60 年代的波普艺术运动，以 Andy Warhol 和 Roy Lichtenstein 为代表，通过大胆色块、粗黑轮廓和半色调网点创造视觉冲击。

核心理念：
- 粗黑轮廓：所有元素使用粗黑边框强调形状
- 高饱和色块：使用黄、粉、蓝等纯色平涂填充
- 半色调网点：Ben-Day dots 是波普艺术的标志性纹理
- 漫画风格：对话泡泡、动作线条等漫画元素融入界面

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#ffdd00`
- **Secondary**: `#ff69b4`
- **Accent**: `#00bfff` · `#000000` · `#ffffff` · `#a486ff`
- **typography**: `{"heading":"font-black uppercase","body":"font-bold","mono":"font-mono","sizes":{"hero":"text-5xl md:text-7xl lg:text-9xl","h1":"text-4xl md:text-6xl","h2":"text-3xl md:text-4xl","h3":"text-2xl md:text-3xl","body":"text-sm md:text-base","small":"text-xs"}}`
- **border**: `{"width":"border-4","color":"border-black","radius":"rounded-lg","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[2px_2px_0_#000]","md":"shadow-[4px_4px_0_#000]","lg":"shadow-[6px_6px_0_#000]","none":"shadow-none","hover":"shadow-[6px_6px_0_#000]","focus":"shadow-[4px_4px_0_#ff69b4]","colored":{"yellow":"shadow-[4px_4px_0_#ffdd00]","pink":"shadow-[4px_4px_0...`
- **spacing**: `{"section":"py-16 md:py-24","container":"px-4 md:px-8","card":"p-6","gap":{"sm":"gap-4","md":"gap-6","lg":"gap-8"}}`
- **colors**: `{"background":{"primary":"bg-white","secondary":"bg-[#ffdd00]","accent":["bg-[#ff69b4]","bg-[#00bfff]","bg-black"]},"text":{"primary":"text-black","secondary":"text-gray-800","muted":"text-gray-500"},"button":{"primary":"bg-[#ffdd00] text-black border-4 border...`

## 必须遵循（MUST / Do）
- 背景使用高饱和纯色 bg-[#ffdd00] 或 bg-white
- 所有元素使用粗黑边框 border-4 border-black
- 使用 Ben-Day 半色调网点作为背景纹理
- 文字使用粗体 font-black uppercase
- 按钮和卡片使用硬阴影 shadow-[4px_4px_0_#000]
- 使用高对比度配色：黄 #ffdd00、粉 #ff69b4、蓝 #00bfff
- hover 状态增大阴影偏移 hover:shadow-[6px_6px_0_#000]
- Comic Pow!: `hover:scale-110 hover:-rotate-3` — exaggerated tilt + scale like a comic SFX panel bursting out of the frame
- Ben-Day Dynamics: use dual dot layers — base black dots deepen `opacity-10 → opacity-30`, and a second red dot layer `opacity-0 → opacity-20` appears offset by half a grid on hover
- Punchy Motion: `duration-100 ease-out` — rubber-stamp speed, snappy but not instantaneous
- Active Snap: `active:scale-95 active:rotate-2 active:translate-x-[4px] active:translate-y-[4px] active:shadow-[2px_2px_0_#000]` — inward press pushes shadow back toward zero

## 风格红线（NEVER / Don't）
- 禁止使用渐变色（必须是纯色平涂）
- 禁止使用低饱和度/灰色系颜色
- 禁止使用细线条 border（必须 border-2 以上）
- 禁止使用圆角过大 rounded-full（保持 rounded-none 或 rounded-lg）
- 禁止使用极简/无装饰的设计语言
- 禁止使用 `duration-200` 或更长的 hover/active 过渡（波普艺术要求 `duration-100 ease-out` 的冲击速度）
- 禁止 Ben-Day 纹理只用单层（必须双层叠加才有颜色变换的网点效果）
- 禁止 hover 只使用 `translate-y` 而不配合 `scale` 和 `rotate`（Comic Pow! 三者缺一不可）
