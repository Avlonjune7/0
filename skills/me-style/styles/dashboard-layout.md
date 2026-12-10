# Dashboard Layout（仪表盘布局）

- **Slug**: `dashboard-layout`
- **类型**: layout · **分类**: modern
- **关键词**: 仪表盘、数据、面板、图表、监控、后台、分析

## 定位与设计哲学
数据驱动的仪表盘布局，包含侧边导航、顶部工具栏、多模块数据面板和图表区域，适合后台管理系统、数据分析平台和监控面板。

> A data-driven dashboard layout featuring side navigation, top toolbar, multi-module data panels, and chart areas -- ideal for admin systems, data analytics platforms, and monitoring dashboards.

Dashboard Layout 是一种以数据展示为核心的布局方案，通过侧边导航、多模块数据面板和灵活的网格系统，让用户高效地监控和分析多维数据。

核心理念：
- 数据优先：所有布局决策服务于数据的高效展示
- 模块化：每个数据面板独立成模块，可灵活组合
- 密度控制：在信息密度和可读性之间取得平衡
- 实时性：布局支持数据的实时更新和刷新

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#111827`
- **Secondary**: `#f9fafb`
- **Accent**: `#6366f1` · `#10b981` · `#f59e0b` · `#ef4444`
- **typography**: `{"heading":"font-semibold tracking-tight","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-2xl md:text-3xl","h1":"text-xl md:text-2xl","h2":"text-lg md:text-xl","h3":"text-sm md:text-base","body":"text-sm","small":"text-xs"}}`
- **border**: `{"width":"border","color":"border-gray-200","radius":"rounded-xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-sm","md":"shadow-sm","lg":"shadow-md","none":"shadow-none","hover":"hover:shadow-md","focus":"focus:shadow-sm","colored":{}}`
- **spacing**: `{"section":"py-4 md:py-6","container":"px-4 md:px-6","card":"p-4 md:p-6","gap":{"sm":"gap-2 md:gap-3","md":"gap-3 md:gap-4","lg":"gap-4 md:gap-6"}}`
- **colors**: `{"background":{"primary":"bg-[#f9fafb]","secondary":"bg-white","accent":["bg-[#6366f1]","bg-[#10b981]","bg-[#f59e0b]","bg-[#ef4444]"]},"text":{"primary":"text-[#111827]","secondary":"text-gray-500","muted":"text-gray-400"},"button":{"primary":"bg-[#6366f1] tex...`

## 必须遵循（MUST / Do）
- 使用深色侧边导航栏 bg-gray-900 w-64
- 顶部工具栏包含搜索、通知和用户信息
- 使用 CSS Grid 排列数据面板 grid grid-cols-4
- KPI 卡片使用大字号数字展示关键指标
- 图表区域使用适当比例 aspect-video 或 aspect-square
- 使用颜色编码区分数据状态（绿增红减）

## 风格红线（NEVER / Don't）
- 禁止侧边栏和内容区比例失调
- 禁止数据面板间距不一致
- 禁止忽略加载状态和空状态
- 禁止所有面板大小完全相同
- 禁止使用过多的装饰性元素分散注意力
