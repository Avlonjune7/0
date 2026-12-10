# Luxe Lookbook（奢华画册）

- **Slug**: `luxe-lookbook`
- **类型**: visual · **分类**: expressive
- **关键词**: 奢华、时装、画册、高级定制、编辑排版、衬线、留白、瓷白、哑光金、极简奢侈、maison、lookbook

## 定位与设计哲学
时装屋数字旗舰的高级定制美学：瓷白底、墨黑字、一支哑光金；超大高对比 Didone 衬线做标题，通栏丝绸动态视频首屏，画册网格悬停揭图。留白即奢侈，克制即高级，数字如艺术品——像一家敢为一件大衣标价四千欧元的时装屋。

> The couture aesthetic of a fashion maison's digital flagship: a porcelain ground, ink-noir type, one muted gold; oversized high-contrast Didone serif display, a full-bleed silk-motion film hero, and a lookbook grid with hover image reveals. Absence is the luxury, restraint is the polish, numerals become art -- a house that charges four thousand euros for a coat.

奢华画册的信条：奢侈不是加法，是减法。真正的时装屋从不喧哗——它靠留白、靠克制、靠一件单品占满整屏来说话。数字旗舰就是一本会动的画册：图片是主角，文字是低语，金色只落在一处。

核心理念：
- 留白即奢侈：巨量负空间不是浪费，是底气。敢让一个标题独占半屏、敢让一张大衣照片四周全空，才像卖四千欧元的屋子
- 画册是叙事：lookbook 不是商品陈列，是一季的故事。每张竖幅肖像按顺序铺陈，悬停缓缓揭开，像翻动纸质画册
- 动态如丝绸不似烟花：首屏丝绸流动的循环视频给静态页面注入呼吸，但运动必须慢、必须无缝，是绸缎垂落不是特效炸裂
- 一支哑光金：整站唯一强调色是 #9A7B4F 哑光金——落在 kicker、hairline 焦点、单个 CTA。多一处就俗
- 数字即艺术：超大高对比 Didone 衬线（Playfair Display）把标题和编号当版画来排，字重靠字体本身的粗细对比，不靠 bold
- 编辑式克制：全站方角、hairline 细线（1px #141210/20）分栏、大写字母 0.3em 字距的标签。任何圆角、阴影、渐变都会拉低身价

设计原则：
- 性能红线：视频海报帧作 LCP（AVIF 优先），preload="none"，进视口才静音自动播、离屏暂停；显式宽高比防 CLS
- 降级：prefers-reduced-motion / Save-Data 只显海报静帧，给播放按钮
- 图片：竖幅 4:5 肖像用 <picture> AVIF+WebP，懒加载 + 显式宽高比；悬停只用 transform/opacity（scale 1.04 + 说明上浮）
- 排版层级：Didone 衬线做展示，中性无衬线做正文与标签；正文行高宽松，标签全大写宽字距

## 色彩与物理 Token
- **Primary**: `#141210`
- **Secondary**: `#F7F5F1`
- **Accent**: `#9A7B4F` · `#E8E3DB` · `#6B6259`
- **typography**: `{"heading":"font-serif text-[#141210] tracking-tight","body":"text-[#6B6259] leading-relaxed","mono":"uppercase tracking-[0.3em] text-[#9A7B4F] text-xs","sizes":{"hero":"text-6xl md:text-8xl","h1":"text-5xl md:text-7xl","h2":"text-3xl md:text-5xl","h3":"text-x...`
- **border**: `{"width":"border","color":"border-[#141210]/20","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-none","lg":"shadow-[0_30px_80px_-40px_rgba(20,18,16,0.35)]","none":"shadow-none","hover":"hover:shadow-none","focus":"focus-visible:ring-1 focus-visible:ring-[#9A7B4F]/60","colored":{}}`
- **spacing**: `{"section":"py-24 md:py-40","container":"px-6 md:px-10","card":"p-8","gap":{"sm":"gap-6","md":"gap-10","lg":"gap-16"}}`
- **colors**: `{"background":{"primary":"bg-[#F7F5F1]","secondary":"bg-[#E8E3DB]","accent":["bg-[#9A7B4F]"]},"text":{"primary":"text-[#141210]","secondary":"text-[#6B6259]","muted":"text-[#141210]/50"},"button":{"primary":"bg-[#141210] text-[#F7F5F1]","secondary":"bg-transpa...`

## 必须遵循（MUST / Do）
- 瓷白底 #F7F5F1 + 墨黑字 #141210 + 唯一哑光金 #9A7B4F 强调
- 超大高对比 Didone 衬线（Playfair Display）做标题，clamp() 最大可到 ~8rem
- 巨量留白：让单个标题或一张竖幅照片独占大半屏
- 画册网格：4:5 竖幅肖像用 <picture> AVIF+WebP，悬停 scale(1.04) 缓慢揭图 + 说明上浮
- 视频首屏海报优先：poster AVIF 作 LCP，preload=none，进视口才静音自动播、离屏暂停
- hairline 细线（1px #141210/20）分栏，全站方角（rounded-none）
- 大写标签 0.3em 字距，中性无衬线做正文与标签，衬线只做展示
- prefers-reduced-motion / Save-Data 下不自动播、显海报静帧

## 风格红线（NEVER / Don't）
- 禁止圆角、阴影、渐变（任何一处都拉低身价，改用方角与 hairline）
- 禁止把金色用在多处（唯一强调色只落在 kicker / 焦点 / 单个 CTA）
- 禁止用 font-bold 造字重（粗细来自 Didone 衬线本身的对比）
- 禁止拥挤排版（留白是奢侈，密集是廉价）
- 禁止视频作 LCP 依赖或省略海报（首屏白屏、LCP 爆炸）
- 禁止快速 / 跳变的花哨动效（动态是丝绸垂落，不是特效炸裂）
