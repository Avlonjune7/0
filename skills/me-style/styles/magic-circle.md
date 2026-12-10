# Magic Circle（魔法阵风）

- **Slug**: `magic-circle`
- **类型**: visual · **分类**: expressive
- **关键词**: 魔法阵、符文、神秘、奇幻、光效、几何、魔法

## 定位与设计哲学
同心圆环嵌套体系、六芒星几何核心、符文铭文沿圆路径排列、生命之花神圣几何、金色辉光辐射与炼金术符号交织的奇幻视觉风格。

> A fantasy visual style featuring concentric nested ring systems, hexagram geometric cores, runic inscriptions along circular paths, Flower of Life sacred geometry, golden radiant glow, and interwoven alchemical symbols.

Magic Circle draws from the arcane tradition of geometric summoning circles, weaving precision geometry with radiant light effects.

Core principles:
- Concentric ring system: multiple nested circles of varying thickness, dash patterns, and colors
- Hexagram/pentagram central figures: overlapping triangles as primary structural motifs
- Runic inscription borders: text-like marks arranged along circular paths
- Sacred geometry patterns: Flower of Life, Metatron's Cube as background textures
- Rotating ring animation: slow counter-rotating rings suggesting arcane machinery
- Golden center radiation: warm glow emanating from the center of compositions
- Alchemical symbols: fire, water, air, earth triangles at intersection points

## 色彩与物理 Token
- **Primary**: `#1e1b4b`
- **Secondary**: `#0a0920`
- **Accent**: `#fbbf24` · `#e2e8f0` · `#818cf8` · `#56ed40`
- **typography**: `{"heading":"font-serif font-bold tracking-wide","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-4xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"t...`
- **border**: `{"width":"border","color":"border-[#fbbf24]/15","radius":"rounded-sm","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_0_10px_rgba(251,191,36,0.1)]","md":"shadow-[0_0_20px_rgba(251,191,36,0.2)]","lg":"shadow-[0_0_30px_rgba(251,191,36,0.3)]","none":"shadow-none","hover":"hover:shadow-[0_0_30px_rgba(251,191,36,0.4)]","focus":"focus:shadow-[0_0_15px_rgba(251,191,...`
- **spacing**: `{"section":"py-14 md:py-24 lg:py-32","container":"px-4 md:px-8 lg:px-12","card":"p-5 md:p-8","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#0a0920]","secondary":"bg-[#1e1b4b]","accent":["bg-[#fbbf24]","bg-[#818cf8]","bg-[#e2e8f0]"]},"text":{"primary":"text-[#e2e8f0]","secondary":"text-[#fbbf24]","muted":"text-[#e2e8f0]/40"},"button":{"primary":"bg-[#1e1b4b] text-[#fb...`

## 必须遵循（MUST / Do）
- Use deep dark navy backgrounds (bg-[#0a0920])
- Add concentric ring decorations around focal elements
- Use hexagonal or circular card layouts
- Apply runic inscription marks along borders
- Add golden glow radiation from center of elements
- Use sacred geometry patterns as subtle backgrounds
- Place alchemical symbols at geometric intersection points
- 卡片使用 group 类，hover 时内部虚线同心圆环触发旋转：group-hover:rotate-180 transition-all duration-[3000ms] ease-linear（Arcane Rotation，法阵启动）
- 按钮 active:scale-95 active:shadow-[inset_0_0_30px_rgba(251,191,36,0.6)]（Energy Convergence，能量聚焦内爆）
- focus:ring-2 focus:ring-[#fbbf24]/50 focus:ring-offset-2 focus:ring-offset-[#0a0920]

## 风格红线（NEVER / Don't）
- No bright neon colors (use warm gold and cool indigo only)
- No brutalist style elements
- No pixel art aesthetics
- No heavy/thick borders
- No informal/handwritten fonts
- 禁止按钮缺少 active:scale-95（魔法施放必须有能量聚焦感）
- 禁止环形装饰在 group-hover 时静止不动（法阵启动的核心视觉语言）
- 禁止 focus:ring 缺少 focus:ring-offset-[#0a0920]（深色背景下焦点环必须有偏移分离）
