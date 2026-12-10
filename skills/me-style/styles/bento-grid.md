# Bento Grid（便当盒布局）

- **Slug**: `bento-grid`
- **类型**: layout · **分类**: modern
- **关键词**: 网格、卡片、不规则、作品集、现代

## 定位与设计哲学
灵感源于日式便当盒的不规则网格布局，通过大小不一的卡片组合创造视觉层次，常用于作品集和产品展示。

> Irregular grid layout inspired by Japanese bento boxes, creating visual hierarchy through varied card sizes. Commonly used for portfolios and product showcases.

Bento Grid（便当盒布局）是一种源于日式便当盒分隔设计的现代布局风格。通过不同尺寸的卡片在网格中的组合排列，创造出既有秩序又富有变化的视觉效果。

核心理念：
- 模块化：每个区块独立但相互关联
- 层次感：通过尺寸差异突出重点内容
- 留白：适当间隙让布局呼吸
- 响应式：在不同屏幕上优雅适配
- Widget 把玩感：每张卡片如独立的 iOS 小组件

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#18181b`
- **Secondary**: `#fafafa`
- **Accent**: `#3b82f6` · `#8b5cf6` · `#ec4899` · `#f97316`
- **typography**: `{"heading":"font-semibold text-zinc-900 dark:text-zinc-100","body":"text-zinc-600 dark:text-zinc-400","mono":"font-mono","sizes":{"hero":"text-4xl md:text-5xl lg:text-6xl","h1":"text-3xl md:text-4xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body...`
- **border**: `{"width":"border","color":"border-zinc-100 dark:border-zinc-800","radius":"rounded-2xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-sm","md":"shadow-md","lg":"shadow-lg","none":"shadow-none","hover":"hover:shadow-md hover:-translate-y-0.5","focus":"focus:shadow-md focus:ring-2 focus:ring-blue-500/20","colored":{}}`
- **spacing**: `{"section":"py-12 md:py-16 lg:py-20","container":"px-4 md:px-6 lg:px-8","card":"p-4 md:p-6","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-8"}}`
- **colors**: `{"background":{"primary":"bg-white dark:bg-zinc-900","secondary":"bg-zinc-50 dark:bg-zinc-800","accent":["bg-gradient-to-br from-blue-500 to-purple-600","bg-gradient-to-br from-orange-400 to-pink-500","bg-gradient-to-br from-green-400 to-cyan-500"]},"text":{"p...`

## 必须遵循（MUST / Do）
- 使用 CSS Grid 布局 grid grid-cols-4
- 卡片跨越多行或多列 col-span-2, row-span-2
- 保持一致的间隙 gap-4 或 gap-6
- 使用圆角 rounded-xl 或 rounded-2xl
- 大卡片放置主要内容，小卡片放置次要信息
- 使用 aspect-ratio 保持卡片比例
- 悬停时平滑上浮 + 微放大 hover:-translate-y-1 hover:scale-[1.01]
- 悬停时阴影从紧凑变宽广（shadow-sm -> shadow-xl）
- 卡片内图标在 group-hover 时独立变色或 scale-110
- 使用类弹簧缓动 ease-out，duration-200 到 300

## 风格红线（NEVER / Don't）
- 禁止所有卡片大小相同（失去 Bento 特色）
- 禁止间隙不一致
- 禁止卡片过于拥挤无留白
- 禁止忽略响应式适配
- 禁止在卡片内堆砌过多内容
- 禁止使用直角（需要圆角）
