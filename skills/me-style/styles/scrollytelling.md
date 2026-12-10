# Scrollytelling（滚动叙事）

- **Slug**: `scrollytelling`
- **类型**: layout · **分类**: expressive
- **关键词**: 滚动叙事、数据故事、步进、揭示、长报道、sticky

## 定位与设计哲学
滚动就是叙事进度条。一块 sticky 画布钉在视口中央，文字步骤逐段划过时触发画布状态切换——数字跳动、图形变形、图层点亮。信息随阅读进度一帧帧揭示，像纽约时报的数据长报道。

> Scrolling is the narrative timeline. A sticky canvas pins to the viewport while text steps trigger discrete state changes — numbers count, shapes morph, layers light up, revealing the story frame by frame like a data feature.

滚动叙事的信条：滚动不是浏览，是播放。当读者向下滚动，他们不是在翻页，而是在推动一条时间线——每个滚动位置对应故事的一帧，sticky 画布是舞台，文字步骤是旁白。

核心理念：
- 滚动即进度条：页面高度就是故事时长。读者用滚动速度控制自己的节奏，快进或倒带都由他们
- sticky 画布 + 步进文字：一块可视化钉在视口（position: sticky），文字段落（steps）在其上滚动；每个 step 进入视口时用 IntersectionObserver 切换画布状态
- 一次一个焦点：每一步只揭示一个新信息——一个数字、一条线、一个高亮。信息过载会毁掉叙事张力
- 状态是离散的：画布在有限的几个明确状态间切换（step 0/1/2/3…），不是连续 scrub。离散状态更好读、更好维护、无障碍更友好
- 数据是主角：图表、地图、数字动画是内容本身，不是插图。排版服务于让数据说话
- 克制的调色：深底 + 一支主强调（信号蓝 #2F6FED）+ 一支对比警示色（朱红 #E8503A），多了就乱

设计原则：
- 性能红线：画布状态用 transform/opacity 过渡，绝不在 scroll 事件里重算布局；IntersectionObserver 触发，不是 scroll 监听里读 offsetTop
- 无障碍红线：prefers-reduced-motion 下过渡瞬时完成（无补间），所有 step 文字始终可读，画布终态可访问；阅读顺序 = DOM 顺序
- 移动端：sticky 画布置顶或占半屏，文字在下方；绝不让画布挤掉文字
- 数字诚实：计数动画只是呈现，真实数值必须在 DOM 里可被读屏和搜索引擎读到

## 色彩与物理 Token
- **Primary**: `#0E1116`
- **Secondary**: `#F7F5F0`
- **Accent**: `#2F6FED` · `#E8503A` · `#1C2530`
- **typography**: `{"heading":"font-bold text-[#F7F5F0] tracking-tight","body":"text-[#F7F5F0]/70 leading-relaxed","mono":"font-mono text-[#2F6FED] uppercase tracking-widest","sizes":{"hero":"text-5xl md:text-7xl","h1":"text-4xl md:text-5xl","h2":"text-3xl md:text-4xl","h3":"tex...`
- **border**: `{"width":"border","color":"border-white/10","radius":"rounded-md","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_1px_2px_rgba(0,0,0,0.4)]","md":"shadow-[0_4px_16px_rgba(0,0,0,0.5)]","lg":"shadow-[0_16px_48px_rgba(0,0,0,0.6)]","none":"shadow-none","hover":"hover:shadow-[0_8px_28px_rgba(47,111,237,0.25)]","focus":"focus-visible:ring-2 focus-visible:ring-[#...`
- **spacing**: `{"section":"py-20 md:py-28","container":"px-6 md:px-8","card":"py-4 pl-6","gap":{"sm":"gap-4","md":"gap-8","lg":"gap-12"}}`
- **colors**: `{"background":{"primary":"bg-[#0E1116]","secondary":"bg-[#1C2530]","accent":["bg-[#2F6FED]"]},"text":{"primary":"text-[#F7F5F0]","secondary":"text-[#F7F5F0]/70","muted":"text-[#F7F5F0]/45"},"button":{"primary":"bg-[#2F6FED] text-white","secondary":"bg-[#1C2530...`

## 必须遵循（MUST / Do）
- 深底 #0E1116 + 暖白文字 #F7F5F0，营造数据长报道的沉浸感（也可反相：浅底深字）
- 一块 sticky 画布 position: sticky; top: 0; height: 100vh 钉在视口，文字 steps 在其上滚动
- 用 IntersectionObserver 监听每个 step 进入视口，切换画布到对应离散状态
- 每一步只揭示一个焦点：一个数字、一条线、一个高亮层
- 数字用 count-up 动画呈现，但真实数值写进 DOM 供读屏/SEO
- 画布状态过渡只用 transform/opacity，时长 0.5-0.8s ease-out
- 主强调信号蓝 #2F6FED 指示当前焦点，朱红 #E8503A 只用于对比/警示
- step 文字块之间留足空白（每块至少 60-80vh），给读者思考与画布过渡的时间
- prefers-reduced-motion 下过渡瞬时、计数直接显终值，阅读顺序不变

## 风格红线（NEVER / Don't）
- 禁止在 scroll 事件里读 offsetTop/getBoundingClientRect 做连续 scrub（卡顿）——用 IntersectionObserver 触发离散状态
- 禁止一步塞多个新信息（叙事张力崩塌）
- 禁止画布状态改布局属性（top/width/height）——只用 transform/opacity
- 禁止让计数动画成为唯一数值来源（读屏/SEO 读不到）
- 禁止移动端画布挤掉文字
- 禁止超过两个强调色
- 禁止省略 prefers-reduced-motion 瞬时降级
