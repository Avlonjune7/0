# Constructivism（构成主义）

- **Slug**: `constructivism`
- **类型**: visual · **分类**: retro
- **关键词**: 构成主义、苏联、海报、几何、宣传、对角线

## 定位与设计哲学
苏联构成主义海报风格，强烈的红黑配色、对角线构图、几何块面、宣传性排版。

> Soviet Constructivist poster style with bold red-and-black color schemes, diagonal compositions, geometric planes, and agitprop typography.

构成主义（Constructivism）起源于1910年代的俄国先锋派艺术运动，在1920-30年代的苏联达到高峰。它主张"艺术为社会服务"，将视觉设计视为传达信息和动员大众的工具。

构成主义的核心视觉语言包括：强烈的对角线构图、几何块面的碰撞、红与黑的高对比配色。这些元素共同构建出一种充满能量与紧迫感的视觉体验，观者无法忽视。

排版在构成主义中扮演关键角色。文字不仅是内容载体，更是构图元素。大号粗体标题常以对角线或竖排方式出现，字重差异极端——超大标题与小号正文形成戏剧性对比。

配色严格受限：苏维埃红（#cc0000）、纯黑（#1a1a1a）和泛黄纸色（#f2e8d5）构成基本三色。金色和棕色作为点缀，暗示革命时期的印刷工艺与陈旧纸张。

在现代界面设计中，构成主义风格适合需要强烈视觉冲击的场景。倾斜的色块、硬边几何、大胆排版——这些元素让页面像一张革命海报，每个元素都在大声呼喊。

## 色彩与物理 Token
- **Primary**: `#cc0000`
- **Secondary**: `#f2e8d5`
- **Accent**: `#1a1a1a` · `#d4a843` · `#8b4513` · `#1a1a1a`
- **typography**: `{"heading":"font-sans font-black uppercase tracking-widest","body":"font-sans font-bold","mono":"font-mono font-bold","sizes":{"hero":"text-6xl md:text-8xl lg:text-9xl","h1":"text-4xl md:text-6xl","h2":"text-2xl md:text-4xl","h3":"text-xl md:text-2xl","body":"...`
- **border**: `{"width":"border-4","color":"border-[#1a1a1a]","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[2px_2px_0_#1a1a1a]","md":"shadow-[4px_4px_0_#1a1a1a]","lg":"shadow-[6px_6px_0_#1a1a1a]","none":"shadow-none","hover":"hover:shadow-[2px_2px_0_#1a1a1a]","focus":"focus:shadow-[0_0_0_2px_#cc0000]","colored":{"red":"shadow-[4px_4px_0_#cc0000]","gol...`
- **spacing**: `{"section":"py-12 md:py-20 lg:py-28","container":"px-6 md:px-12 lg:px-16","card":"p-0","gap":{"sm":"gap-2 md:gap-3","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#f2e8d5]","secondary":"bg-[#cc0000]","accent":["bg-[#1a1a1a]","bg-[#d4a843]","bg-[#8b4513]"]},"text":{"primary":"text-[#1a1a1a]","secondary":"text-[#f2e8d5]","muted":"text-[#8b4513]"},"button":{"primary":"bg-[#cc0000] text-[#f2e8d...`

## 必须遵循（MUST / Do）
- 使用红黑高对比配色 bg-[#cc0000] text-[#1a1a1a] 搭配泛黄底 bg-[#f2e8d5]
- 使用对角线和倾斜元素 -rotate-6 rotate-3 skew-x-3
- 使用超粗字体 font-black text-6xl uppercase 制造视觉冲击
- 使用尖锐直角 rounded-none 保持几何硬边
- 使用硬边阴影 shadow-[4px_4px_0_#1a1a1a] 模拟版画效果
- 保持极端字重对比——大标题与小正文的戏剧性差异
- 使用 border-4 border-[#1a1a1a] 强调块面分割
- 利用 transform 和 rotate 制造动态对角线构图

## 风格红线（NEVER / Don't）
- 禁止使用柔和圆角 rounded-lg rounded-xl rounded-full
- 禁止使用柔和渐变 bg-gradient-to-r
- 禁止使用过多颜色——严格控制在红、黑、泛黄纸色三色体系
- 禁止使用柔和字重 font-light font-normal
- 禁止使用大面积留白削弱紧迫感
- 禁止使用曲线和有机形状
