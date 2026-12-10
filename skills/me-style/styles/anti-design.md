# Anti-Design（反设计）

- **Slug**: `anti-design`
- **类型**: visual · **分类**: expressive
- **关键词**: brutalism、anti-design、raw、experimental、bold、punk、rebellious

## 定位与设计哲学
故意打破传统UI规范的粗野主义实验风格，极粗边框、高饱和色彩与不规则排版

> An experimental brutalist style that deliberately breaks traditional UI conventions, with ultra-thick borders, high-saturation colors, and irregular typography.

Anti-Design deliberately breaks every UI convention. Where traditional design seeks harmony, Anti-Design seeks visual conflict.

Core principles:
- Ultra-thick black borders (4-8px) on every element
- Sharp corners only (border-radius: 0) - nothing is ever rounded
- High-saturation primary colors: red, blue, yellow, magenta, cyan, green
- Rotated text and elements at odd angles (-3deg to 5deg)
- Dramatically mixed font sizes within the same section
- Asymmetric, uneven borders (thicker on right/bottom)
- Intentional visual conflict between adjacent elements
- Hard offset shadows only - no soft shadows ever

## 色彩与物理 Token
- **Primary**: `#000000`
- **Secondary**: `#FFFFFF`
- **Accent**: `#FF0000` · `#0000FF` · `#FFFF00` · `#FF00FF` · `#00FFFF` · `#00FF00`
- **typography**: `{"heading":"font-black uppercase","body":"font-bold text-sm","mono":"font-mono font-bold","sizes":{"hero":"text-5xl md:text-7xl lg:text-9xl","h1":"text-4xl md:text-6xl","h2":"text-3xl md:text-5xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small...`
- **border**: `{"width":"border-4","color":"border-black","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[4px_4px_0_#000]","md":"shadow-[8px_8px_0_#000]","lg":"shadow-[12px_12px_0_#000]","none":"shadow-none","hover":"hover:shadow-[12px_12px_0_#000]","focus":"focus:shadow-[4px_4px_0_#0000FF]","colored":{"red":"shadow-[8px_8px_0_#FF0000]","blue":"shad...`
- **spacing**: `{"section":"py-12 md:py-20 lg:py-28","container":"px-4 md:px-8 lg:px-12","card":"p-6","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-white","secondary":"bg-[#FFFF00]","accent":["bg-[#FF0000]","bg-[#0000FF]","bg-[#FF00FF]","bg-[#00FF00]"]},"text":{"primary":"text-black","secondary":"text-black/80","muted":"text-gray-500"},"button":{"primary":"bg-[#FF0000] text-wh...`

## 必须遵循（MUST / Do）
- Use ultra-thick black borders (4-8px) on everything
- Use sharp corners only (border-radius: 0)
- Apply high-saturation primary colors (red, blue, yellow, magenta)
- Rotate text and elements at odd angles (-3deg to 5deg)
- Mix font sizes dramatically within the same section
- Use asymmetric, uneven borders (thicker on right/bottom)
- Create intentional visual conflict between adjacent elements
- Use hard offset shadows only (e.g., shadow-[8px_8px_0_#000])
- Use font-black weight and uppercase for emphasis
- Use aggressive hover states with abrupt color flips and border jumps
- Break alignment on interaction using translate/rotate/size shifts
- Prefer transition-none or linear timing for raw feedback

## 风格红线（NEVER / Don't）
- Don't use rounded corners of any kind
- Don't use subtle or muted colors
- Don't use consistent spacing or alignment
- Don't use drop shadows or soft shadows
- Don't use gradients (flat colors only)
- Don't make things pretty or harmonious
- Don't use backdrop-blur or translucency
- Don't use smooth polished easing (ease-in-out, spring, bounce)
