# Oversized Typography（超大字体排版）

- **Slug**: `oversized-typography`
- **类型**: visual · **分类**: expressive
- **关键词**: 超大字体、巨字排版、作品集、fluid typography、clamp、marquee

## 定位与设计哲学
2026 年作品集网站头号趋势——文字即布局。姓名与标题以视口级 fluid clamp() 巨字充当 hero 和视觉主体，图像退居次要，黑白底色配唯一国际橙强调。

> The defining portfolio trend of 2026: type IS the layout. Names and headlines become viewport-scale heroes via fluid clamp() sizing, imagery recedes to accents, and a single international orange cuts through near-black on warm white.

超大字体排版把文字从"信息载体"升格为"版面本身"。当一个名字被放大到占据整个视口，它不再需要配图、装饰或卡片来证明自己——字重、字距和留白就是全部的视觉语言。

核心理念：
- 文字即布局：hero 不是"标题 + 配图"，而是一个 text-[clamp(3rem,12vw,10rem)] 的巨字本身。图像最多作为小尺寸点缀出现在角落
- 流体而非断点：字号用 clamp(min, vw, max) 随视口连续缩放，任何屏幕上巨字都顶满宽度，而不是在断点间跳变
- 压缩产生张力：font-black 配 tracking-tighter 和 leading-[0.85]，让笔画几乎相触，行与行咬合成一个黑色块面
- 双声部对比：视口级巨字负责情绪，font-mono uppercase tracking-widest 的小号标注负责信息——两个极端之间不允许存在中间字号
- 一种颜色的克制：近黑 #0A0A0A 与暖白 #FAFAF8 承担 95% 的画面，国际橙 #FF4D00 只在关键动作和悬停时刻出现，因稀缺而锋利

设计原则：
- 巨大留白是巨字的呼吸空间，section 之间用 py-24 以上的间距和 hairline 细线分隔
- 左对齐为主，让巨字左缘形成强悍的垂直轴线；居中只留给 marquee 滚动字条
- outline 文字（-webkit-text-stroke）作为 hover 反转或次要行处理，制造实心与空心的节奏
- 巨大章节序号（01 / 02 / 03）既是导航又是装饰，用序号的秩序感对冲字号的野性

## 色彩与物理 Token
- **Primary**: `#0A0A0A`
- **Secondary**: `#FAFAF8`
- **Accent**: `#FF4D00` · `#71717A` · `#E4E4E7` · `#18181B`
- **typography**: `{"heading":"font-black uppercase tracking-tighter leading-[0.85]","body":"font-sans text-sm leading-relaxed","mono":"font-mono uppercase tracking-widest","sizes":{"hero":"text-[clamp(3rem,12vw,10rem)]","h1":"text-[clamp(2.5rem,8vw,6rem)]","h2":"text-[clamp(2re...`
- **border**: `{"width":"border","color":"border-[#0A0A0A]/15","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-none","lg":"shadow-none","none":"shadow-none","hover":"shadow-none","focus":"shadow-none","colored":{}}`
- **spacing**: `{"section":"py-16 md:py-24 lg:py-32","container":"px-4 md:px-8 lg:px-12","card":"py-8 md:py-10","gap":{"sm":"gap-4","md":"gap-8","lg":"gap-16"}}`
- **colors**: `{"background":{"primary":"bg-[#FAFAF8]","secondary":"bg-[#0A0A0A]","accent":["bg-[#FF4D00]","bg-[#18181B]"]},"text":{"primary":"text-[#0A0A0A]","secondary":"text-[#71717A]","muted":"text-[#71717A]/70"},"button":{"primary":"bg-[#0A0A0A] text-[#FAFAF8] hover:bg-...`

## 必须遵循（MUST / Do）
- 标题使用 fluid 字号 text-[clamp(3rem,12vw,10rem)]，随视口连续缩放顶满宽度
- 巨字统一 font-black uppercase tracking-tighter leading-[0.85]，行间几乎咬合
- 导航、标注、元信息使用 font-mono text-xs uppercase tracking-widest 小号等宽字
- 章节配巨大序号（01 / 02 / 03），用 text-[clamp(2rem,6vw,5rem)] font-black 展示
- 配色只用近黑 #0A0A0A + 暖白 #FAFAF8 + 唯一强调色国际橙 #FF4D00
- hover 用下划线（underline underline-offset-8 decoration-2）或文字变橙，而非阴影
- outline 空心字用 -webkit-text-stroke 做 hover 反转或次要行
- 区块之间用 border-t border-[#0A0A0A]/15 hairline 细线和 py-24 级留白分隔
- 加入 marquee 无限滚动字条作为动态排版元素

## 风格红线（NEVER / Don't）
- 禁止任何渐变背景或渐变文字（bg-gradient-*），只允许实色
- 禁止圆角卡片堆砌，最大只允许 rounded-none 或 rounded-sm
- 禁止任何投影（shadow-*），层次只靠字号、字重和留白建立
- 禁止引入第二种强调色，橙色 #FF4D00 之外不得出现彩色
- 禁止用装饰性图标代替文字表达，箭头等符号只作为文字的从属
- 禁止居中的小字号标题——标题要么巨大要么左对齐，不存在温和的中间态
