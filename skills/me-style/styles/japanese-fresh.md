# Japanese Fresh（日系清新风）

- **Slug**: `japanese-fresh`
- **类型**: visual · **分类**: minimal
- **关键词**: 日系、清新、淡雅、轻量、简约、治愈、生活

## 定位与设计哲学
以Ma (间) 留白哲学、侘寂美学和极致呼吸感为核心，通过发丝级边框、植物线描装饰和极简温暖中性色，营造沉静治愈的设计体验。

> Centered on Ma (space) philosophy, wabi-sabi aesthetics, and extreme breathing room, using hairline borders, botanical line-drawing accents, and minimal warm neutral colors to create a serene, healing design experience.

Japanese Fresh embodies Ma (space between) and wabi-sabi (beauty in imperfection). Design is not about what you add, but what you allow to breathe.

Core principles:
- Ma (間): Intentional, generous whitespace is the primary design element. Sections use py-32+ to create profound breathing room between content
- Wabi-sabi: Embrace subtle imperfection -- asymmetric layouts, slightly off-center elements, and organic rather than rigid alignment
- Hairline Borders: All borders are 0.5-1px maximum, using warm neutral colors like #d4d4cf at 30-40% opacity
- Natural Textures: Subtle linen/paper grain texture backgrounds reference natural materials (washi paper, unbleached cotton)
- Botanical Accents: Single delicate line-drawn botanical SVG elements per section -- one branch, one leaf, never crowded
- Bottom-line Inputs: Inputs use only a bottom border line, floating labels, no surrounding frame
- No Shadows: Forms exist without shadow; they float in whitespace by their own presence

## 色彩与物理 Token
- **Primary**: `#64b5f6`
- **Secondary**: `#fafaf8`
- **Accent**: `#98d8c8` · `#ffb7c5` · `#b8d4e3` · `#b0cdf3`
- **typography**: `{"heading":"font-sans font-extralight text-[#4a5568] tracking-wide","body":"font-sans font-light text-[#6b7280] leading-relaxed","mono":"font-mono","sizes":{"hero":"text-3xl md:text-5xl lg:text-6xl","h1":"text-2xl md:text-4xl","h2":"text-xl md:text-2xl","h3":"...`
- **border**: `{"width":"border","color":"border-[#d4d4cf]","radius":"rounded-xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-[0_1px_3px_rgba(0,0,0,0.03)]","lg":"shadow-[0_2px_6px_rgba(0,0,0,0.04)]","none":"shadow-none","hover":"hover:shadow-[0_2px_8px_rgba(0,0,0,0.05)]","focus":"focus:shadow-[0_0_0_2px_rgba(100,181,246,0.08)]","colored":{"blue":"shad...`
- **spacing**: `{"section":"py-24 md:py-32 lg:py-40","container":"px-8 md:px-12 lg:px-20","card":"p-8 md:p-10","gap":{"sm":"gap-4 md:gap-6","md":"gap-8 md:gap-12","lg":"gap-12 md:gap-20"}}`
- **colors**: `{"background":{"primary":"bg-[#fafaf8]","secondary":"bg-white","accent":["bg-[#64b5f6]","bg-[#98d8c8]","bg-[#ffb7c5]","bg-[#b8d4e3]"]},"text":{"primary":"text-[#4a5568]","secondary":"text-[#7a8a9e]","muted":"text-[#b0b8c4]"},"button":{"primary":"bg-[#64b5f6]/9...`

## 必须遵循（MUST / Do）
- Use extreme whitespace (py-32, py-40) between sections -- Ma is the primary design tool
- Use only hairline borders (border with opacity-30, never border-2)
- Include one delicate botanical SVG line drawing per major section
- Use font-extralight/font-light exclusively for all text
- Keep inputs as bottom-line only with floating labels
- Use warm neutral border color #d4d4cf instead of harsh gray
- Apply asymmetric element placement for wabi-sabi character
- Use transition duration-500 for slow, meditative interactions
- Use weightless hover feedback (subtle lift + transparent tint) instead of heavy depth

## 风格红线（NEVER / Don't）
- Never use bold or heavy font weights (font-bold, font-semibold)
- Never use uppercase text -- it is too aggressive for this aesthetic
- Never use border-2 or thicker -- only hairline borders
- Never use visible shadows (shadow-lg/xl) -- elements float without weight
- Never use dark or black backgrounds
- Never use sharp corners (rounded-none) -- always gentle rounded-lg/xl
- Never crowd sections together -- maintain extreme breathing room
- Never use fast, abrupt interaction transitions under 200ms
