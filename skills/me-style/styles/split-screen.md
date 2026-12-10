# Split Screen（分屏布局）

- **Slug**: `split-screen`
- **类型**: layout · **分类**: modern
- **关键词**: 分屏、对比、左右布局、对称、品牌、展示

## 定位与设计哲学
左右对称或不对称的分屏布局，通过对比和平衡创造视觉张力，常用于产品展示、品牌故事、比较页面。

> Symmetric or asymmetric split-screen layout creating visual tension through contrast and balance. Commonly used for product showcases, brand stories, and comparison pages.

Split Screen（分屏布局）是一种将视口分为两个或多个区域的布局方式，通过对比创造视觉张力和叙事效果。

核心理念：
- 对比强调：通过左右对比突出差异或联系
- 视觉平衡：即使不对称也保持视觉重量平衡
- 叙事引导：引导用户视线在两侧之间流动
- 空间利用：充分利用宽屏显示器的优势

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#0f0f0f`
- **Secondary**: `#ffffff`
- **Accent**: `#ff4757` · `#2ed573` · `#1e90ff` · `#ffa502`
- **typography**: `{"heading":"font-bold tracking-tight","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-7xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-4xl","h3":"text-xl md:text-2xl","body":"text-base md:text-lg","small":"text-sm"}}`
- **border**: `{"width":"border-0","color":"border-zinc-300","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-none","lg":"shadow-none","none":"shadow-none","hover":"shadow-none","focus":"shadow-none","colored":{}}`
- **spacing**: `{"section":"py-0","container":"px-8 md:px-12 lg:px-16","card":"p-8 lg:p-16","gap":{"sm":"gap-2 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-8"}}`
- **colors**: `{"background":{"primary":"bg-black","secondary":"bg-white","accent":["bg-[#ff4757]","bg-[#2ed573]","bg-[#1e90ff]","bg-[#ffa502]"]},"text":{"primary":"text-white","secondary":"text-zinc-900","muted":"text-zinc-500"},"button":{"primary":"bg-black text-white","se...`

## 必须遵循（MUST / Do）
- 使用 CSS Grid 或 Flexbox 实现分屏 grid grid-cols-2
- 大屏幕保持分屏，小屏幕堆叠 lg:grid-cols-2 grid-cols-1
- 使用对比色或互补内容
- 一侧视觉元素，一侧文字内容
- 保持两侧视觉重量平衡
- 添加过渡动画增强体验
- 考虑分屏滚动锁定效果

## 风格红线（NEVER / Don't）
- 禁止两侧内容完全相同（无意义分屏）
- 禁止移动端仍保持分屏（太窄）
- 禁止两侧视觉重量严重失衡
- 禁止忽略内容阅读顺序
- 禁止分割线过于突兀
