# Vertical Timeline（垂直时间线布局）

- **Slug**: `timeline-vertical`
- **类型**: layout · **分类**: minimal
- **关键词**: 时间线、历程、里程碑、流程、步骤、进度

## 定位与设计哲学
垂直时间轴布局，通过连接线串联时间节点，适合展示历史进程、项目里程碑、工作经历、流程步骤。

> Vertical timeline layout connecting time nodes through a connecting line. Ideal for displaying historical progress, project milestones, work experience, and process steps.

Vertical Timeline（垂直时间线布局）是一种用于展示时间序列或流程步骤的布局方式，通过视觉连接线引导阅读。

核心理念：
- 线性叙事：清晰的时间或流程顺序
- 节点突出：每个重要时刻都有明确标记
- 连接关系：视觉线条串联所有事件
- 渐进展示：支持滚动触发动画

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
- **typography**: `{"heading":"font-semibold tracking-tight","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-3xl md:text-4xl lg:text-5xl","h1":"text-2xl md:text-3xl","h2":"text-xl md:text-2xl","h3":"text-lg md:text-xl","body":"text-sm md:text-base","small":"text-xs m...`
- **border**: `{"width":"border","color":"border-zinc-100","radius":"rounded-xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-sm","md":"shadow-sm","lg":"shadow-md","none":"shadow-none","hover":"hover:shadow-md","focus":"focus:shadow-sm","colored":{}}`
- **spacing**: `{"section":"py-12 md:py-16 lg:py-20","container":"px-4 md:px-6 lg:px-8","card":"p-6","gap":{"sm":"gap-4","md":"gap-6 md:gap-8","lg":"gap-8 md:gap-12"}}`
- **colors**: `{"background":{"primary":"bg-slate-50","secondary":"bg-white","accent":["bg-blue-500","bg-emerald-500","bg-amber-500","bg-red-500"]},"text":{"primary":"text-zinc-900","secondary":"text-zinc-600","muted":"text-zinc-400"},"button":{"primary":"bg-blue-500 text-wh...`

## 必须遵循（MUST / Do）
- 使用伪元素或 div 创建中央连接线
- 节点圆点与连接线对齐
- 左右交替布局增加视觉变化
- 移动端改为单侧布局
- 添加滚动触发的入场动画
- 节点使用统一的时间/序号格式
- 连接线使用柔和颜色不喧宾夺主
- 卡片 hover 时节点需同步高亮或放大，建立轴线联动感
- 卡片 hover 可轻微沿水平轴外移，表达历史节点被拉出审视
- 交互过渡使用 duration-200 ease-out，保障快速时间浏览

## 风格红线（NEVER / Don't）
- 禁止连接线断裂或不对齐
- 禁止节点大小不一致
- 禁止移动端保持双侧布局
- 禁止忽略时间/序号标识
- 禁止内容过长导致连接线过长
- 禁止节点与卡片交互脱节（仅卡片变化）
- 禁止使用迟缓或拖泥带水的过渡时序
