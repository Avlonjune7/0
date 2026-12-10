# Paper Craft（纸艺手作）

- **Slug**: `paper-craft`
- **类型**: visual · **分类**: expressive
- **关键词**: 纸艺、剪纸、手作、层叠、阴影、创意、质感

## 定位与设计哲学
纸艺与剪纸风格，层叠纸张效果、柔和阴影暗示深度、手作质感边缘。适合儿童品牌、教育产品、创意工作室。

> Paper craft and paper-cut style with layered paper effects, soft shadows suggesting depth, and handmade textured edges. Ideal for children's brands, educational products, and creative studios.

Paper Craft（纸艺手作）的设计灵感来自剪纸艺术、折纸和手工拼贴。通过层叠的纸张效果、柔和的投影和不规则的手作边缘，创造出温暖、有触感的视觉体验。

核心理念：
- 纸张层叠：通过多层阴影和微妙的偏移创造出真实的纸张堆叠感
- 手作质感：边缘略带不规则感，避免过于数字化的精确
- 柔和色彩：使用纸张般温暖的底色搭配明快但不刺眼的彩色纸片
- 深度暗示：通过阴影方向和强度传达前后层次关系

这个风格刻意回避数字世界的冷硬精确感，转而拥抱手工制作的温度。每一个 UI 元素都应该看起来像是用彩色纸张裁剪、折叠和粘贴而成的——按钮是一张凸起的纸片，卡片是堆叠的纸层，输入框是在纸上裁切出的凹槽。

适合场景：儿童教育应用、手工创意商店、幼儿园网站、创意工作室作品集、DIY 教程平台。

## 色彩与物理 Token
- **Primary**: `#e85d75`
- **Secondary**: `#fdf6ee`
- **Accent**: `#5cb8a5` · `#f5c040` · `#6b7fb5` · `#81a7e2`
- **typography**: `{"heading":"font-bold","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-7xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"text-xs"}}`
- **border**: `{"width":"border-2","color":"border-[#e0d8cc]","radius":"rounded-xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[2px_2px_0px_rgba(0,0,0,0.06)]","md":"shadow-[4px_4px_0px_rgba(0,0,0,0.08)]","lg":"shadow-[6px_6px_0px_rgba(0,0,0,0.1)]","none":"shadow-none","hover":"hover:shadow-[5px_5px_0px_rgba(0,0,0,0.12)]","focus":"focus:shadow-[0_0_0_3px_rgba(232,93,117,0...`
- **spacing**: `{"section":"py-12 md:py-20","container":"px-4 md:px-8","card":"p-6","gap":{"sm":"gap-4","md":"gap-6","lg":"gap-8"}}`
- **colors**: `{"background":{"primary":"bg-[#fdf6ee]","secondary":"bg-white","accent":["bg-[#e85d75]","bg-[#5cb8a5]","bg-[#f5c040]","bg-[#6b7fb5]"]},"text":{"primary":"text-[#2d2d2d]","secondary":"text-[#666666]","muted":"text-[#b0a898]"},"button":{"primary":"bg-[#e85d75] t...`

## 必须遵循（MUST / Do）
- 背景使用纸白色 bg-[#fdf6ee] 或柔和暖白
- 卡片使用纸张阴影 shadow-[4px_4px_0px_rgba(0,0,0,0.08)] 模拟凸起效果
- 按钮使用偏移阴影 shadow-[3px_3px_0px_rgba(0,0,0,0.1)] 模拟纸片凸起
- 使用圆润但不完美的圆角 rounded-xl 搭配微旋转 rotate-[1deg]
- 色块使用明快的纸艺色 bg-[#e85d75]、bg-[#5cb8a5]、bg-[#f5c040]
- 文字使用深色 text-[#2d2d2d] 搭配手写感字体或圆润无衬线字体
- 层叠效果使用多个 div 带 absolute 定位和不同阴影深度
- 悬停时微微抬起 hover:-translate-y-1 hover:shadow-[5px_5px_0px_rgba(0,0,0,0.12)]
- 多层卡片在 hover 时让底层纸片向不同角度散开（Layer Separation）
- 按钮和卡片位移时，阴影偏移距离同步增大，强调纸片离开桌面的厚度
- 输入框 focus 使用更深 inset 阴影模拟纸板切口（Cutout Depth）

## 风格红线（NEVER / Don't）
- 禁止使用深色/黑色背景
- 禁止使用发光效果或霓虹阴影
- 禁止使用金属质感或玻璃拟态
- 禁止使用过于精确的直角边缘（看起来太数字化）
- 禁止使用高饱和度的荧光色
- 禁止使用渐变发光效果
- 禁止使用弹簧回弹曲线（纸片轻但不橡胶）
- 禁止层叠纸片在 hover 时完全同向运动（会丢失手工剥离感）
