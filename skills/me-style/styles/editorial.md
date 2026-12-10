# Editorial（编辑杂志风）

- **Slug**: `editorial`
- **类型**: visual · **分类**: minimal
- **关键词**: 杂志排版、衬线字体、优雅留白、网格系统、极简主义

## 定位与设计哲学
优雅的杂志排版风格，衬线标题、无衬线正文、精致的留白和网格系统。灵感来自高端时尚杂志和报纸排版。暖米色背景、柔和黑文字、精细的透明度层次和动画下划线交互。

> Elegant magazine typography style with serif headings, sans-serif body text, refined whitespace and grid systems. Inspired by high-end fashion magazines and newspaper layouts. Warm cream background, soft black text, fine opacity hierarchy and animated underline interactions.

Editorial（编辑杂志风）设计风格源于传统印刷媒体的排版美学，特别是高端时尚杂志和报纸的设计语言。这种风格强调内容的层次结构、精致的字体搭配和大量留白。

核心理念：
- 内容为王：设计服务于内容，不喧宾夺主。UI 是低声细语，不是大声喊叫
- 字体层次：衬线标题与无衬线正文形成对比，标签使用 uppercase tracking 增加呼吸感
- 留白即美：适当的负空间让内容呼吸，section 间距 py-24 md:py-40 起步
- 单色克制：以 #1C1C1C 与暖米纸为主；唯一例外为陈玫色 #816d70，只用于引文标记和选中态，面积不超过一屏的 2%，禁止其它彩色装饰
- 微妙动效：hover-underline 动画、clip-path reveal、group-hover:italic 等克制而精致的交互

## 色彩与物理 Token
- **Primary**: `#1C1C1C`
- **Secondary**: `#F9F8F6`
- **Accent**: `#1C1C1C` · `#6b7280` · `#1c1c1c` · `#816d70`
- **typography**: `{"heading":"font-serif tracking-tight","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-7xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"text-xs"}}`
- **border**: `{"width":"border","color":"border-border","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-none","lg":"shadow-none","none":"shadow-none","hover":"shadow-none","focus":"shadow-none","colored":{}}`
- **spacing**: `{"section":"py-16 md:py-24 lg:py-32","container":"px-6 md:px-12","card":"p-6","gap":{"sm":"gap-4","md":"gap-6 md:gap-8","lg":"gap-8 md:gap-12"}}`
- **colors**: `{"background":{"primary":"bg-background","secondary":"bg-foreground","accent":["bg-[#816d70]"]},"text":{"primary":"text-foreground","secondary":"text-background","muted":"text-muted"},"button":{"primary":"bg-foreground text-background","secondary":"bg-transpar...`

## 必须遵循（MUST / Do）
- 标题使用衬线字体 font-serif，正文使用无衬线字体 font-sans
- 背景使用暖米色 bg-[#F9F8F6]，文字使用柔和黑 text-[#1C1C1C]
- 使用透明度层次构建灰度：text-[#1C1C1C]/60（次要）、/40（辅助）、/10（边框）
- 标签样式使用 font-sans text-xs tracking-[0.2em] uppercase
- Section 间距至少 py-24 md:py-40，容器内边距 px-6 md:px-12
- 链接和按钮使用 hover-underline 动画下划线效果
- 标题使用 tracking-tighter 紧凑字间距，hero 标题 text-6xl md:text-8xl 起步
- 斜体用于副标题或装饰性文字：italic text-[#1C1C1C]/60
- 表单使用底线输入框 + 浮动标签（peer-focus 模式）
- hover 交互使用 group-hover:italic 和微妙的 transition-all duration-500

## 风格红线（NEVER / Don't）
- 以墨黑和暖米纸为主；仅允许陈玫色 #816d70 用于引文标记和选中态，面积不超过一屏的 2%；禁止其它彩色强调
- 禁止使用粗边框或阴影（shadow-*）
- 禁止使用 #0a0a0a 纯黑或 #fafafa 冷白作为主色
- 禁止标题使用无衬线字体
- 禁止过小的行高，正文至少 leading-relaxed
- 禁止元素堆积，保持呼吸感
- 禁止使用渐变、背景图案或装饰性几何元素
- 禁止使用大圆角 rounded-xl 以上
