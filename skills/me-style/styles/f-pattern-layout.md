# F-Pattern Layout（F型布局）

- **Slug**: `f-pattern-layout`
- **类型**: layout · **分类**: modern
- **关键词**: F型、眼动、内容优先、扫描、阅读、博客、新闻

## 定位与设计哲学
基于眼动追踪研究的F型扫描布局，用户视线从左上角开始，沿顶部水平扫描后向下移动，适合内容密集型页面、博客文章和新闻列表。

> An F-pattern scanning layout based on eye-tracking research, where the user's gaze starts from the top-left, scans horizontally across the top, then moves downward, ideal for content-heavy pages, blog posts, and news listings.

F-Pattern Layout 基于尼尔森·诺曼集团的眼动追踪研究，用户浏览网页时视线呈 F 形移动：先水平扫描顶部内容，再向下移动后进行第二次水平扫描（较短），最后垂直向下浏览左侧。

核心理念：
- 内容优先级：最重要的内容放在顶部和左侧
- 视觉引导：通过层次和权重引导用户阅读路径
- 信息密度：适合文字密集型内容的高效排列
- 可扫描性：标题、摘要和正文形成清晰的层级

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#1a1a2e`
- **Secondary**: `#f8f9fa`
- **Accent**: `#e63946` · `#457b9d` · `#2a9d8f` · `#e9c46a`
- **typography**: `{"heading":"font-semibold tracking-tight","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-3xl md:text-4xl","h1":"text-2xl md:text-3xl","h2":"text-xl md:text-2xl","h3":"text-lg md:text-xl","body":"text-sm md:text-base","small":"text-xs"}}`
- **border**: `{"width":"border","color":"border-gray-200","radius":"rounded-lg","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-sm","md":"shadow-sm","lg":"shadow-md","none":"shadow-none","hover":"hover:shadow-md","focus":"focus:shadow-sm","colored":{}}`
- **spacing**: `{"section":"py-6 md:py-8 lg:py-12","container":"px-4 md:px-6","card":"p-4 md:p-6","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-8"}}`
- **colors**: `{"background":{"primary":"bg-[#f8f9fa]","secondary":"bg-white","accent":["bg-[#e63946]","bg-[#457b9d]","bg-[#2a9d8f]","bg-[#e9c46a]"]},"text":{"primary":"text-[#1a1a2e]","secondary":"text-gray-600","muted":"text-gray-400"},"button":{"primary":"bg-[#e63946] tex...`

## 必须遵循（MUST / Do）
- 将最重要的内容放在页面顶部（第一条水平线）
- 在左侧放置导航或关键信息（垂直线）
- 使用清晰的标题层级 h1 > h2 > h3
- 使用列表和分段增加可扫描性
- 保持左对齐 text-left 符合阅读习惯
- 使用 max-w-prose 限制行宽提升可读性

## 风格红线（NEVER / Don't）
- 禁止将重要内容放在右下角
- 禁止居中对齐大段文字
- 禁止忽视内容的优先级排列
- 禁止使用过长的无分段文字
- 禁止在左侧留白过多
