# Op Art（欧普艺术）

- **Slug**: `op-art`
- **类型**: visual · **分类**: expressive
- **关键词**: 光学、幻觉、视觉、运动感、几何、黑白、振动

## 定位与设计哲学
光学艺术运动风格，利用几何图案制造视觉幻象和运动感。黑白对比为核心，辅以振动色彩对。

> Op Art movement style that uses geometric patterns to create optical illusions and a sense of motion. Black-and-white contrast at its core, supplemented by vibrating color pairs.

Op Art（光学艺术）兴起于1960年代，以Bridget Riley和Victor Vasarely为代表。它利用精密的几何图案在二维平面上制造运动、振动和深度的视觉幻象，挑战观者的感知系统。

Op Art的核心在于"视觉张力"：当黑与白以特定频率和角度交替排列时，人眼会产生运动错觉。同心圆、棋盘格、莫尔条纹、渐变线条——这些看似简单的元素经过精密计算后，能让静止的画面"活"起来。

配色上，Op Art以纯黑与纯白的极端对比为基础。当需要色彩时，选择"振动色彩对"——红与蓝、黄与紫——这些互补色并置时会在视网膜上产生振荡效应，让观者感到不安定的能量。

在界面设计中，Op Art风格需要克制使用。大面积的光学图案容易造成视觉疲劳，因此通常作为局部装饰或背景纹理出现，搭配大面积留白和清晰的信息层次。

排版追求极简与几何感：无衬线字体、均匀字重、严格网格对齐。文字本身不应与光学图案竞争注意力，而是作为图案海洋中的"安全岛"——清晰、稳定、可读。

## 色彩与物理 Token
- **Primary**: `#000000`
- **Secondary**: `#ffffff`
- **Accent**: `#ff3300` · `#0066ff` · `#ffcc00` · `#5e6d00`
- **typography**: `{"heading":"font-sans font-bold uppercase tracking-[0.3em]","body":"font-sans font-medium","mono":"font-mono","sizes":{"hero":"text-6xl md:text-8xl lg:text-9xl","h1":"text-4xl md:text-6xl","h2":"text-2xl md:text-4xl","h3":"text-xl md:text-2xl","body":"text-sm ...`
- **border**: `{"width":"border-2","color":"border-black","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-[4px_4px_0_#000000]","lg":"shadow-[6px_6px_0_#000000]","none":"shadow-none","hover":"hover:shadow-[4px_4px_0_#000000]","focus":"focus:shadow-[4px_4px_0_#000000]","colored":{"red":"shadow-[4px_4px_0_#ff3300]","blue":"shadow-[4px...`
- **spacing**: `{"section":"py-16 md:py-28 lg:py-36","container":"px-6 md:px-12 lg:px-20","card":"p-8","gap":{"sm":"gap-2 md:gap-4","md":"gap-4 md:gap-8","lg":"gap-8 md:gap-12"}}`
- **colors**: `{"background":{"primary":"bg-white","secondary":"bg-black","accent":["bg-[#ff3300]","bg-[#0066ff]","bg-[#ffcc00]"]},"text":{"primary":"text-black","secondary":"text-white","muted":"text-black/50"},"button":{"primary":"bg-black text-white","secondary":"bg-white...`

## 必须遵循（MUST / Do）
- 使用纯黑白高对比 bg-black text-white bg-white text-black
- 使用几何图案元素——同心圆、条纹、棋盘格作为装饰
- 使用振动色彩对作为点缀 text-[#ff3300] bg-[#0066ff] text-[#ffcc00]
- 使用极简无衬线字体 font-sans font-medium
- 使用严格网格对齐 grid grid-cols-* items-center justify-center
- 保持大面积留白平衡光学图案的视觉强度
- 使用 border-2 border-black 强调几何线条
- 使用 rounded-none 保持锐利的几何边缘
- 卡片使用 group 类，hover 时内部同心圆装饰触发旋转：group-hover:animate-[spin_4s_linear_infinite]（Illusion Generation，静止几何变为动态错觉）
- hover 时内容区整体黑白反转：hover:bg-black hover:text-white transition-colors duration-150（Harsh Strobe，极端对撞）
- 标题在 group-hover 时施加透视扭曲：group-hover:-skew-x-12 transition-transform duration-150（Warp & Distort，空间错觉）
- active 状态瞬间切换为警示红：active:bg-[#ff3300] active:border-[#ff3300]（Brutal Action，刺目光爆）

## 风格红线（NEVER / Don't）
- 禁止在大面积使用密集光学图案导致视觉疲劳
- 禁止使用柔和渐变 bg-gradient-to-r 削弱对比度
- 禁止使用柔和阴影 shadow-sm shadow-md 破坏平面感
- 禁止使用圆角 rounded-lg rounded-xl rounded-full
- 禁止使用衬线字体 font-serif
- 禁止使用超过两种强调色，保持黑白为主体
- 禁止使用半透明或模糊效果 opacity-50 backdrop-blur
- 禁止 hover 时使用平滑渐变过渡（必须是黑白硬切，duration-100 或 duration-150）
- 禁止光学图案在 hover 时保持静止（旋转或动效是制造错觉的来源，静止则丧失 Op Art 精髓）
- 禁止 active 状态使用平滑过渡颜色（警示红应为瞬间闪现，非渐变）
