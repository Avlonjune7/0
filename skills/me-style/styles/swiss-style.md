# Swiss International（瑞士国际风格）

- **Slug**: `swiss-style`
- **类型**: visual · **分类**: modern
- **关键词**: 瑞士、国际主义、网格、Helvetica、理性、排版、极简

## 定位与设计哲学
源于瑞士的理性主义设计风格，强调网格系统、无衬线字体、清晰层次和客观信息传达，是现代平面设计的基石。

> A rationalist design style originating from Switzerland, emphasizing grid systems, sans-serif typography, clear hierarchy, and objective information delivery -- a cornerstone of modern graphic design.

Swiss International Style（瑞士国际风格）是20世纪50年代在瑞士发展起来的设计运动，强调清晰、客观、理性的视觉传达。

核心理念：
- 网格系统：严格的数学网格控制布局
- 无衬线字体：Helvetica 等清晰易读的字体
- 负空间：大量留白增强可读性
- 客观传达：设计服务于信息，而非装饰

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#000000`
- **Secondary**: `#ffffff`
- **Accent**: `#ff0000` · `#0057b8` · `#ffcc00` · `#6c3b00`
- **typography**: `{"heading":"font-sans font-bold tracking-tight","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-5xl md:text-7xl lg:text-9xl","h1":"text-4xl md:text-6xl","h2":"text-2xl md:text-4xl","h3":"text-lg md:text-xl","body":"text-sm md:text-base","small":"te...`
- **border**: `{"width":"border","color":"border-black","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-none","lg":"shadow-none","none":"shadow-none","hover":"hover:shadow-none","focus":"focus:shadow-none","colored":{}}`
- **spacing**: `{"section":"py-12 md:py-24 lg:py-32","container":"px-4 md:px-8 lg:px-16","card":"p-4 md:p-6","gap":{"sm":"gap-2 md:gap-4","md":"gap-4 md:gap-8","lg":"gap-8 md:gap-12"}}`
- **colors**: `{"background":{"primary":"bg-white","secondary":"bg-black","accent":["bg-[#ff0000]"]},"text":{"primary":"text-black","secondary":"text-white","muted":"text-gray-600"},"button":{"primary":"bg-black text-white","secondary":"bg-white text-black border border-blac...`

## 必须遵循（MUST / Do）
- 使用严格的网格系统
- 选用 Helvetica 或类似的无衬线字体
- 保持大量负空间
- 使用黑白为主的配色
- 文字左对齐，避免居中
- 使用简洁的几何图形
- Rational Restraint: only color and border-color change on interaction — zero translate, scale, or shadow added. The grid must not be disturbed
- Guide Line Extension: left border changes from gray to red `hover:border-[#ff0000]` and background shifts to `hover:bg-[#f0f0f0]` — the structure becomes activated, not decorated
- Hierarchy Focus: category label turns red `group-hover:text-[#ff0000]` on hover — the taxonomic label is highlighted, reinforcing information hierarchy
- Clean Cut Transitions: use `duration-150 ease-out` — Swiss style is precise and efficient, not slow nor instantaneous

## 风格红线（NEVER / Don't）
- 禁止使用装饰性元素
- 禁止使用衬线字体作为正文
- 禁止过度装饰或渐变
- 禁止打破网格系统
- 禁止 hover 时引入新颜色以外的装饰（只允许颜色和边框色变化，不添加阴影或变形）
- 禁止使用 `duration-300` 或更长（Swiss Style 精准高效，`duration-150 ease-out` 是上限）
- 禁止按钮不带箭头图标（Swiss Style 按钮必须包含方向性，`→` 是排版的一部分）
