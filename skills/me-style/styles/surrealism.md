# Surrealism（超现实主义风）

- **Slug**: `surrealism`
- **类型**: visual · **分类**: expressive
- **关键词**: 超现实、梦境、潜意识、达利、马格里特、奇幻

## 定位与设计哲学
灵感源自Dali等超现实主义大师，梦境般的场景构成、不合逻辑的空间关系、融化变形的形态和意想不到的色彩组合，营造神秘而引人入胜的视觉体验。

> Inspired by surrealist masters like Dali -- dreamlike scene compositions, illogical spatial relationships, melting and morphing forms, and unexpected color combinations create a mysterious and captivating visual experience.

Surrealism（超现实主义）是20世纪初的艺术运动，致力于释放潜意识的创造力，打破理性与非理性的界限。

核心理念：
- 梦境逻辑：超越现实的视觉叙事
- 意外并置：不相关元素的奇妙组合
- 变形流动：融化、扭曲的形态
- 潜意识探索：深层心理的视觉表达

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#1a1a3e`
- **Secondary**: `#f0ece4`
- **Accent**: `#d4a574` · `#c38d94` · `#4a3f6b` · `#90ba6d`
- **typography**: `{"heading":"font-serif italic","body":"font-serif","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-4xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"text-xs md:text-s...`
- **border**: `{"width":"border","color":"border-[#d4a574]/30","radius":"rounded-2xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-md","md":"shadow-lg","lg":"shadow-xl","none":"shadow-none","hover":"hover:shadow-[0_12px_40px_rgba(26,26,62,0.2)]","focus":"focus:shadow-[0_0_16px_rgba(195,141,148,0.3)]","colored":{"midnight":"shadow-[0_8px_30px_rgba(26,26,62,0.3)]","rose":"shad...`
- **spacing**: `{"section":"py-12 md:py-20 lg:py-28","container":"px-4 md:px-8 lg:px-12","card":"p-5 md:p-8","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#f0ece4]","secondary":"bg-[#1a1a3e]","accent":["bg-[#d4a574]","bg-[#c38d94]","bg-[#4a3f6b]"]},"text":{"primary":"text-[#1a1a3e]","secondary":"text-[#d4a574]","muted":"text-[#1a1a3e]/60"},"button":{"primary":"bg-gradient-to-r from-...`

## 必须遵循（MUST / Do）
- 使用午夜蓝和沙漠金的配色
- 创造梦境般的柔和渐变
- 使用意想不到的元素组合
- 添加柔和的阴影营造深度
- 使用衬线字体和斜体
- 保持神秘而优雅的氛围
- Dream-like Distortion: hover applies subtle geometric reality-bending `hover:skew-x-2 hover:-rotate-1` — as if the element is being pulled through a dream portal
- Timeless Easing: all transitions use `duration-700 ease-in-out` or `duration-1000 ease-in-out` — surrealist time is elastic, never hurried
- Abyssal Glow: hover shadow uses large diffuse rose/gold `hover:shadow-[0_0_50px_rgba(195,141,148,0.3)]` — light emerges from deep within, never black drop shadows
- Color Melting: blurred orb decorations expand on hover `group-hover:scale-150 transition-transform duration-[2000ms]` — colors slowly bleed and melt across the canvas

## 风格红线（NEVER / Don't）
- 禁止使用过于明亮的纯色
- 禁止使用严格对称的网格布局
- 禁止使用现代简约的无装饰设计
- 禁止使用刺眼的霓虹色彩
- 禁止使用 `hover:scale-105`（超现实主义使用 `skew` 和 `rotate` 扭曲现实，不是放大）
- 禁止使用黑色投影（Abyssal Glow 使用玫瑰/金色漫射光晕，黑色阴影会破坏梦境感）
- 禁止使用 `duration-200` 或更短的过渡（Timeless Easing 要求 `duration-700` 以上——梦境时间是弹性的）
- 禁止在卡片装饰光球上使用 `transition-none`（Color Melting 需要缓慢的 `duration-[2000ms]` 扩散）
