# Watercolor Art（水彩艺术风）

- **Slug**: `watercolor-art`
- **类型**: visual · **分类**: expressive
- **关键词**: 水彩、晕染、透明、纸张、艺术、笔触、留白

## 定位与设计哲学
真实水彩画美学，有机的晕染边缘、颜料池化效果、纸张纹理叠加和植物水彩装饰，营造如同手绘水彩画般的自然有机视觉体验。

> Authentic watercolor aesthetics with organic bleeding edges, pigment pooling effects, paper texture overlays, and botanical watercolor accents, creating a natural and organic visual experience reminiscent of hand-painted watercolors.

水彩艺术风格追求真实水彩画的自然有机美学，强调颜料在湿纸上的流动、渗透和池化效果。

核心理念：
- 有机边缘：使用 SVG feTurbulence + feDisplacementMap 模拟真实的水彩渗透边缘
- 颜料池化：颜色在边缘处浓缩变深，中心区域保持透明层叠
- 纸张纹理：温暖的手工纸底色带有微妙的纤维纹理
- 植物装饰：叶片和花朵形态的水彩点缀增添自然气息
- 湿染技法：色彩在湿润表面自然扩散、融合、产生意外之美

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#d4a0a0`
- **Secondary**: `#faf6f0`
- **Accent**: `#7bb8d4` · `#8cc5a8` · `#c3a0d4` · `#e8c87a`
- **typography**: `{"heading":"font-serif font-semibold tracking-wide","body":"font-serif","mono":"font-mono","sizes":{"hero":"text-5xl md:text-7xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","smal...`
- **border**: `{"width":"border","color":"border-[#d4a0a0]/15","radius":"rounded-2xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_2px_12px_rgba(212,160,160,0.08)]","md":"shadow-[0_4px_20px_rgba(212,160,160,0.12)]","lg":"shadow-[0_8px_32px_rgba(212,160,160,0.18)]","none":"shadow-none","hover":"hover:shadow-[0_8px_32px_rgba(212,160,160,0.18)]","focus":"focus:shadow-[0_0_0_...`
- **spacing**: `{"section":"py-16 md:py-24 lg:py-32","container":"px-6 md:px-12 lg:px-16","card":"p-6 md:p-8 lg:p-10","gap":{"sm":"gap-4 md:gap-5","md":"gap-6 md:gap-8","lg":"gap-8 md:gap-12"}}`
- **colors**: `{"background":{"primary":"bg-[#faf6f0]","secondary":"bg-[#f3ede4]","accent":["bg-[#d4a0a0]/15","bg-[#7bb8d4]/15","bg-[#8cc5a8]/15","bg-[#c3a0d4]/15"]},"text":{"primary":"text-[#5a3e3e]","secondary":"text-[#d4a0a0]","muted":"text-[#5a3e3e]/40"},"button":{"prima...`

## 必须遵循（MUST / Do）
- 使用超柔和的阴影和极低透明度（0.08-0.18）的边框
- 背景使用纸张纹理叠加（feTurbulence grain overlay）
- 按钮使用 radial-gradient 模拟颜料从中心向边缘池化
- 卡片使用有机边角 rounded-3xl 和极淡的边框
- 采用衬线字体（font-serif）配合宽松字距
- 大量留白，让水彩元素有呼吸空间
- 色彩始终保持透明感，避免实色填充

## 风格红线（NEVER / Don't）
- 禁止使用硬边偏移阴影（shadow-[Npx_Npx_0px]）
- 禁止使用粗边框（border-2 以上）
- 禁止使用纯黑背景或高饱和度霓虹色
- 禁止使用等宽字体（font-mono）
- 禁止使用大写文字（uppercase）
