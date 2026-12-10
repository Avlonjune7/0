# Mid-Century Modern（中世纪现代）

- **Slug**: `mid-century-modern`
- **类型**: visual · **分类**: retro
- **关键词**: 中世纪、原子时代、有机曲线、星芒、复古现代

## 定位与设计哲学
50年代原子时代设计美学，几何图案、有机曲线、饱和色彩。Eames椅、原子钟、星芒图案为灵感。

> 1950s Atomic Age design aesthetics with geometric patterns, organic curves, and saturated colors. Inspired by Eames chairs, atomic clocks, and starburst motifs.

Mid-Century Modern（中世纪现代主义）是20世纪40-60年代盛行的设计运动，诞生于战后乐观主义与太空时代的交汇点。它追求形式与功能的完美统一，相信好的设计应该服务于日常生活。

核心美学源自"有机现代主义"理念：几何形态与自然曲线的融合。椭圆、肾形、星芒、原子模型等图案反复出现，体现了那个时代对科学进步与自然和谐的双重信仰。

配色上偏爱饱和但不刺眼的暖色调——焦橙、芥末黄、橄榄绿、孔雀蓝——搭配奶油白和深炭灰的中性底色。这些颜色从自然界与现代材料中提取，既温暖又克制。

排版注重清晰与可读性，偏好无衬线字体，字重适中，间距宽松。标题往往采用大写加宽字距，正文则保持舒适的行高。

在界面设计中，Mid-Century Modern 强调留白、网格对齐与视觉层次。卡片和容器使用微妙的圆角（而非尖锐直角），阴影柔和克制，整体传达一种既复古又永不过时的优雅感。

## 色彩与物理 Token
- **Primary**: `#e8572a`
- **Secondary**: `#f5f0e1`
- **Accent**: `#2a6e5e` · `#c4a35a` · `#3d3d3d` · `#44628c`
- **typography**: `{"heading":"font-sans font-bold tracking-wide uppercase","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-5xl md:text-7xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-3xl","h3":"text-lg md:text-xl","body":"text-sm md:text-base","s...`
- **border**: `{"width":"border-2","color":"border-[#3d3d3d]","radius":"rounded-lg","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[2px_2px_0_#3d3d3d]","md":"shadow-[4px_4px_0_#3d3d3d]","lg":"shadow-[6px_6px_0_#3d3d3d]","none":"shadow-none","hover":"hover:shadow-[6px_6px_0_#3d3d3d]","focus":"focus:shadow-[0_0_0_3px_rgba(232,87,42,0.15)]","colored":{"orange":"shadow-[4px_4px_...`
- **spacing**: `{"section":"py-16 md:py-24 lg:py-32","container":"px-6 md:px-12 lg:px-20","card":"p-6 md:p-8","gap":{"sm":"gap-3 md:gap-4","md":"gap-5 md:gap-8","lg":"gap-8 md:gap-12"}}`
- **colors**: `{"background":{"primary":"bg-[#f5f0e1]","secondary":"bg-white","accent":["bg-[#e8572a]","bg-[#2a6e5e]","bg-[#c4a35a]"]},"text":{"primary":"text-[#3d3d3d]","secondary":"text-[#3d3d3d]/70","muted":"text-[#3d3d3d]/40"},"button":{"primary":"bg-[#e8572a] text-[#f5f...`

## 必须遵循（MUST / Do）
- 使用饱和暖色调 bg-[#e8572a] text-[#2a6e5e] 搭配奶油底 bg-[#f5f0e1]
- 使用中等圆角 rounded-lg rounded-xl 模拟有机曲线
- 使用宽松字距 tracking-wide tracking-wider 营造复古排版感
- 添加微妙柔和的阴影 shadow-md shadow-lg 增加层次
- 使用无衬线字体 font-sans 保持现代清晰感
- 保持充足留白 p-8 p-12 gap-8 让设计呼吸
- 使用 border-2 搭配风格色 border-[#e8572a] 强调几何结构
- 利用 grid 和 flexbox 实现对称均衡的布局

## 风格红线（NEVER / Don't）
- 禁止使用荧光色或霓虹色 bg-pink-500 text-cyan-400
- 禁止使用衬线字体 font-serif 或手写字体
- 禁止使用渐变背景 bg-gradient-to-r 破坏平面色块感
- 禁止密集排列内容，缺乏留白
- 禁止使用纯黑背景 bg-black
