# Shader Gradient（着色器渐变）

- **Slug**: `shader-gradient`
- **类型**: visual · **分类**: modern
- **关键词**: shader、webgl、gradient、mesh gradient、fragment shader、living background、iridescent、着色器、渐变、流体渐变、网格渐变、首屏背景、高端 SaaS

## 定位与设计哲学
以实时 WebGL 片元着色器驱动的流动网格渐变作背景的高端 SaaS 美学。近黑画布上一层缓慢呼吸的虹彩渐变场，冻毛玻璃内容面板悬浮其上，干净现代无衬线配一支明亮强调色——Stripe / Linear / Vercel 首屏的活体渐变。

> A premium SaaS aesthetic built on a real-time WebGL fragment-shader mesh gradient. A slowly breathing iridescent field flows across a near-black canvas while frosted-glass panels float above it, paired with a clean modern sans and a single bright accent - the living-gradient look of Stripe, Linear, and Vercel heroes.

着色器渐变的信条：背景不是一张图，而是一段永不重复的光。真正的实时着色器让首屏"活"了起来——渐变缓慢流动、色彩彼此渗透，像一块会呼吸的极光。这种活体感是高端 SaaS 的信号：它在说"我们连背景都亲手写了 shader"，而不是随手贴了一张导出的渐变 PNG。

核心理念：
- 活体背景 = 高端信号：真正跑在 GPU 上的 fragment shader，噪声驱动的流动场，没有两帧完全相同。廉价感来自静态渐变或 CSS 关键帧假动画；高级感来自真 shader 的连续演化
- 克制是纪律：只有画布在动，DOM 绝不乱飞。所有 UI 动效只碰 transform / opacity，把 GPU 预算留给着色器。一个页面一块活体渐变就够了，不要满屏 canvas
- 近黑 + 虹彩：深近黑底 #08090D 让虹彩渐变（violet #7C5CFF / cyan #22D3EE / magenta #F472B6）发光。色相互相渗透而非硬切，靠 fbm 噪声域扭曲（domain warp）产生有机流动
- 冻毛玻璃承载内容：内容坐在 backdrop-blur 的玻璃面板上，1px white/10 描边，配暗色 scrim 保证文字对渐变场 4.5:1 对比。渐变是氛围，文字必须永远清晰
- 一支强调色：violet #7C5CFF 作唯一 UI 强调（主 CTA、焦点环、链接），其余交给玻璃与近黑。多个抢眼色会毁掉高级感

设计原则：
- 性能红线：devicePixelRatio 上限 2；IntersectionObserver 离屏即暂停 rAF、进屏恢复；单一全屏 quad + 一次编译的着色器，别每帧重建
- 降级链：prefers-reduced-motion 只渲染一帧静态画面（不起循环）；WebGL 不可用回退到视觉近似的 CSS 静态渐变；移动端可降采样或直接静帧
- 无障碍与 CLS：canvas 纯装饰 aria-hidden；显式尺寸 / 固定容器高度防 CLS；内容层永远独立于 canvas，canvas 挂了页面照常可读

## 色彩与物理 Token
- **Primary**: `#08090D`
- **Secondary**: `#EDEEF2`
- **Accent**: `#7C5CFF` · `#22D3EE` · `#F472B6`
- **typography**: `{"heading":"font-semibold text-white tracking-tight","body":"text-white/70 leading-relaxed","mono":"font-mono text-[#7C5CFF] uppercase tracking-[0.25em]","sizes":{"hero":"text-5xl md:text-7xl","h1":"text-4xl md:text-6xl","h2":"text-3xl md:text-4xl","h3":"text-...`
- **border**: `{"width":"border","color":"border-white/10","radius":"rounded-2xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_2px_10px_rgba(0,0,0,0.4)]","md":"shadow-[0_20px_60px_rgba(0,0,0,0.45)]","lg":"shadow-[0_30px_90px_rgba(0,0,0,0.55)]","none":"shadow-none","hover":"hover:shadow-[0_24px_70px_rgba(124,92,255,0.25)]","focus":"focus-visible:ring-2 focus-visible:ri...`
- **spacing**: `{"section":"py-24 md:py-32","container":"px-6 md:px-8","card":"p-6","gap":{"sm":"gap-4","md":"gap-8","lg":"gap-12"}}`
- **colors**: `{"background":{"primary":"bg-[#08090D]","secondary":"bg-[#12131A]","accent":["bg-[#7C5CFF]"]},"text":{"primary":"text-white","secondary":"text-white/70","muted":"text-white/50"},"button":{"primary":"bg-[#7C5CFF] text-white","secondary":"bg-white/8 backdrop-blu...`

## 必须遵循（MUST / Do）
- 用真实 WebGL fragment shader 驱动流动渐变：全屏 quad + time / resolution uniform + fbm 噪声域扭曲
- devicePixelRatio 上限 2，监听 resize 重设 canvas 与 viewport
- IntersectionObserver 离屏暂停 requestAnimationFrame、进屏恢复，省电省 GPU
- prefers-reduced-motion 只渲染单帧静态画面，绝不起动画循环
- WebGL 不可用时回退到视觉近似的 CSS 静态渐变背景
- 内容坐在 backdrop-blur 冻毛玻璃面板上，1px white/10 描边 + 暗 scrim 保证 4.5:1
- 近黑 #08090D 底 + 虹彩渐变，只用一支 violet #7C5CFF 作 UI 强调
- 所有 DOM 动效只碰 transform / opacity，把动画预算留给着色器
- canvas 纯装饰 aria-hidden，显式尺寸防 CLS，内容层独立于 canvas

## 风格红线（NEVER / Don't）
- 禁止用静态渐变 PNG 或 CSS 关键帧假动画冒充实时着色器（廉价感的根源）
- 禁止不设 devicePixelRatio 上限（视网膜屏上像素爆炸、掉帧）
- 禁止离屏还在跑 rAF 循环（白白烧电烧 GPU）
- 禁止忽略 prefers-reduced-motion 或省略 WebGL 不可用回退
- 禁止文字直接压渐变场不加玻璃面板 / scrim（对比不达标）
- 禁止满屏多块 canvas 或多支抢眼强调色（毁掉高级克制感）
- 禁止让 DOM 元素做位移 / 阴影动画抢着色器的 GPU 预算
