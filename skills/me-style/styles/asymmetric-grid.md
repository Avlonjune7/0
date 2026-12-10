# Asymmetric Grid（非对称网格）

- **Slug**: `asymmetric-grid`
- **类型**: layout · **分类**: modern
- **关键词**: 非对称、网格、不规则、动态、张力、重叠、创意

## 定位与设计哲学
打破传统对称网格的布局方式，通过不规则的列宽、重叠元素和视觉张力创造动态有趣的页面结构，适合创意作品集、艺术展览和品牌展示。

> A layout approach that breaks traditional symmetric grids, creating dynamic and engaging page structures through irregular column widths, overlapping elements, and visual tension. Ideal for creative portfolios, art exhibitions, and brand showcases.

Asymmetric Grid 打破传统网格的均匀分布，通过不等宽列、元素重叠和留白对比创造视觉张力。

核心理念：
- 打破对称：故意使用不等宽的列和行
- 视觉张力：通过大小对比和位置偏移创造动感
- 留白即内容：大面积留白与密集区域形成对比
- 层次重叠：允许元素相互重叠产生深度感
- 空间突围：交互时元素从杂乱网格中"跳"到最前面

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#0f0f0f`
- **Secondary**: `#ffffff`
- **Accent**: `#ff3366` · `#00d4ff` · `#ffcc00` · `#b45700`
- **typography**: `{"heading":"font-bold tracking-tight","body":"font-sans","mono":"font-mono uppercase tracking-widest","sizes":{"hero":"text-7xl md:text-9xl","h1":"text-5xl md:text-7xl","h2":"text-3xl md:text-5xl","h3":"text-xl md:text-2xl","body":"text-base","small":"text-xs ...`
- **border**: `{"width":"border-2","color":"border-[#0f0f0f]","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-[4px_4px_0px_#0f0f0f]","lg":"shadow-[8px_8px_0px_#ff3366]","none":"shadow-none","hover":"hover:shadow-[4px_4px_0px_#ff3366]","focus":"focus:shadow-[4px_4px_0px_#00d4ff]","colored":{}}`
- **spacing**: `{"section":"py-16 md:py-24","container":"px-6 md:px-12","card":"p-6 md:p-10","gap":{"sm":"gap-2","md":"gap-4","lg":"gap-8"}}`
- **colors**: `{"background":{"primary":"bg-white","secondary":"bg-[#0f0f0f]","accent":["bg-[#ff3366]","bg-[#00d4ff]","bg-[#ffcc00]"]},"text":{"primary":"text-[#0f0f0f]","secondary":"text-white","muted":"text-gray-500"},"button":{"primary":"bg-[#0f0f0f] text-white","secondar...`

## 必须遵循（MUST / Do）
- 使用 CSS Grid 的 grid-template-columns 定义不等宽列
- 允许元素跨越多列多行 col-span-2 row-span-3
- 使用 -translate 和 z-index 创造重叠效果
- 保持足够的留白与密集区域对比
- 使用大小差异明显的字体层级
- 让图片和内容块突破网格边界
- 悬停时大幅提升 z-index 和 scale，让元素从网格中弹出
- 使用硬边阴影（shadow-[Xpx_Ypx_0px_color]）强化物理剥离感
- 卡片内部标题/标签以不同 delay 位移，创造视差错位

## 风格红线（NEVER / Don't）
- 禁止所有列宽完全相等
- 禁止元素整齐对齐毫无变化
- 禁止忽略移动端的响应式调整
- 禁止过度杂乱失去可读性
- 禁止所有元素大小相近
- 禁止使用过长的 duration（不超过 300ms）
