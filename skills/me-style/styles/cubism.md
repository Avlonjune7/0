# Cubism（立体主义）

- **Slug**: `cubism`
- **类型**: visual · **分类**: expressive
- **关键词**: 立体主义、毕加索、几何、碎片、多视角、棱角、大地色

## 定位与设计哲学
毕加索和布拉克的立体主义运动，几何碎片化构图、多视角叠加、棱角分明的形状与沉稳的大地色调。

> The Cubism movement of Picasso and Braque, featuring geometric fragmented compositions, multi-perspective overlays, angular shapes, and subdued earth-tone palettes.

Cubism（立体主义）是20世纪最具革命性的艺术运动之一，由毕加索和布拉克于1907年前后开创。它彻底打破了文艺复兴以来的单点透视传统，用几何碎片和多视角叠加重新定义了视觉表达。

核心理念：
- 几何碎片化：将物体分解为基本几何形状——三角形、矩形、不规则多边形
- 多视角叠加：同一画面呈现物体的多个角度，打破单一视点的限制
- 大地色调：棕色、赭石、灰蓝的沉稳配色，源自分析立体主义时期的克制用色
- 棱角与张力：通过锐利的边缘和不对称构图创造视觉张力

在数字设计中，立体主义风格适用于艺术画廊、创意机构、文化活动和高端品牌。它传达的是知性、前卫和对传统的挑战精神。

设计时应注重几何元素的层叠与交错，通过不同角度的平面暗示深度，而非使用传统的透视或阴影。色彩克制但构图大胆，这是立体主义的核心矛盾与魅力所在。

## 色彩与物理 Token
- **Primary**: `#5c4033`
- **Secondary**: `#e8dcc8`
- **Accent**: `#8b7355` · `#3d5c6e` · `#9b3d25` · `#647f53`
- **typography**: `{"heading":"font-bold uppercase tracking-widest","body":"font-sans text-[#5c4033]/80","mono":"font-mono text-sm","sizes":{"hero":"text-5xl md:text-7xl lg:text-8xl","h1":"text-4xl md:text-5xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body":"text-...`
- **border**: `{"width":"border-2","color":"border-[#5c4033]","radius":"rounded-sm","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[3px_3px_0px_#5c4033]","md":"shadow-[6px_6px_0px_#5c4033]","lg":"shadow-[8px_8px_0px_#5c4033]","none":"shadow-none","hover":"hover:shadow-[3px_3px_0px_#8b7355]","focus":"focus:shadow-[3px_3px_0px_#9b3d25]","colored":{"sienna":"shadow-[6px_6px_0px...`
- **spacing**: `{"section":"py-12 md:py-20 lg:py-28","container":"px-6 md:px-12 lg:px-16","card":"p-5 md:p-6","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#e8dcc8]","secondary":"bg-[#ddd0b8]","accent":["bg-[#5c4033]","bg-[#3d5c6e]","bg-[#9b3d25]"]},"text":{"primary":"text-[#5c4033]","secondary":"text-[#8b7355]","muted":"text-[#5c4033]/50"},"button":{"primary":"bg-[#5c4033] text-[#e8...`

## 必须遵循（MUST / Do）
- 使用棱角分明的几何形状，多采用 skew 和 rotate 变换
- 主色调使用大地色系 #5c4033 和 #e8dcc8
- 边框使用粗线条 border-2 搭配深色边框色
- 圆角使用小值 rounded 或 rounded-sm，保持棱角感
- 卡片和容器使用不对称布局和倾斜角度
- 通过 z-index 和重叠元素模拟多视角效果
- 文字使用 font-bold 和 uppercase 强调几何感
- 使用 clip-path 或 transform 创造碎片化视觉
- 交互反馈保持硬朗：hover/active 以 1-4px 平移和阴影位移为主，duration 控制在 150-200ms

## 风格红线（NEVER / Don't）
- 禁止使用柔和的渐变或模糊效果
- 禁止使用霓虹色或荧光色
- 禁止使用对称居中的传统布局
- 禁止使用圆形或有机曲线形状
- 禁止使用轻薄的细线边框 border
- 禁止使用过于柔和的阴影
- 禁止使用弹簧回弹、漂浮循环或大幅缩放动效（如 hover:scale-110）
