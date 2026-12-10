# Witchcore（巫术核心）

- **Slug**: `witchcore`
- **类型**: visual · **分类**: expressive
- **关键词**: 巫术、神秘、塔罗、月相、水晶、符文、暗黑

## 定位与设计哲学
神秘学美学风格，塔罗牌、月相符号、水晶与草药元素。深紫色调搭配金色神秘符文，暗色背景上闪烁的星尘效果。

> Occult aesthetic style with tarot cards, moon phase symbols, crystals, and herbal elements. Deep purple tones paired with golden mystical runes and shimmering stardust effects on dark backgrounds.

Witchcore（巫术核心）设计灵感源自神秘学、塔罗牌与自然魔法传统，通过深邃的暗紫色调与闪烁的金色符文，构建一个充满仪式感与神秘力量的视觉世界。

核心理念：
- 神秘氛围：以深紫与午夜黑为基底，营造幽暗而深邃的空间感
- 符文装饰：金色符文与月相符号作为核心装饰元素，赋予界面仪式感
- 星尘质感：背景中散布微光粒子效果，如同星空中的尘埃闪烁
- 自然魔法：草药绿与紫水晶色作为辅助色，连接自然与超自然的桥梁

设计语言融合了中世纪炼金术手稿、维多利亚时期占卜美学与现代暗色界面设计。每一个交互元素都应如同施展咒语般具有仪式感——按钮如同激活符文，卡片如同翻开塔罗牌，输入框如同铭刻预言。

适合场景：神秘学应用、塔罗占卜平台、水晶疗愈商店、暗黑美学博客、独立游戏界面。

## 色彩与物理 Token
- **Primary**: `#4a1942`
- **Secondary**: `#0d0b14`
- **Accent**: `#c9a74e` · `#7b68ae` · `#3d8b6e` · `#6bc15e`
- **typography**: `{"heading":"font-serif tracking-wider uppercase","body":"font-serif","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":...`
- **border**: `{"width":"border","color":"border-[#c9a74e]/30","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_2px_8px_rgba(13,11,20,0.6)]","md":"shadow-[0_4px_16px_rgba(13,11,20,0.7)]","lg":"shadow-[0_8px_30px_rgba(13,11,20,0.8)]","none":"shadow-none","hover":"hover:shadow-[0_0_25px_rgba(201,167,78,0.2)]","focus":"focus:shadow-[0_0_15px_rgba(201,167,7...`
- **spacing**: `{"section":"py-16 md:py-24","container":"px-4 md:px-8","card":"p-8","gap":{"sm":"gap-4","md":"gap-6","lg":"gap-8"}}`
- **colors**: `{"background":{"primary":"bg-[#0d0b14]","secondary":"bg-[#4a1942]","accent":["bg-[#c9a74e]","bg-[#7b68ae]","bg-[#3d8b6e]"]},"text":{"primary":"text-[#c9a74e]","secondary":"text-[#7b68ae]","muted":"text-[#c9a74e]/50"},"button":{"primary":"bg-[#4a1942] text-[#c9...`

## 必须遵循（MUST / Do）
- 背景使用深紫至午夜黑渐变 bg-gradient-to-b from-[#4a1942] to-[#0d0b14]
- 金色符文文字 text-[#c9a74e] 搭配微光效果 [text-shadow:0_0_8px_rgba(201,167,78,0.4)]
- 边框使用金色半透明 border border-[#c9a74e]/30 hover:border-[#c9a74e]/60
- 卡片背景使用 bg-[#0d0b14]/80 backdrop-blur-sm 营造朦胧感
- 星尘背景效果使用 radial-gradient 微光点缀
- 使用衬线字体 font-serif 搭配 tracking-wider 增加仪式感
- 交互元素悬停时增强金色光芒 hover:shadow-[0_0_20px_rgba(201,167,78,0.3)]
- 使用紫水晶色 text-[#7b68ae] 作为次要信息色

## 风格红线（NEVER / Don't）
- 禁止使用明亮白色或浅灰色背景
- 禁止使用高饱和度的霓虹色（如 cyan、lime）
- 禁止使用圆润可爱的设计元素（如 rounded-full 按钮）
- 禁止使用现代无衬线字体作为主标题
- 禁止使用欢快明亮的渐变（如粉蓝、粉紫渐变）
- 禁止使用扁平化设计语言，所有元素需有层次与深度
