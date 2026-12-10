# Magazine Grid（杂志网格布局）

- **Slug**: `magazine-grid`
- **类型**: layout · **分类**: modern
- **关键词**: 杂志、多栏、新闻、博客、内容、网格

## 定位与设计哲学
灵感来自印刷杂志的多栏网格布局，通过不同大小的内容块创造丰富的视觉层次，适合新闻、博客、内容聚合。

> Multi-column grid layout inspired by print magazines, creating rich visual hierarchy through varied content block sizes. Ideal for news, blogs, and content aggregation.

Magazine Grid（杂志网格布局）借鉴传统印刷杂志的排版智慧，通过多栏和混合尺寸内容块创造专业的编辑效果。

核心理念：
- 视觉层级：大图抓眼球，小块填充细节
- 扫描友好：读者可快速浏览找到感兴趣的内容
- 空间节奏：大小交替创造阅读节奏
- 专业感：传递权威性和可信度

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#1a1a1a`
- **Secondary**: `#fafafa`
- **Accent**: `#e63946` · `#2a9d8f` · `#e9c46a` · `#264653`
- **typography**: `{"heading":"font-bold tracking-tight","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-3xl md:text-4xl lg:text-5xl","h1":"text-2xl md:text-3xl lg:text-4xl","h2":"text-xl md:text-2xl","h3":"text-lg md:text-xl","body":"text-sm md:text-base","small":"t...`
- **border**: `{"width":"border","color":"border-zinc-200","radius":"rounded-lg","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-sm","md":"shadow-sm","lg":"shadow-md","none":"shadow-none","hover":"hover:shadow-md","focus":"focus:shadow-sm","colored":{}}`
- **spacing**: `{"section":"py-8 md:py-12 lg:py-16","container":"px-4 md:px-6 lg:px-8","card":"p-4 md:p-6","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-8"}}`
- **colors**: `{"background":{"primary":"bg-white","secondary":"bg-zinc-50","accent":["bg-[#e63946]","bg-[#2a9d8f]","bg-[#e9c46a]","bg-[#264653]"]},"text":{"primary":"text-zinc-900","secondary":"text-zinc-600","muted":"text-zinc-500"},"button":{"primary":"bg-[#e63946] text-w...`

## 必须遵循（MUST / Do）
- 使用 CSS Grid 创建复杂网格 grid-template-areas
- 特色内容使用更大的网格区域 col-span-2 row-span-2
- 保持基线对齐和一致的间距
- 使用不同大小的内容块创造层次
- 移动端转为单列或简化网格
- 添加清晰的分类标签和时间戳
- 考虑广告位的预留空间
- 所有文章卡片使用 group 类触发子元素联动
- 图片默认 grayscale-[20%]，group-hover:grayscale-0 group-hover:scale-105（Color Awakening，瞬间全彩抓眼球）
- 分类标签后加装饰线：w-4 h-px group-hover:w-12 transition-all duration-300 ease-out（Editorial Stretch，排版骨架延伸）
- 标题 group-hover:text-red-600 transition-colors duration-200 ease-out（Crisp Typographic Shift，干脆切色）

## 风格红线（NEVER / Don't）
- 禁止所有内容块大小相同
- 禁止忽略移动端布局适配
- 禁止内容过于拥挤无留白
- 禁止分类标签不一致
- 禁止忽略图片裁切比例
- 禁止对正文段落施加任何位移动画（阅读稳定性优先）
- 禁止标题 hover 使用发光或阴影效果（应直接切换颜色，干脆利落）
