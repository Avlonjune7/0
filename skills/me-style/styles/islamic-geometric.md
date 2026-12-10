# Islamic Geometric（伊斯兰几何）

- **Slug**: `islamic-geometric`
- **类型**: visual · **分类**: expressive
- **关键词**: 伊斯兰、几何、镶嵌、阿拉伯、花纹、纹理

## 定位与设计哲学
伊斯兰几何纹理设计风格，精密的几何镶嵌图案、阿拉伯式花纹、金色与深蓝的经典配色。

> Islamic geometric pattern design style with precise tessellation patterns, arabesque motifs, and the classic pairing of gold and deep blue.

伊斯兰几何艺术是人类文明中最精密的装饰体系之一，跨越千年仍令人叹服。它基于严格的数学原理——正多边形的镶嵌（tessellation）、星形多角图案、阿拉伯式卷草纹——构建出无限延展的视觉宇宙。

核心哲学在于"统一中的多样"（Unity in Multiplicity）。简单的几何元素通过旋转、对称和重复，生成令人目眩的复杂图案。这种"从简单到复杂"的过程被视为对造物之美的冥想。

配色遵循经典的波斯-阿拉伯传统：深蓝（lapis lazuli，青金石色）为基底，金色（gilding，镀金）为点缀，象牙白为呼吸空间。翠绿和深红作为辅助色出现在特定区域，增加层次与深度。

在排版上，伊斯兰几何风格偏好优雅且有分量的字体。标题使用中等字重的无衬线字体，搭配适度的字距，传达庄重与精致。正文保持舒适的行高和行距。

界面设计中，几何镶嵌图案通常作为边框装饰、分隔线或背景纹理出现，而非覆盖整个画面。核心是"框架感"——精美的几何边框围绕内容区域，如同清真寺穹顶的马赛克镶嵌围绕中央空间。

## 色彩与物理 Token
- **Primary**: `#1a3a5c`
- **Secondary**: `#f5ecd7`
- **Accent**: `#c9a74e` · `#2d7d46` · `#8b2332` · `#6bc15e`
- **typography**: `{"heading":"font-sans font-semibold tracking-wide","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-5xl md:text-7xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-3xl","h3":"text-lg md:text-xl","body":"text-sm md:text-base","small":...`
- **border**: `{"width":"border-2","color":"border-[#c9a74e]","radius":"rounded-lg","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_2px_4px_rgba(201,167,78,0.1)]","md":"shadow-[0_4px_12px_rgba(201,167,78,0.15)]","lg":"shadow-[0_8px_24px_rgba(201,167,78,0.2)]","none":"shadow-none","hover":"hover:shadow-[0_6px_20px_rgba(201,167,78,0.25)]","focus":"focus:shadow-[0_0_0_3px_rgb...`
- **spacing**: `{"section":"py-16 md:py-28 lg:py-36","container":"px-6 md:px-12 lg:px-20","card":"p-8","gap":{"sm":"gap-3 md:gap-4","md":"gap-5 md:gap-8","lg":"gap-8 md:gap-12"}}`
- **colors**: `{"background":{"primary":"bg-[#1a3a5c]","secondary":"bg-[#f5ecd7]","accent":["bg-[#c9a74e]","bg-[#2d7d46]","bg-[#8b2332]"]},"text":{"primary":"text-[#f5ecd7]","secondary":"text-[#1a3a5c]","muted":"text-[#c9a74e]/60"},"button":{"primary":"bg-[#c9a74e] text-[#1a...`

## 必须遵循（MUST / Do）
- 使用深蓝金色经典配色 bg-[#1a3a5c] text-[#c9a74e] 搭配象牙白 bg-[#f5ecd7]
- 使用几何镶嵌图案作为边框和装饰元素
- 使用对称布局 text-center items-center justify-center
- 使用优雅的边框装饰 border-2 border-[#c9a74e]
- 保持庄重的字体风格 font-sans font-semibold tracking-wide
- 使用微妙的金色阴影 shadow-[0_4px_12px_rgba(201,167,78,0.2)]
- 利用 rounded-lg 或 rounded-xl 营造拱形感
- 保持充足留白让几何装饰呼吸
- 交互动效保持对称扩张与金色辉光，避免无序位移

## 风格红线（NEVER / Don't）
- 禁止使用荧光色或霓虹色 bg-pink-500 text-cyan-400
- 禁止使用不对称的混乱布局
- 禁止使用极简无装饰的设计——适度装饰是核心
- 禁止使用手写或卡通字体
- 禁止使用纯黑背景 bg-black（使用深蓝代替）
- 禁止密集堆叠内容，缺乏结构分隔
- 禁止弹跳式 spring 动效，保持庄重稳定
