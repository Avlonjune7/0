# Generative Art（生成艺术）

- **Slug**: `generative-art`
- **类型**: visual · **分类**: expressive
- **关键词**: generative、algorithmic、procedural、noise、particles、fractal、code art、creative coding、生成艺术、算法、程序化

## 定位与设计哲学
算法驱动的程序化视觉美学，以数学函数、噪声纹理和参数化图形创造独特动态界面。适合创意编程、数据可视化、艺术项目。

> Algorithm-driven procedural visual aesthetics using mathematical functions, noise textures, and parametric graphics to create unique dynamic interfaces. Ideal for creative coding, data visualization, and art projects.

Generative Art 风格源自创意编码与算法美学，每一个视觉元素都由数学函数和程序化规则生成。

核心理念：
- 算法驱动：颜色、形状、纹理都通过数学函数生成而非手工绘制
- 参数化设计：通过 seed 值、迭代次数等参数控制输出
- 有序中的混沌：Perlin noise、分形、粒子系统创造自然与数学的交汇
- 代码即艺术：等宽字体、参数标签暗示底层的代码本质
- 暗色画布：近黑背景让算法生成的色彩更加醒目

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#7c3aed`
- **Secondary**: `#0a0a0a`
- **Accent**: `#3b82f6` · `#14b8a6` · `#f43f5e` · `#f59e0b`
- **typography**: `{"heading":"font-mono font-bold","body":"font-mono text-sm","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-7xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-3xl","h3":"text-lg md:text-xl","body":"text-sm md:text-base","small":"text-xs"}...`
- **border**: `{"width":"border","color":"border-neutral-800","radius":"rounded-xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_0_10px_rgba(124,58,237,0.15)]","md":"shadow-[0_0_20px_rgba(124,58,237,0.25)]","lg":"shadow-[0_0_40px_rgba(124,58,237,0.4)]","none":"shadow-none","hover":"shadow-[0_0_25px_rgba(124,58,237,0.3)]","focus":"shadow-[0_0_15px_rgba(124,58,237,0.3)]",...`
- **spacing**: `{"section":"py-16 md:py-24","container":"px-6 md:px-8","card":"p-6","gap":{"sm":"gap-3","md":"gap-6","lg":"gap-8"}}`
- **colors**: `{"background":{"primary":"bg-[#0a0a0a]","secondary":"bg-neutral-900","accent":["bg-violet-500/10","bg-blue-500/10","bg-teal-500/10"]},"text":{"primary":"text-white","secondary":"text-neutral-400","muted":"text-neutral-600"},"button":{"primary":"bg-violet-600 t...`

## 必须遵循（MUST / Do）
- 背景使用近黑色 bg-[#0a0a0a] 或 bg-neutral-950
- 使用 HSL 旋转生成算法色板，以紫色 #7c3aed 为基准
- 所有文字使用 font-mono 等宽字体
- 用 SVG 几何图案（圆、线、曲线网格）作为装饰背景
- 展示参数元素：seed 值、坐标、迭代次数等
- 使用数学缓动函数驱动动画
- 卡片使用 bg-neutral-900/80 backdrop-blur 的暗色玻璃效果
- 交互元素使用紫色发光 shadow-[0_0_20px_rgba(124,58,237,0.4)]
- 交互反馈保持线性精确（ease-linear + duration-200）

## 风格红线（NEVER / Don't）
- 禁止使用图片或光栅位图
- 禁止使用传统 UI 模式（除非加入算法化改造）
- 禁止使用静态、毫无生气的布局
- 禁止使用超过 5 种颜色而没有算法依据
- 禁止使用非程序化派生的装饰元素
- 禁止使用浅色/白色背景
- 禁止使用 serif 或 sans 字体（必须用 monospace）
- 禁止使用 spring、bounce 等拟物弹性动效
