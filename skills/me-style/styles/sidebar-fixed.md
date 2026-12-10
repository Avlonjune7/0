# Fixed Sidebar（固定侧边栏布局）

- **Slug**: `sidebar-fixed`
- **类型**: layout · **分类**: modern
- **关键词**: 侧边栏、后台、管理、导航、仪表盘、应用

## 定位与设计哲学
固定位置的侧边导航栏与可滚动主内容区的应用布局，适合后台管理、文档站点、仪表盘、SaaS 应用。

> Application layout with a fixed sidebar navigation and scrollable main content area. Ideal for admin dashboards, documentation sites, dashboards, and SaaS applications.

Fixed Sidebar（固定侧边栏布局）是应用型界面的经典布局，提供持久可见的导航同时最大化内容展示空间。

核心理念：
- 导航常驻：重要入口始终可及
- 内容优先：主区域最大化利用
- 层级清晰：侧边栏体现信息架构
- 响应适配：小屏幕优雅收起

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#1e293b`
- **Secondary**: `#f8fafc`
- **Accent**: `#3b82f6` · `#10b981` · `#f59e0b` · `#ef4444`
- **typography**: `{"heading":"font-semibold tracking-tight","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-2xl md:text-3xl","h1":"text-xl md:text-2xl","h2":"text-lg md:text-xl","h3":"text-base md:text-lg","body":"text-sm","small":"text-xs"}}`
- **border**: `{"width":"border","color":"border-zinc-200","radius":"rounded-lg","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-sm","md":"shadow-sm","lg":"shadow-md","none":"shadow-none","hover":"hover:shadow-md","focus":"focus:shadow-sm","colored":{}}`
- **spacing**: `{"section":"py-6 md:py-8","container":"px-4 md:px-6 lg:px-8","card":"p-4 md:p-6","gap":{"sm":"gap-2 md:gap-3","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-8"}}`
- **colors**: `{"background":{"primary":"bg-zinc-50","secondary":"bg-white","accent":["bg-blue-500","bg-emerald-500","bg-amber-500","bg-red-500"]},"text":{"primary":"text-zinc-900","secondary":"text-zinc-600","muted":"text-zinc-400"},"button":{"primary":"bg-blue-500 text-whi...`

## 必须遵循（MUST / Do）
- 侧边栏使用 fixed 或 sticky 定位
- 主内容区设置左边距 ml-64 或 pl-64
- 移动端侧边栏可收起为抽屉或汉堡菜单
- 提供展开/收起侧边栏的控制
- 侧边栏宽度统一 w-64 (256px) 或 w-72 (288px)
- 当前页面在侧边栏中高亮显示
- 侧边栏可以包含品牌 logo、导航、用户信息
- 导航项交互保持快速克制（duration-150），优先颜色和轻微图标位移反馈
- 当前激活项使用稳定锚点（如左侧强调线）而非浮动动画
- 主内容卡片 hover 仅允许微弱抬升和轻量阴影扩散

## 风格红线（NEVER / Don't）
- 禁止侧边栏过宽影响主内容区
- 禁止移动端仍保持展开侧边栏
- 禁止忽略当前页面状态指示
- 禁止导航层级过深难以操作
- 禁止侧边栏内容溢出无滚动
- 禁止侧边栏菜单使用弹跳、旋转等花哨动画
- 禁止激活项缺少清晰视觉锚点
