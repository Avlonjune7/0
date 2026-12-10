# Retro Vintage（复古怀旧风）

- **Slug**: `retro-vintage`
- **类型**: visual · **分类**: retro
- **关键词**: 复古、怀旧、老式、手工、咖啡馆、独立、文艺

## 定位与设计哲学
怀旧复古的设计风格，老式排版、复古色调、手工质感元素。适合咖啡馆、复古品牌、独立杂志、音乐厂牌。

> Nostalgic retro design style with vintage typography, retro color tones, and handcrafted texture elements. Ideal for cafes, vintage brands, indie magazines, and music labels.

Retro Vintage 风格从20世纪中期的设计美学中汲取灵感，通过复古排版、做旧纹理和怀旧色调创造温暖的时光感。

核心理念：
- 时光沉淀：设计带有岁月的温度和故事
- 手工温度：避免过于数字化的冷感
- 经典永恒：使用经过时间检验的设计元素
- 文化底蕴：传达历史感和文化认同

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#8b4513`
- **Secondary**: `#f5e6d3`
- **Accent**: `#c94c4c` · `#2e4a3f` · `#d4a373` · `#816904`
- **typography**: `{"heading":"font-serif uppercase tracking-widest","body":"font-serif","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-7xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-3xl","h3":"text-lg md:text-xl","body":"text-sm md:text-base","small":...`
- **border**: `{"width":"border-2","color":"border-[#8b4513]","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_2px_4px_rgba(139,69,19,0.1)]","md":"shadow-[0_4px_8px_rgba(139,69,19,0.15)]","lg":"shadow-[0_8px_16px_rgba(139,69,19,0.2)]","none":"shadow-none","hover":"hover:shadow-[0_4px_12px_rgba(139,69,19,0.2)]","focus":"focus:shadow-[0_2px_8px_rgba(139,...`
- **spacing**: `{"section":"py-14 md:py-24 lg:py-32","container":"px-6 md:px-10 lg:px-16","card":"p-6 md:p-8","gap":{"sm":"gap-3 md:gap-5","md":"gap-5 md:gap-8","lg":"gap-8 md:gap-12"}}`
- **colors**: `{"background":{"primary":"bg-[#f5e6d3]","secondary":"bg-[#e8d5c0]","accent":["bg-[#c94c4c]","bg-[#2e4a3f]","bg-[#d4a373]"]},"text":{"primary":"text-[#8b4513]","secondary":"text-[#f5e6d3]","muted":"text-[#8b4513]/60"},"button":{"primary":"bg-[#8b4513] text-[#f5...`

## 必须遵循（MUST / Do）
- 使用复古色调 sepia, amber, brown 系列
- 背景添加纸张纹理或做旧效果
- 使用 serif 字体或复古无衬线字体
- 边框使用 border-2 或 border-4 的粗边框
- 添加装饰性边框元素（角花、分隔线）
- 使用老式排版风格（大写标题、字间距）
- 图片添加做旧滤镜 sepia brightness-90
- Antique Stillness: zero `scale` or `translate-y` — old paper lies flat, it does not float or bounce
- Ink & Oxidation: hover slightly darkens background (`hover:bg-[#eedbc2]`) and deepens text (`group-hover:text-[#5c2e0a]`) — simulating paper yellowing and ink settling over decades
- Slow Passage of Time: all transitions use `duration-700 ease-in-out` — historical materials change slowly, never use `duration-150` or faster
- Corner Reveal: decorative corner ornaments use `opacity-30 group-hover:opacity-100 transition-opacity duration-700` — historical details emerge slowly as readers lean in

## 风格红线（NEVER / Don't）
- 禁止使用现代渐变效果
- 禁止使用霓虹/高饱和度颜色
- 禁止使用极简/扁平的现代设计语言
- 禁止使用过于圆润的圆角
- 禁止使用玻璃态效果
- 禁止使用动效过多的交互
- 禁止使用任何 `scale` 或 `translate-y` 动画（Antique Stillness — 旧纸张不会浮起或弹跳）
- 禁止使用 `duration-150` 或更快的过渡（Slow Passage — 氧化是地质过程，不是点击事件）
- 禁止 hover 时引入新的饱和颜色（只能加深现有的复古色调，不能替换为现代色）
