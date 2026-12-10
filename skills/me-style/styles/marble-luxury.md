# Marble Luxury（大理石奢华）

- **Slug**: `marble-luxury`
- **类型**: visual · **分类**: modern
- **关键词**: 大理石、奢华、金色、高端、纹理、精致、品牌

## 定位与设计哲学
大理石纹理与金色装饰的高端设计风格，白色大理石质感背景、金色线条分隔、黑色文字。适合奢侈品牌、酒店、高端地产。

> High-end design style with marble textures and gold accents, featuring white marble-textured backgrounds, gold line separators, and black text. Ideal for luxury brands, hotels, and premium real estate.

大理石奢华（Marble Luxury）设计风格源自高端建筑和室内设计的材质美学。大理石自古罗马时代起便是权力、财富和永恒之美的象征，其天然纹理中的灰色脉络与温暖白色基底形成了独一无二的视觉韵律。

在数字设计中，大理石奢华风格追求"克制的奢华"——不是金碧辉煌的铺张，而是通过精致的材质暗示和恰到好处的金色点缀传达高端品质感。白色大理石 #f8f6f3 作为背景基底，比纯白更温暖、更有质感；纯黑 #1a1a1a 用于文字，形成极致的可读性对比。

核心理念：
- 材质暗示：通过微妙的 radial-gradient 和 linear-gradient 叠加模拟大理石纹理的色差和脉络
- 金色克制：古金色 #c9a96e 仅用于分隔线、边框和关键装饰，绝不大面积使用
- 极致留白：大量 padding 和 margin 营造呼吸感，信息密度低但每个元素都精心放置
- 字体优雅：纤细或常规字重的衬线字体传达奢华品牌的从容与自信

大理石奢华风格适合高端酒店官网、奢侈品牌展示、精品地产、高级珠宝和高端美容品牌等需要传达品质感和exclusivity的场景。

设计关键：克制是奢华的最高表达。金色越少，越显珍贵。空间越多，越显从容。

## 色彩与物理 Token
- **Primary**: `#1a1a1a`
- **Secondary**: `#f8f6f3`
- **Accent**: `#c9a96e` · `#8a7968` · `#e8e0d6` · `#85bd73`
- **typography**: `{"heading":"font-serif tracking-wide","body":"font-serif leading-relaxed","mono":"font-serif text-xs tracking-[0.3em] uppercase","sizes":{"hero":"text-5xl md:text-7xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body":"t...`
- **border**: `{"width":"border","color":"border-[#c9a96e]/20","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_1px_10px_rgba(0,0,0,0.03)]","md":"shadow-[0_2px_20px_rgba(0,0,0,0.04)]","lg":"shadow-[0_4px_30px_rgba(0,0,0,0.06)]","none":"shadow-none","hover":"hover:shadow-[0_4px_30px_rgba(0,0,0,0.06)]","focus":"focus:shadow-none","colored":{}}`
- **spacing**: `{"section":"py-20 md:py-32 lg:py-40","container":"px-6 md:px-12 lg:px-20","card":"p-10 md:p-12","gap":{"sm":"gap-4 md:gap-6","md":"gap-6 md:gap-10","lg":"gap-10 md:gap-16"}}`
- **colors**: `{"background":{"primary":"bg-[#f8f6f3]","secondary":"bg-[#1a1a1a]","accent":["bg-[#c9a96e]","bg-[#8a7968]","bg-[#e8e0d6]"]},"text":{"primary":"text-[#1a1a1a]","secondary":"text-[#c9a96e]","muted":"text-[#8a7968]"},"button":{"primary":"bg-[#1a1a1a] text-[#f8f6f...`

## 必须遵循（MUST / Do）
- 使用大理石白 bg-[#f8f6f3] 作为主背景底色
- 使用纯黑 text-[#1a1a1a] 作为主要文字颜色
- 使用古金色 border-[#c9a96e] 作为分隔线和细边框装饰
- 大量留白：py-20 以上的 section 间距，px-12 以上的容器内边距
- 使用衬线字体 font-serif 并保持较细字重（font-normal 或 font-light 视觉感）
- 使用 tracking-[0.2em] 以上的字母间距营造奢华排版感
- 使用 1px 细线分隔：border-t border-[#c9a96e]/30 作为优雅分隔
- 微妙的 hover 过渡效果 duration-500 以上，缓慢而从容

## 风格红线（NEVER / Don't）
- 禁止使用饱和度高的霓虹色或荧光色
- 禁止使用粗边框（border-4 以上）
- 禁止使用硬偏移阴影（shadow-[Npx_Npx_0px]）
- 禁止使用全大写粗体（font-black uppercase）的激进排版
- 禁止使用密集的信息布局或小间距
- 禁止使用卡通、手绘或粗犷的视觉元素
- 禁止使用纯白 bg-white（应使用更温暖的 #f8f6f3）
