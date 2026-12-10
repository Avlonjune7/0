# Data Dense（数据密集）

- **Slug**: `data-dense`
- **类型**: visual · **分类**: modern
- **关键词**: 后台管理、数据表格、高密度、管理面板、运营、admin

## 定位与设计哲学
高密度后台管理面板风格，紧凑间距与小尺寸组件，优先展示数据表格与操作效率。

> High-density admin panel style with compact spacing and small components. Prioritizes data tables and operational efficiency.

Data Dense 是一种效率优先的管理界面设计语言。

核心理念：
- 信息密度最大化：在有限屏幕空间内展示最多有效信息
- 扫描效率：行高紧凑、对齐严格，支持快速垂直扫描
- 操作即时性：行内操作、快捷键、批量选择减少点击次数
- 状态可视化：颜色编码传递状态，无需阅读文字即可理解

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#ffffff`
- **Secondary**: `#f8fafc`
- **Accent**: `#3b82f6` · `#ef4444` · `#22c55e` · `#64748b`
- **typography**: `{"heading":"font-semibold tracking-tight","body":"font-normal","mono":"font-mono","sizes":{"hero":"text-xl md:text-2xl","h1":"text-lg md:text-xl","h2":"text-base md:text-lg","h3":"text-sm md:text-base","body":"text-xs md:text-sm","small":"text-[10px]"}}`
- **border**: `{"width":"border","color":"border-[#e2e8f0]","radius":"rounded","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-sm","lg":"shadow-sm","none":"shadow-none","hover":"hover:shadow-sm","focus":"ring-1 ring-[#3b82f6]","colored":{}}`
- **spacing**: `{"section":"py-3 md:py-4","container":"px-3 md:px-4","card":"px-3 py-2.5","gap":{"sm":"gap-1","md":"gap-2","lg":"gap-3"}}`
- **colors**: `{"background":{"primary":"bg-white","secondary":"bg-[#f8fafc]","accent":["bg-[#3b82f6]"]},"text":{"primary":"text-[#1e293b]","secondary":"text-[#64748b]","muted":"text-[#94a3b8]"},"button":{"primary":"bg-[#3b82f6] text-white hover:bg-[#2563eb]","secondary":"bg...`

## 必须遵循（MUST / Do）
- 使用白色 bg-white 搭配极浅蓝灰 bg-[#f8fafc] 交替行色
- 表格行高紧凑 py-2 text-sm 或 text-xs
- 状态标签使用颜色编码 bg-blue-50 text-blue-700 rounded px-1.5 py-0.5 text-xs
- 按钮使用小尺寸 px-2.5 py-1 text-xs rounded
- 间距统一使用 4px 递增：gap-1 gap-2 gap-3
- 表头使用 text-xs uppercase tracking-wide text-[#64748b] font-medium
- 使用 monospace 显示数字、ID、代码类数据
- 分隔线使用 border-[#e2e8f0] 细线

## 风格红线（NEVER / Don't）
- 禁止使用大间距 p-6 以上（浪费数据展示空间）
- 禁止使用大圆角 rounded-xl 以上（占用像素）
- 禁止使用大字号 text-lg 以上作为表格数据
- 禁止使用装饰性渐变或阴影（增加视觉噪音）
- 禁止隐藏重要操作在下拉菜单中（常用操作必须直接可见）
- 禁止使用大面积空白（数据优先）
