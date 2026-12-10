# macOS Vibrancy（macOS 毛玻璃）

- **Slug**: `macos-vibrancy`
- **类型**: visual · **分类**: modern
- **关键词**: macOS、原生、暗色、毛玻璃、桌面、vibrancy、侧边栏

## 定位与设计哲学
macOS 原生暗色毛玻璃风格。通过多层深灰面板、系统级 backdrop-blur 和极度克制的装饰，还原桌面应用的沉稳质感。

> Native macOS dark vibrancy style. Multi-layer dark gray panels, system-level backdrop-blur, and extreme restraint create the calm, professional feel of a desktop application.

macOS Vibrancy 是 Apple 桌面应用设计语言的 Web 还原。它的核心不是炫技，而是克制。

核心理念：
- 层级即色彩：不用渐变和发光，纯靠背景深浅区分层级（#1c1c1e -> #2c2c2e -> #3a3a3c）
- 系统级模糊：侧边栏使用 backdrop-blur 让底层内容微微透出，模拟 NSVisualEffectView
- 排版驱动：衬线标题 + 无衬线正文 + 等宽代码，三种字体各司其职
- 1px 哲学：所有分隔都是 1px 半透明边框，不用阴影制造深度
- 无装饰主义：没有渐变、没有发光、没有动画，内容本身就是装饰

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#3a3a3c`
- **Secondary**: `#1c1c1e`
- **Accent**: `#0a84ff` · `#30d158` · `#ff9f0a` · `#ff453a`
- **typography**: `{"heading":"font-serif font-semibold text-white/95","body":"text-white/70","mono":"font-mono text-white/80","sizes":{"hero":"text-3xl md:text-5xl","h1":"text-2xl md:text-4xl","h2":"text-xl md:text-2xl","h3":"text-lg md:text-xl","body":"text-sm","small":"text-x...`
- **border**: `{"width":"border","color":"border-white/10","radius":"rounded-xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-[0_1px_0_rgba(255,255,255,0.05)]","lg":"shadow-[0_2px_8px_rgba(0,0,0,0.3)]","none":"shadow-none","hover":"hover:shadow-none","focus":"focus:shadow-[0_0_0_2px_rgba(100,100,255,0.3)]","colored":{"inner":"shadow-none","glow":"shad...`
- **spacing**: `{"section":"py-12 md:py-16","container":"px-4 md:px-6","card":"p-4 md:p-6","gap":{"sm":"gap-2","md":"gap-4","lg":"gap-6"}}`
- **colors**: `{"background":{"primary":"bg-[#1c1c1e]","secondary":"bg-[#2c2c2e]","accent":["bg-[#3a3a3c]","bg-blue-600","bg-indigo-600"]},"text":{"primary":"text-white/95","secondary":"text-white/70","muted":"text-white/40"},"button":{"primary":"bg-[#3a3a3c] text-white/90",...`

## 必须遵循（MUST / Do）
- Use three-depth dark gray system: #1c1c1e (deepest) -> #2c2c2e -> #3a3a3c (lightest)
- Sidebar uses backdrop-blur-xl with bg-[#1c1c1e]/80 for vibrancy effect
- All borders are 1px border-white/8 to border-white/12, never thicker
- Headings use serif font (Georgia, serif), body uses system sans-serif
- Transitions are subtle: duration-200 ease-out, colors only
- Active nav items use slightly lighter background bg-white/8 to bg-white/12
- Code blocks use monospace font with bg-[#1c1c1e] background
- System accent color #0a84ff for interactive highlights

## 风格红线（NEVER / Don't）
- No gradients on any element (backgrounds are solid dark grays)
- No glow effects, no box-shadow larger than 2px spread
- No decorative animations (pulse, bounce, spin)
- No rounded-3xl or rounded-full (max rounded-xl)
- No bright accent colors as backgrounds (only for text highlights)
- No borders thicker than 1px
