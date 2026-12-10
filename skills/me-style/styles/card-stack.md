# Card Stack（卡片堆叠布局）

- **Slug**: `card-stack`
- **类型**: layout · **分类**: expressive
- **关键词**: 卡片、堆叠、立体、层叠、轮播、3D

## 定位与设计哲学
卡片前后重叠的立体布局，通过 Z 轴层叠和偏移创造深度感，适合轮播、步骤展示、卡组选择。

> 3D layout with overlapping cards, creating depth through Z-axis stacking and offsets. Ideal for carousels, step-by-step displays, and card deck selection.

Card Stack（卡片堆叠布局）是一种利用 Z 轴创造深度感的布局方式，多张卡片前后重叠，形成视觉层次。

核心理念：
- 深度感知：通过层叠暗示更多内容
- 焦点引导：最前面的卡片获得最多关注
- 交互预期：暗示可以翻阅或切换
- 空间节省：在有限空间展示多个选项
- 洗牌动感：hover 时牌堆像手持扑克般散开

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#1a1a2e`
- **Secondary**: `#f0f0f5`
- **Accent**: `#6c5ce7` · `#00cec9` · `#fd79a8` · `#ffeaa7`
- **typography**: `{"heading":"font-bold tracking-tight","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-3xl md:text-4xl lg:text-5xl","h1":"text-2xl md:text-3xl","h2":"text-xl md:text-2xl","h3":"text-lg md:text-xl","body":"text-sm md:text-base","small":"text-xs md:te...`
- **border**: `{"width":"border","color":"border-zinc-200","radius":"rounded-2xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-md","md":"shadow-xl","lg":"shadow-2xl","none":"shadow-none","hover":"hover:shadow-2xl","focus":"focus:shadow-xl","colored":{}}`
- **spacing**: `{"section":"py-16 md:py-20 lg:py-24","container":"px-4 md:px-8","card":"p-6 md:p-8","gap":{"sm":"gap-2 md:gap-3","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-8"}}`
- **colors**: `{"background":{"primary":"bg-gradient-to-br from-slate-900 to-slate-800","secondary":"bg-white","accent":["bg-[#6c5ce7]","bg-[#00cec9]","bg-[#fd79a8]","bg-[#ffeaa7]"]},"text":{"primary":"text-zinc-900","secondary":"text-zinc-600","muted":"text-zinc-400"},"butt...`

## 必须遵循（MUST / Do）
- 使用 transform 和 z-index 创建层叠效果
- 后方卡片缩小和偏移 scale-95 translate-y-4
- 添加渐进的透明度 opacity-80, opacity-60
- 支持拖拽或点击切换卡片
- 添加流畅的过渡动画 transition-all duration-[400ms]
- 限制可见卡片数量（通常 3-5 张）
- 提供视觉提示说明可以交互
- group-hover 时底层卡片向两侧散开（不同 rotate 和 translate-x）
- 顶层卡片 hover 时显著上浮 + shadow-2xl，模拟揭牌感

## 风格红线（NEVER / Don't）
- 禁止堆叠过多卡片导致混乱
- 禁止卡片完全重叠看不出层次
- 禁止忽略交互反馈
- 禁止动画过于复杂影响性能
- 禁止在移动端使用过于复杂的手势
- 禁止底层卡片在 hover 时静止不动（缺乏景深感）
