# Mecha（机甲风）

- **Slug**: `mecha`
- **类型**: visual · **分类**: expressive
- **关键词**: 机甲、高达、军事、钢铁、机械、工业

## 定位与设计哲学
灵感源自高达/EVA等机甲动画的设计风格，科技面板、警告标识、机械质感，军绿和深蓝底色搭配警告黄和危险红，充满工业力量感。

> Design style inspired by mecha anime like Gundam/EVA -- tech panels, warning signs, mechanical textures, military green and navy blue base with warning yellow and danger red, brimming with industrial power.

Mecha（机甲风）是源自日本机甲动画（高达、EVA等）的设计美学，融合军事工业风和科幻面板界面。

核心理念：
- 装甲面板：模拟机甲外壳的分块面板设计
- 警告系统：黄色警告和红色危险的信号系统
- 军事工业：军绿、深蓝海军色的工业配色
- 技术标注：等宽字体的技术参数和编号标识

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#1a2744`
- **Secondary**: `#4a5c3a`
- **Accent**: `#fbbf24` · `#ef4444` · `#56ed40` · `#069006`
- **typography**: `{"heading":"font-mono font-bold uppercase tracking-widest","body":"font-mono","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-4xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base"...`
- **border**: `{"width":"border-2","color":"border-[#4a5c3a]","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[2px_2px_0px_rgba(251,191,36,0.3)]","md":"shadow-[4px_4px_0px_rgba(251,191,36,0.3)]","lg":"shadow-[6px_6px_0px_rgba(251,191,36,0.4)]","none":"shadow-none","hover":"hover:shadow-[6px_6px_0px_rgba(251,191,36,0.5)]","focus":"focus:shadow-[0_0_8px_rg...`
- **spacing**: `{"section":"py-12 md:py-20 lg:py-28","container":"px-4 md:px-8 lg:px-12","card":"p-5 md:p-8","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#1a2744]","secondary":"bg-[#4a5c3a]","accent":["bg-[#fbbf24]","bg-[#ef4444]"]},"text":{"primary":"text-[#fbbf24]","secondary":"text-[#4a5c3a]","muted":"text-[#4a5c3a]/70"},"button":{"primary":"bg-[#fbbf24] text-[#1a2744] border-2 ...`

## 必须遵循（MUST / Do）
- 使用军绿、深蓝海军色为底色
- 添加警告黄和危险红的强调色
- 使用等宽字体和大写字母
- 设计直角无圆角的面板元素
- 添加技术标注和编号装饰
- 使用硬边阴影和边框线条

## 风格红线（NEVER / Don't）
- 禁止使用柔和的圆角设计
- 禁止使用柔和的粉色或浅色调
- 禁止使用花哨的渐变或毛玻璃效果
- 禁止使用手写体或花体字
