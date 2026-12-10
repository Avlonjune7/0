# Modern Gradient（现代渐变风）

- **Slug**: `modern-gradient`
- **类型**: visual · **分类**: expressive
- **关键词**: 渐变、现代、活力、创业、数字、动态、科技感

## 定位与设计哲学
充满活力的现代渐变风格，多彩渐变背景、玻璃质感卡片、动态光影效果。适合创业公司、数字产品、活动页面。

> Vibrant modern gradient style with colorful gradient backgrounds, glass-textured cards, and dynamic lighting effects. Ideal for startups, digital products, and event pages.

Modern Gradient 风格通过丰富的渐变色彩和光影效果创造视觉冲击力和活力感。

核心理念：
- 视觉活力：渐变色彩带来动感和能量
- 深度层次：通过渐变和透明度创造深度
- 现代科技：传达创新和前沿的品牌形象
- 情感共鸣：色彩激发积极的情感反应

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#8b5cf6`
- **Secondary**: `#1e1b4b`
- **Accent**: `#06b6d4` · `#ec4899` · `#f59e0b` · `#8587ff`
- **typography**: `{"heading":"font-bold","body":"font-normal","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-7xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-4xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"text-xs"}}`
- **border**: `{"width":"border","color":"border-white/20","radius":"rounded-2xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-lg shadow-violet-500/20","md":"shadow-xl shadow-violet-500/25","lg":"shadow-2xl shadow-violet-500/30","none":"shadow-none","hover":"shadow-2xl shadow-violet-500/40","focus":"ring-2 ring-violet-500/50","colored":{"violet":"shadow-xl shadow-violet-...`
- **spacing**: `{"section":"py-20 md:py-32","container":"px-4 md:px-8","card":"p-6 md:p-8","gap":{"sm":"gap-4","md":"gap-6 md:gap-8","lg":"gap-8 md:gap-16"}}`
- **colors**: `{"background":{"primary":"bg-slate-950","secondary":"bg-slate-900","accent":["bg-gradient-to-r from-violet-500 to-fuchsia-500","bg-gradient-to-r from-cyan-500 to-blue-500"]},"text":{"primary":"text-white","secondary":"text-white/80","muted":"text-white/60"},"b...`

## 必须遵循（MUST / Do）
- 使用 bg-gradient-to-r from-violet-500 via-purple-500 to-fuchsia-500 等渐变
- 卡片使用 backdrop-blur-xl bg-white/10 的玻璃效果
- 按钮使用渐变 + hover 时渐变位移效果
- 深色背景 bg-slate-950 或 bg-[#1e1b4b]
- 文字使用 bg-gradient-to-r bg-clip-text text-transparent 渐变效果
- 使用 rounded-2xl 或 rounded-3xl 圆角
- 添加光晕效果 blur-3xl opacity-30 作为装饰

## 风格红线（NEVER / Don't）
- 禁止使用纯色背景（主要区域）
- 禁止使用单调的灰色调
- 禁止使用尖锐边角 rounded-none
- 禁止使用老式渐变（如垂直渐变的按钮）
- 禁止过度使用渐变导致视觉混乱
- 禁止在深色渐变上使用深色文字
