# Holy Grail Layout（圣杯布局）

- **Slug**: `holy-grail-layout`
- **类型**: layout · **分类**: modern
- **关键词**: 三栏、圣杯、经典、页头、页脚、侧边栏、导航

## 定位与设计哲学
经典的三栏式网页布局，由固定页头、三列中间区域（左侧导航、主内容、右侧边栏）和固定页脚组成，是Web设计的基础布局范式。

> The classic three-column web layout consisting of a fixed header, a three-column middle section (left navigation, main content, right sidebar), and a fixed footer -- a foundational layout paradigm in web design.

Holy Grail Layout 是Web设计中追求已久的经典布局方案，包含固定的页头页脚和三列中间内容区。这个名字来源于CSS布局早期实现这种布局的困难程度。

核心理念：
- 结构清晰：页头、三列内容、页脚五个区域各司其职
- 主内容优先：HTML 源码中主内容先于侧边栏，利于 SEO
- 等高列：三列无论内容多少都保持等高
- 灵活适配：侧边栏固定宽度，主内容区自适应

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#1e293b`
- **Secondary**: `#f1f5f9`
- **Accent**: `#3b82f6` · `#10b981` · `#f59e0b` · `#ef4444`
- **typography**: `{"heading":"font-semibold tracking-tight","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-2xl md:text-3xl","h1":"text-xl md:text-2xl","h2":"text-lg md:text-xl","h3":"text-base md:text-lg","body":"text-sm md:text-base","small":"text-xs"}}`
- **border**: `{"width":"border","color":"border-gray-200","radius":"rounded-xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-sm","md":"shadow-sm","lg":"shadow-md","none":"shadow-none","hover":"hover:shadow-md","focus":"focus:shadow-sm","colored":{}}`
- **spacing**: `{"section":"py-4 md:py-6","container":"px-4 md:px-6","card":"p-4 md:p-6","gap":{"sm":"gap-2 md:gap-3","md":"gap-3 md:gap-4","lg":"gap-4 md:gap-6"}}`
- **colors**: `{"background":{"primary":"bg-[#f1f5f9]","secondary":"bg-white","accent":["bg-[#3b82f6]","bg-[#10b981]","bg-[#f59e0b]","bg-[#ef4444]"]},"text":{"primary":"text-[#1e293b]","secondary":"text-gray-600","muted":"text-gray-400"},"button":{"primary":"bg-[#3b82f6] tex...`

## 必须遵循（MUST / Do）
- 使用 CSS Grid 或 Flexbox 实现等高三列
- 固定页头和页脚 sticky top-0 / sticky bottom-0
- 主内容区 flex-1 自适应宽度
- 左侧导航栏固定宽度 w-60 或 w-64
- 右侧边栏固定宽度 w-64 或 w-72
- 主内容在源码中先于侧边栏
- 响应式折叠侧边栏
- 所有按钮 active:scale-[0.98] active:translate-y-0 + focus:ring-2 focus:ring-[#3b82f6] focus:ring-offset-2
- 内容卡片 hover:-translate-y-0.5 hover:shadow-md（轻量上浮，不干扰阅读）
- 侧边导航 hover 时左边框高亮 hover:border-l-2 hover:border-[#3b82f6]（无垂直位移，保持锚定感）
- 所有动画 duration-150 ease-out（生产力工具要求响应利落）

## 风格红线（NEVER / Don't）
- 禁止三列高度不一致
- 禁止主内容区域过窄
- 禁止忽略响应式折叠
- 禁止侧边栏宽度随内容变化
- 禁止页头页脚不固定
- 禁止卡片大幅位移动画（阅读场景下大幅运动破坏专注）
- 禁止动画 duration 超过 200ms（生产力工具应当响应利落）
- 禁止按钮缺少 active:scale-[0.98]（无触觉确认）
- 禁止侧边导航 hover 时有垂直位移（锚定感要求无移动）
