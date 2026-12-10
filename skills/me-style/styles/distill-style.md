# Distill Style（学术科普风）

- **Slug**: `distill-style`
- **类型**: visual · **分类**: minimal
- **关键词**: 学术、科普、边注、引用、图表、衬线正文、研究者主页、Distill

## 定位与设计哲学
以 Distill.pub 为原型的学术科普设计语言：窄列 serif 正文承载论证，边注承载旁白，图表突破版心承载证据。适合科普博客、研究者主页与学术型作品集。

> An academic explainer aesthetic modeled on Distill.pub: a narrow serif column carries the argument, sidenotes carry the asides, and figures break the measure to carry the evidence. Built for science blogs, researcher homepages, and scholarly portfolios.

学术科普风是"论文排版的网页化"：把期刊三百年攒下的排版严谨，翻译成网页原生的呼吸感。

核心理念：
- 论证优先：一切视觉决策服务于论证的可读与可信，装饰是噪音
- 窄列即尊重：正文列宽锁定约 42rem（65-75 字符），这是眼睛完成一次换行扫视的舒适极限
- 三层信息带宽：正文承载主线论证，边注承载旁白与出处，突破版心的图表承载证据
- 引用即链接：编号上标引用是学术写作的超链接原型，在网页上两者合一
- 色彩即语义：墨灰负责陈述，学术蓝只指向可点击与被引用之物，图表橙只强调数据

设计原则：
- 层级靠排版建立：字号、字重、间距和 hairline 细线完成全部层级，不借助色块与阴影
- 图表是一等公民：figure 允许突破正文列宽居中展开，配编号图注（图 1：）说明来源与结论
- 元信息仪式感：作者、机构、日期、DOI 组成 byline 信息块，hairline 分隔，像论文首页一样可信
- 表格用 booktabs 语法：上下粗横线加表头细线，无竖线无斑马纹
- 克制的交互：hover 只做下划线与浅灰底，转场不超过 200ms，禁止一切炫技动效

## 色彩与物理 Token
- **Primary**: `#1F2933`
- **Secondary**: `#FFFFFF`
- **Accent**: `#2A7AE2` · `#E4572E` · `#6B7280` · `#F3F4F6`
- **typography**: `{"heading":"font-serif font-semibold text-[#1F2933] tracking-tight","body":"font-serif text-[#1F2933] leading-[1.75]","mono":"font-mono text-[#6B7280] text-sm","sizes":{"hero":"text-3xl md:text-4xl lg:text-5xl","h1":"text-3xl md:text-4xl","h2":"text-2xl md:tex...`
- **border**: `{"width":"border","color":"border-[#E5E7EB]","radius":"rounded-md","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-sm","md":"shadow-sm","lg":"shadow-sm","none":"shadow-none","hover":"hover:shadow-sm","focus":"focus:shadow-none","colored":{}}`
- **spacing**: `{"section":"py-12 md:py-16","container":"px-4 md:px-6","card":"p-5 md:p-6","gap":{"sm":"gap-2","md":"gap-4","lg":"gap-8"}}`
- **colors**: `{"background":{"primary":"bg-white","secondary":"bg-[#F3F4F6]","accent":["bg-[#2A7AE2]","bg-[#E4572E]","bg-[#F3F4F6]","bg-[#1F2933]"]},"text":{"primary":"text-[#1F2933]","secondary":"text-[#6B7280]","muted":"text-[#9CA3AF]"},"button":{"primary":"bg-[#1F2933] t...`

## 必须遵循（MUST / Do）
- 正文使用 font-serif 窄列 max-w-[42rem] mx-auto，行高 leading-[1.75]
- 边注 sidenote：大屏 xl:absolute 悬浮到右缘的小号灰字（text-xs text-[#6B7280]），小屏折叠为内联浅灰块 bg-[#F3F4F6]
- 编号引用使用上标 <sup>[1]</sup>，学术蓝 text-[#2A7AE2]，页脚给出对应参考文献
- figure 突破版心：max-w-4xl mx-auto 居中，figcaption 用 text-[13px] text-[#6B7280] 并以「图 N：」开头
- 分割一律用 hairline：border-t border-[#E5E7EB]，粗细不超过 1px
- 学术蓝 #2A7AE2 仅用于链接、引用与关键强调；数据强调只用图表橙 #E4572E
- 作者信息块 byline：作者/机构/日期/DOI 组成 hairline 分隔的元信息网格，标签用小号大写字距 tracking-[0.12em]
- 表格用 booktabs 风：border-t-2 border-b-2 border-[#1F2933] 上下横线 + 表头细线，无竖线
- 标题 font-serif font-semibold text-[#1F2933]，层级靠字号与留白而非颜色

## 风格红线（NEVER / Don't）
- 禁止任何渐变 bg-gradient-*（论文没有渐变，证据不需要滤镜）
- 禁止重阴影：最多 shadow-sm，杜绝 shadow-lg/shadow-2xl 与彩色阴影
- 禁止大圆角：最多 rounded-md，正文与图表容器优先直角
- 禁止正文全宽铺满：正文列宽不得超过 42rem，全宽只属于突破版心的图表
- 禁止多彩装饰与大面积色块：色彩只服务于信息，不服务于气氛
- 禁止 sans-serif 正文：正文必须衬线，无衬线只用于 UI 控件标签与元信息
- 禁止表格竖线与斑马纹底色（booktabs 的两条横线已经足够）
