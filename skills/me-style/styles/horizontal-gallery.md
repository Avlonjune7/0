# Horizontal Gallery（横滚画廊）

- **Slug**: `horizontal-gallery`
- **类型**: layout · **分类**: minimal
- **关键词**: 横滚、画廊、策展、白盒、作品集、留白

## 定位与设计哲学
白盒美术馆式的横向滚动作品集布局，无边框大图沿水平展线依次排开，留白即展墙，编号与极细图注还原策展语言，观看是一场步行。

> A white-cube, curator-style portfolio layout. Borderless large images line up along a horizontal snap-scroll rail; whitespace acts as the gallery wall, numbered hairline captions echo museum labels, and viewing becomes a walk.

Horizontal Gallery（横滚画廊）把网页想象成一座白盒美术馆（White Cube）：观看不是向下刷信息流，而是沿着一条展线向前步行，每一步停在一件作品正前方。

核心理念：
- 留白即展墙：#FCFCFA 的画廊白不是空缺，而是作品之间的呼吸与静默，间距本身就是策展决定
- 横向即展线：overflow-x-auto 加 scroll-snap 让滚动变成步行，每件作品都被 snap 停驻在观看者面前
- 作品即主角：无边框、无阴影、无圆角，任何容器装饰都不得与作品争夺注意力
- 图注即策展：No. 01 的编号与极细大写图注，用博物馆墙签（wall label）的语气交代作者、媒介与年代

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#1A1A1A`
- **Secondary**: `#FCFCFA`
- **Accent**: `#A85A3A` · `#8A8A85` · `#E8E6E1` · `#2E2E2C`
- **typography**: `{"heading":"font-serif font-light tracking-wide","body":"font-sans font-light","mono":"font-mono","sizes":{"hero":"text-5xl md:text-6xl lg:text-7xl","h1":"text-4xl md:text-5xl","h2":"text-3xl md:text-4xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base...`
- **border**: `{"width":"border","color":"border-[#E8E6E1]","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-none","lg":"shadow-none","none":"shadow-none","hover":"shadow-none","focus":"ring-1 ring-[#1A1A1A]","colored":{}}`
- **spacing**: `{"section":"py-20 md:py-28 lg:py-36","container":"px-6 md:px-12 lg:px-20","card":"p-0","gap":{"sm":"gap-8","md":"gap-12 md:gap-16","lg":"gap-16 md:gap-24"}}`
- **colors**: `{"background":{"primary":"bg-[#FCFCFA]","secondary":"bg-[#E8E6E1]","accent":["bg-[#A85A3A]","bg-[#1A1A1A]"]},"text":{"primary":"text-[#1A1A1A]","secondary":"text-[#2E2E2C]","muted":"text-[#8A8A85]"},"button":{"primary":"bg-[#1A1A1A] text-[#FCFCFA] hover:bg-[#2...`

## 必须遵循（MUST / Do）
- 画廊条带使用 overflow-x-auto snap-x snap-mandatory，每件作品 shrink-0 snap-start
- 作品图一律 rounded-none 无边框无阴影，object-cover 填充 aspect-[4/5] 或 aspect-[3/2]
- 每件作品配编号 No. 01 / Fig. 01，图注用 text-xs uppercase tracking-[0.2em] text-[#8A8A85] 置于图外下方
- 分割线全部是 hairline：border-t border-[#E8E6E1]，永远只有 1px
- 作品之间保持巨大水平留白 gap-16 md:gap-24，条带首尾留出展墙边距 px-6 md:px-20
- 章节标题作为条带首格并 sticky left-0 bg-[#FCFCFA]，伴随横滚始终在场
- 标题使用 font-serif font-light tracking-wide，正文 sans 浅色，层级靠字号与字距而非加粗
- 隐藏横滚滚动条（scrollbar-width: none 与 ::-webkit-scrollbar display: none），用细线进度和箭头代替

## 风格红线（NEVER / Don't）
- 禁止给作品图加阴影、圆角或边框（作品必须像直接挂在展墙上一样干净）
- 禁止把文字压在作品图上，图注只能出现在图外下方
- 禁止在横滚条带内混排竖向瀑布流或多行网格
- 禁止厚重边框 border-2 及以上，一切线条保持 hairline
- 禁止花哨背景：渐变墙、纹理墙、大面积色块都不允许出现在展墙上
- 禁止高饱和多色装饰，点缀色只允许赤陶 #A85A3A 少量出现
