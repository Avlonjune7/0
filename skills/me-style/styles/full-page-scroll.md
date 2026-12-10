# Full Page Scroll（全屏滚动布局）

- **Slug**: `full-page-scroll`
- **类型**: layout · **分类**: expressive
- **关键词**: 全屏、滚动、沉浸式、场景、品牌、故事

## 定位与设计哲学
每一屏占满整个视口的沉浸式滚动体验，通过滚动切换完整场景，适合品牌故事、产品介绍、作品集展示。

> Immersive scrolling experience where each screen fills the entire viewport, switching complete scenes on scroll. Ideal for brand stories, product introductions, and portfolio showcases.

Full Page Scroll（全屏滚动布局）是一种将每个内容区块扩展到整个视口的布局方式，创造电影般的叙事体验。

核心理念：
- 沉浸体验：每一屏都是完整的视觉场景
- 叙事节奏：滚动即翻页，控制信息节奏
- 焦点集中：一次只展示一个核心信息
- 记忆深刻：场景化展示更易被记住

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#000000`
- **Secondary**: `#ffffff`
- **Accent**: `#6366f1` · `#ec4899` · `#14b8a6` · `#f59e0b`
- **typography**: `{"heading":"font-bold tracking-tight","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-5xl md:text-7xl lg:text-8xl","h1":"text-4xl md:text-6xl","h2":"text-3xl md:text-5xl lg:text-7xl","h3":"text-2xl md:text-3xl","body":"text-lg md:text-xl lg:text-2x...`
- **border**: `{"width":"border-0","color":"border-white/20","radius":"rounded-full","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-none","lg":"shadow-none","none":"shadow-none","hover":"shadow-none","focus":"shadow-none","colored":{}}`
- **spacing**: `{"section":"py-0","container":"px-6 md:px-8 lg:px-12","card":"p-8 md:p-12","gap":{"sm":"gap-2 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-8"}}`
- **colors**: `{"background":{"primary":"bg-black","secondary":"bg-zinc-900","accent":["bg-gradient-to-br from-indigo-600 to-purple-700","bg-gradient-to-br from-cyan-600 to-blue-600","bg-gradient-to-br from-purple-600 to-pink-600","bg-gradient-to-br from-emerald-600 to-teal-...`

## 必须遵循（MUST / Do）
- 每个 section 设置 min-h-screen 或 h-screen
- 使用 scroll-snap 实现平滑吸附 scroll-snap-type: y mandatory
- 每屏内容垂直水平居中 flex items-center justify-center
- 添加滚动指示器和页面导航点
- 使用 CSS scroll-behavior: smooth
- 考虑添加进入/离开动画
- 提供跳过或快速导航选项
- section 使用 group 类，内容元素用 group-hover 实现视差效果
- 导航点 hover 时从圆形扩展为胶囊形（hover:h-6）暗示可交互层级
- 背景径向渐变在 group-hover 时 scale-110（呼吸感背景）
- 内容层使用不同 delay（delay-0 / delay-75 / delay-150）制造错落视差

## 风格红线（NEVER / Don't）
- 禁止内容超出单屏视口（需要滚动才能看完）
- 禁止没有滚动提示（用户可能不知道往下滚）
- 禁止动画过于复杂导致性能问题
- 禁止锁定滚动时间过长
- 禁止忽略移动端体验
- 禁止所有内容元素使用相同的 transition delay（必须错落才能产生景深感）
