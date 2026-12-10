# Impressionist Oil（油画印象派风）

- **Slug**: `impressionist-oil`
- **类型**: visual · **分类**: retro
- **关键词**: 油画、印象派、笔触、光影、莫奈、色彩、画布

## 定位与设计哲学
受莫奈、雷诺阿等印象派大师启发，大胆的笔触纹理、斑驳光影、点彩色彩和温暖的画布质感，呈现如油画般的浓郁视觉体验。

> Inspired by Impressionist masters like Monet and Renoir, featuring bold brushstroke textures, dappled light effects, pointillist colors, and warm canvas textures for a rich, oil-painting visual experience.

油画印象派风格汲取19世纪法国印象派绘画的精髓，强调光影变化和色彩的即兴表达。

核心理念：
- 斑驳光影：使用 multiple radial-gradient 叠加模拟阳光穿过树叶的斑驳效果
- 笔触纹理：通过 repeating-linear-gradient 以不同角度叠加创造画布上可见的笔触
- 厚涂堆叠：layered box-shadow（0_3px_0 色块 + blur shadow）模拟颜料的厚实体积感
- 画布质感：温暖的米白底色 #f5f0e1 配以 feTurbulence 织纹滤镜
- 色彩调和：暖橙 #e8a87c、朱红 #c0392b、深蓝 #2c3e50、青绿 #1abc9c、金光 #f5d88a

## 色彩与物理 Token
- **Primary**: `#e8a87c`
- **Secondary**: `#f5f0e1`
- **Accent**: `#c0392b` · `#2c3e50` · `#1abc9c` · `#f5d88a`
- **typography**: `{"heading":"font-serif font-bold tracking-wide","body":"font-serif","mono":"font-mono","sizes":{"hero":"text-5xl md:text-7xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"...`
- **border**: `{"width":"border","color":"border-[#e8a87c]/25","radius":"rounded-lg","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_2px_0_rgba(192,57,43,0.10),0_3px_8px_rgba(232,168,124,0.15)]","md":"shadow-[0_3px_0_rgba(192,57,43,0.12),0_5px_16px_rgba(232,168,124,0.20)]","lg":"shadow-[0_4px_0_rgba(192,57,43,0.15),0_8px_24px_rgba(44,62,80,0.12)]","none":"shadow-none","hove...`
- **spacing**: `{"section":"py-14 md:py-20 lg:py-28","container":"px-6 md:px-10 lg:px-14","card":"p-6 md:p-8","gap":{"sm":"gap-4 md:gap-5","md":"gap-5 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#f5f0e1]","secondary":"bg-[#ede5d0]","accent":["bg-[#e8a87c]/15","bg-[#c0392b]/10","bg-[#1abc9c]/10","bg-[#f5d88a]/10"]},"text":{"primary":"text-[#2c3e50]","secondary":"text-[#e8a87c]","muted":"text-[#2c3e50]/45"},"button":{"prima...`

## 必须遵循（MUST / Do）
- 使用温暖的画布色 bg-[#f5f0e1] 作为背景
- 按钮使用 linear-gradient 模拟颜料管挤出的渐变质感
- 使用 layered box-shadow（实色底部 + 模糊扩散）模拟厚涂阴影
- 卡片使用 repeating-linear-gradient 作为背景纹理模拟笔触方向
- 添加 radial-gradient 光斑叠加模拟斑驳光影
- 采用粗体衬线字体 font-serif font-bold 表达艺术感
- 边角使用 rounded-lg 保持柔和的画布边缘
- 按钮 hover:brightness-110 hover:contrast-125（颜料在阳光下闪耀）
- 按钮 active:translate-y-[3px]（与 4px 实色阴影配合产生按压陷入感）
- 卡片使用 group 类，笔触底划线从 w-16 扩展至 group-hover:w-24（duration-500）
- focus:ring-2 focus:ring-[#e8a87c] focus:ring-offset-2 focus:ring-offset-[#f5f0e1]

## 风格红线（NEVER / Don't）
- 禁止使用纯平色块（应有纹理感和渐变）
- 禁止使用霓虹色或荧光色
- 禁止使用等宽字体（font-mono）
- 禁止使用大写文字（uppercase）
- 禁止按钮缺少 active:translate-y-[3px]（实色阴影不做陷入感 = 按钮失真）
- 禁止 focus:ring 缺少 focus:ring-offset-[#f5f0e1]（画布色背景下焦点环需与元素分离）
- 禁止动画 duration 低于 300ms（印象派节奏是缓慢流动的）
