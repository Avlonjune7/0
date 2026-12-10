# Launch Keynote（发布会主题）

- **Slug**: `launch-keynote`
- **类型**: visual · **分类**: modern
- **关键词**: keynote、apple、product launch、scroll scrub、frame sequence、发布会、产品发布、滚动逐帧、揭幕、纯黑舞台

## 定位与设计哲学
苹果发布会式的产品揭幕美学：纯黑舞台、发光产品、超大紧字距标题、唯一电蓝强调。招牌技法是滚动逐帧序列——一个 sticky 画布随滚动播放预渲染的产品动画，一屏一产品一句话，像万亿市值的产品页。

> An Apple-keynote product-reveal aesthetic: a pitch-black stage, luminous product imagery, huge tight-tracking headlines and one electric-blue accent. The signature is a scroll-scrubbed frame sequence - a sticky canvas plays a pre-rendered product animation as you scroll, one product and one message per viewport, like a trillion-dollar product page.

发布会主题的信条：页面是一场产品揭幕，不是一份传单。整块屏幕是漆黑的舞台，光只打在产品上，观众的注意力被逐屏牵引——一屏只讲一件事，一屏只揭一次幕。

核心理念：
- 纯黑舞台 (#000000)：没有卡片边框、没有装饰纹理，黑是无限深的背景，产品自己发光。留白即戏剧张力
- 一屏一产品一句话：每个视口只承载一个主张。滚动是叙事节拍，不是信息堆叠
- 逐帧揭幕 (scroll-scrub)：招牌技法。一个 sticky 满屏 canvas 随滚动播放 96 帧预渲染动画——产品旋转、拆解、点亮，滚动条就是播放头
- 巨字紧字距：Hero 标题用系统 SF 级无衬线，clamp 冲到 ~7rem，字距收紧 (-0.03em)，600 与 400 两档权重制造张力
- 唯一电蓝 (#2997FF)：全站只有一支强调色，用在链接、CTA、关键规格数字。其余全是黑、近白 (#F5F5F7)、中灰 (#86868B)
- 规格网格：技术参数用等宽对齐的大数字网格呈现，冷静、克制、可信

设计原则：
- 性能红线：逐帧序列用 webp 帧 + IntersectionObserver 懒加载，进视口才预载 96 张 Image；poster 先画防白屏；rAF 节流、一帧只读一次滚动位置，绝不 layout thrash
- 防 CLS：所有图与 canvas 显式 aspect-ratio；devicePixelRatio 感知但封顶 2 倍防内存爆炸
- 降级：prefers-reduced-motion 下跳过滚动绑定，静态渲染最终帧、callout 全部可见
- 无障碍：装饰 canvas 给 aria-hidden；关键信息永远在文字层，不烘焙进帧里

## 色彩与物理 Token
- **Primary**: `#000000`
- **Secondary**: `#F5F5F7`
- **Accent**: `#2997FF` · `#1D1D1F` · `#86868B`
- **typography**: `{"heading":"font-semibold text-[#F5F5F7] tracking-tight","body":"text-[#86868B] leading-relaxed","mono":"font-mono text-[#2997FF] uppercase tracking-[0.2em]","sizes":{"hero":"text-6xl md:text-8xl","h1":"text-5xl md:text-7xl","h2":"text-3xl md:text-5xl","h3":"t...`
- **border**: `{"width":"border","color":"border-white/10","radius":"rounded-2xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_2px_12px_rgba(0,0,0,0.6)]","md":"shadow-[0_12px_40px_rgba(0,0,0,0.7)]","lg":"shadow-[0_30px_80px_rgba(0,0,0,0.8)]","none":"shadow-none","hover":"hover:shadow-[0_18px_50px_rgba(41,151,255,0.25)]","focus":"focus-visible:ring-2 focus-visible:ring...`
- **spacing**: `{"section":"py-24 md:py-32","container":"px-6 md:px-8","card":"p-8","gap":{"sm":"gap-4","md":"gap-8","lg":"gap-12"}}`
- **colors**: `{"background":{"primary":"bg-black","secondary":"bg-[#1D1D1F]","accent":["bg-[#2997FF]"]},"text":{"primary":"text-[#F5F5F7]","secondary":"text-[#86868B]","muted":"text-white/40"},"button":{"primary":"bg-[#2997FF] text-white","secondary":"bg-[#1D1D1F] text-[#F5...`

## 必须遵循（MUST / Do）
- 纯黑 #000000 舞台，无边框无纹理，产品自己发光，留白即张力
- 一屏一产品一句话：每个视口只承载一个主张，滚动是叙事节拍
- 逐帧揭幕：sticky 满屏 canvas 随滚动播放 webp 帧序列，滚动条即播放头
- 帧序列进视口才懒加载（IntersectionObserver），poster 先画防白屏
- 巨字紧字距 hero：系统 SF 级无衬线，clamp ~7rem，tracking -0.03em
- 唯一电蓝 #2997FF 强调：链接/CTA/关键数字；其余黑、近白 #F5F5F7、中灰 #86868B
- 规格用大数字网格呈现，冷静克制可信；显式 aspect-ratio 防 CLS
- prefers-reduced-motion 下静态渲染最终帧、callout 全可见

## 风格红线（NEVER / Don't）
- 禁止多彩渐变或第二支强调色（唯一电蓝之外全是黑白灰）
- 禁止在滚动处理器里逐帧读 offsetTop / getBoundingClientRect（layout thrash）
- 禁止页面一载就预载全部 96 帧（必须 IO 懒加载，否则流量灾难）
- 禁止把关键信息烘焙进帧图里（帧可能没加载、reduced-motion 只显一帧）
- 禁止卡片边框、圆角装饰堆砌破坏纯黑舞台的无限深
- 禁止忽略 prefers-reduced-motion 与 devicePixelRatio 封顶
