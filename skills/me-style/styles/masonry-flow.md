# Masonry Flow（瀑布流布局）

- **Slug**: `masonry-flow`
- **类型**: layout · **分类**: modern
- **关键词**: 瀑布流、Pinterest、不等高、图片墙、作品集、gallery

## 定位与设计哲学
Pinterest 风格的不等高卡片瀑布流布局，通过 CSS columns 或 masonry grid 实现自然流动的视觉效果，适合图片展示、作品集、社交媒体。

> Pinterest-style masonry layout with variable-height cards, achieved through CSS columns or masonry grid for a naturally flowing visual effect. Ideal for image galleries, portfolios, and social media.

Masonry Flow（瀑布流布局）是一种模仿砖墙砌筑方式的布局，卡片按列排列，高度不一，形成自然流动的视觉效果。

核心理念：
- 自然流动：内容高度由内容本身决定，无需强制等高
- 空间利用：最大化利用可视区域，减少留白浪费
- 视觉节奏：不规则高度创造有趣的视觉韵律
- 无限滚动：天然适合加载更多内容的交互模式

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#1a1a2e`
- **Secondary**: `#f5f5f5`
- **Accent**: `#e94560` · `#16c79a` · `#ffd460` · `#7579e7`
- **typography**: `{"heading":"font-semibold tracking-tight","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-3xl md:text-4xl lg:text-5xl","h1":"text-2xl md:text-3xl","h2":"text-xl md:text-2xl","h3":"text-lg md:text-xl","body":"text-sm md:text-base","small":"text-xs m...`
- **border**: `{"width":"border-0","color":"border-zinc-200","radius":"rounded-xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-sm","md":"shadow-md","lg":"shadow-lg","none":"shadow-none","hover":"hover:shadow-lg","focus":"focus:shadow-md","colored":{}}`
- **spacing**: `{"section":"py-8 md:py-12 lg:py-16","container":"px-4 md:px-6 lg:px-8","card":"p-4 md:p-5","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-8"}}`
- **colors**: `{"background":{"primary":"bg-zinc-50","secondary":"bg-white","accent":["bg-[#e94560]","bg-[#16c79a]","bg-[#ffd460]","bg-[#7579e7]"]},"text":{"primary":"text-zinc-900","secondary":"text-zinc-600","muted":"text-zinc-400"},"button":{"primary":"bg-zinc-900 text-wh...`

## 必须遵循（MUST / Do）
- 使用 CSS columns 实现简单瀑布流 columns-2 md:columns-3 lg:columns-4
- 或使用 CSS Grid masonry（需浏览器支持）grid-rows-[masonry]
- 卡片添加 break-inside-avoid 防止内容断裂
- 统一卡片宽度，高度自适应内容
- 保持列间距一致 gap-4 或 gap-6
- 添加加载动画和懒加载图片
- 响应式调整列数 columns-1 sm:columns-2 lg:columns-3
- 卡片使用 group 类，图片在 overflow-hidden 内 group-hover:scale-105 duration-700 ease-out（Confined Zoom，永不突破容器）
- 卡片悬浮：hover:-translate-y-1 hover:shadow-[0_15px_30px_rgba(0,0,0,0.08)]（Subtle Elevation，轻盈不打断瀑布流视觉连贯性）
- 操作按钮 translate-y-4 opacity-0 group-hover:translate-y-0 group-hover:opacity-100 transition-all duration-300（Overlay Reveal，遮罩抽屉浮现）
- filter 筛选按钮 duration-200 确保即时响应（Action Snappiness）

## 风格红线（NEVER / Don't）
- 禁止强制所有卡片等高（失去瀑布流特色）
- 禁止卡片宽度不一致
- 禁止间距不统一
- 禁止忽略图片加载状态
- 禁止在小屏幕使用过多列数
- 禁止图片放大突破 overflow-hidden 容器（Confined Zoom 必须保持边界）
- 禁止卡片使用生硬的深色边框作为 hover 反馈（用阴影和位移代替）
- 禁止 hover 位移超过 -translate-y-1（过大的浮起会打断瀑布流视觉连贯性）
