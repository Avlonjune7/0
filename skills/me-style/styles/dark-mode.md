# Dark Mode（暗黑模式）

- **Slug**: `dark-mode`
- **类型**: visual · **分类**: modern
- **关键词**: 暗黑、深色、夜间、开发、专业、护眼

## 定位与设计哲学
优雅的深色界面设计，低对比度层次、微妙的边框和高亮。适合开发工具、专业应用、深夜阅读模式。

> Elegant dark interface design with low-contrast layering, subtle borders and highlights. Ideal for developer tools, professional applications, and night reading mode.

Dark Mode 设计强调在深色背景上创造舒适的阅读体验和清晰的信息层次。

核心理念：
- 护眼舒适：降低屏幕亮度，减少视觉疲劳
- 层次分明：通过灰度和透明度区分层级
- 高亮聚焦：使用高亮色引导用户注意力
- 专业氛围：传达技术感和专业感

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#3b82f6`
- **Secondary**: `#0f172a`
- **Accent**: `#22c55e` · `#f59e0b` · `#ef4444` · `#2ab5e5`
- **typography**: `{"heading":"font-semibold","body":"font-normal","mono":"font-mono","sizes":{"hero":"text-4xl md:text-5xl lg:text-6xl","h1":"text-3xl md:text-4xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"text-xs"}}`
- **border**: `{"width":"border","color":"border-slate-700","radius":"rounded-lg","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-none","lg":"shadow-lg shadow-black/20","none":"shadow-none","hover":"shadow-none","focus":"ring-1 ring-blue-500","colored":{}}`
- **spacing**: `{"section":"py-12 md:py-16 lg:py-20","container":"px-4 md:px-6 lg:px-8","card":"p-6","gap":{"sm":"gap-4","md":"gap-6","lg":"gap-8"}}`
- **colors**: `{"background":{"primary":"bg-slate-900","secondary":"bg-slate-800","accent":["bg-blue-600","bg-green-500","bg-amber-500"]},"text":{"primary":"text-slate-100","secondary":"text-slate-300","muted":"text-slate-400"},"button":{"primary":"bg-blue-600 text-white hov...`

## 必须遵循（MUST / Do）
- 使用深色背景 bg-slate-900, bg-gray-900, bg-[#0f172a]
- 卡片使用略浅的背景 bg-slate-800/50，hover 时提亮 hover:bg-slate-800
- 边框使用低对比度 border-slate-700，hover 时照亮 hover:border-slate-500
- 文字使用 text-slate-100 主要, text-slate-400 次要，group-hover 时次要文字提亮 group-hover:text-slate-300
- 高亮色保持高饱和度 blue-500, green-500
- 按钮使用内发光 shadow-[inset_0_1px_0_rgba(255,255,255,0.15)] 模拟暗色光源
- 按钮必须有 active:scale-[0.98] 触觉按压确认
- 所有可交互元素必须有 focus:ring-2 focus:ring-offset-2 focus:ring-offset-slate-900
- 卡片 hover 时 hover:-translate-y-0.5 + 深色外阴影上浮
- 使用 rounded-lg 或 rounded-xl 圆角

## 风格红线（NEVER / Don't）
- 禁止使用纯白文字 text-white（过于刺眼）
- 禁止使用高对比度边框
- 禁止使用纯黑背景 #000000（过于沉闷）
- 禁止在深色背景上使用深色文字
- 禁止高亮色使用过多
- 禁止阴影使用浅色（深色背景上用浅色阴影无法体现层次）
- 禁止按钮缺少 active:scale-[0.98]（按钮需要触觉确认，否则如同装饰）
- 禁止 focus:ring 缺少 focus:ring-offset-slate-900（暗色背景上焦点环必须与元素分离才可见）
