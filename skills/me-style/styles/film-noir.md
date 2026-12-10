# Film Noir（黑色电影）

- **Slug**: `film-noir`
- **类型**: visual · **分类**: retro
- **关键词**: 黑色电影、明暗对比、光影、戏剧、复古、神秘、高对比

## 定位与设计哲学
源自 1940-50 年代经典黑色电影的戏剧性视觉风格。极致的明暗对比、深沉的灰阶层次、斜线光影和神秘氛围，适合故事驱动的产品、摄影作品集和高端品牌。

> A dramatic visual style drawn from classic 1940-50s film noir. Extreme light-dark contrast, deep grayscale layers, diagonal shadows, and a mysterious atmosphere, suited for story-driven products, photography portfolios, and premium brands.

Film Noir 风格取自 1940-50 年代好莱坞黑色电影的视觉语言。

核心理念：
- 极致对比：深黑与亮白之间几乎没有中间地带，制造戏剧张力
- 光影叙事：斜线阴影、窗棂光影、聚光灯效果讲述故事
- 灰阶主导：以黑白灰为主色调，仅用极少量点缀色（猩红、金色）
- 排版古典：使用衬线标题 + 无衬线正文，呼应老式报刊美学
- 神秘氛围：信息隐约可见，吸引用户深入探索

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#1a1a1a`
- **Secondary**: `#f5f5f0`
- **Accent**: `#c41e3a` · `#8b7355` · `#d4af37` · `#7c3e00`
- **typography**: `{"heading":"font-serif italic","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-5xl md:text-7xl lg:text-8xl","h1":"text-4xl md:text-5xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"text-xs"}}`
- **border**: `{"width":"border-b","color":"border-neutral-800","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-sm","md":"shadow-md","lg":"shadow-lg","none":"shadow-none","hover":"shadow-lg","focus":"ring-1 ring-neutral-600","colored":{"crimson":"shadow-[0_4px_20px_rgba(196,30,58,0.2)]","gold":"shadow-[0_4px_20px_rgba(212,175,55,0.15)]"}}`
- **spacing**: `{"section":"py-20 md:py-32","container":"px-8 md:px-12","card":"p-8","gap":{"sm":"gap-4","md":"gap-6","lg":"gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#0a0a0a]","secondary":"bg-neutral-900","accent":["bg-neutral-800","bg-[#c41e3a]"]},"text":{"primary":"text-neutral-100","secondary":"text-neutral-400","muted":"text-neutral-600"},"button":{"primary":"bg-neutral-100 text-neutral-95...`

## 必须遵循（MUST / Do）
- 背景使用深黑 bg-[#0a0a0a] 或 bg-neutral-950
- 文字使用灰白色 text-neutral-100 text-neutral-300
- 使用衬线字体作标题 font-serif italic
- 卡片使用极微妙的灰色区分层次 bg-neutral-900 bg-neutral-800
- 强调元素使用猩红色 text-[#c41e3a]（极少量）
- 使用线性渐变模拟光影效果
- 边框极细或无边框 border-neutral-800
- hover 效果使用亮度变化而非颜色变化
- 按钮使用 group 包裹，内置光束扫射层 (-translate-x-[200%] → group-hover:translate-x-[200%])
- active:scale-[0.98] 触觉按压确认
- focus:ring-2 focus:ring-neutral-400 focus:ring-offset-2 focus:ring-offset-neutral-950
- 猩红色血线：w-12 h-[2px] bg-[#c41e3a]，group-hover:w-full 扩展（duration-700）

## 风格红线（NEVER / Don't）
- 禁止使用彩色背景
- 禁止使用高饱和度颜色（猩红仅作点缀）
- 禁止使用圆角过大 rounded-2xl+
- 禁止使用卡通/可爱元素
- 禁止使用阴影发光效果
- 禁止使用渐变按钮
- 禁止按钮缺少 active:scale-[0.98]（无触觉确认=按钮如同装饰）
- 禁止 focus:ring 缺少 focus:ring-offset-neutral-950（深色背景上焦点环必须与元素分离才可见）
- 禁止动画 duration 低于 300ms（Noir 节奏是慢戏剧性的，不是利落的）
