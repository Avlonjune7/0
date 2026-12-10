# Neon Samurai（霓虹武士风）

- **Slug**: `neon-samurai`
- **类型**: visual · **分类**: expressive
- **关键词**: 霓虹武士、赛博武士、日本、霓虹、传统融合、动作

## 定位与设计哲学
日本传统武士美学与霓虹赛博朋克的碰撞融合，刀锋斜切线条、朱红的鸟居门框架、书法笔触与双色霓虹光效交织，浮世绘遇见霓虹灯的未来都市武道。

> A collision of traditional Japanese samurai aesthetics with neon cyberpunk, weaving katana slash lines, vermillion torii gate frames, calligraphy brushstrokes, and dual-color neon glow effects -- ukiyo-e meets neon lights in a futuristic urban bushido.

Neon Samurai fuses Japanese bushido aesthetics with cyberpunk neon luminance, forging a style of relentless tension and kinetic energy.

Core principles:
- Katana slash geometry: diagonal tapered strokes cut across layouts as decorative dividers
- Torii gate framing: section containers shaped like sacred gate structures
- Dual-color glow: stroke color differs from its glow halo (purple stroke, blue glow)
- Armor-plate panels: angular card shapes inspired by samurai yoroi plate segments
- Ink splatter accents: burst particles on hover and interaction states
- Calligraphy brush strokes: neon-lit brush-stroke underlines and dividers
- Smoke/mist overlays: atmospheric depth through translucent background wisps

## 色彩与物理 Token
- **Primary**: `#dc2626`
- **Secondary**: `#080818`
- **Accent**: `#a020f0` · `#38bdf8` · `#fbbf24` · `#ff1253`
- **typography**: `{"heading":"font-sans font-bold uppercase tracking-widest","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-4xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base"...`
- **border**: `{"width":"border","color":"border-[#dc2626]/30","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_0_8px_rgba(220,38,38,0.3)]","md":"shadow-[0_0_15px_rgba(220,38,38,0.4)]","lg":"shadow-[0_0_25px_rgba(220,38,38,0.5)]","none":"shadow-none","hover":"hover:shadow-[0_0_25px_rgba(220,38,38,0.7)]","focus":"focus:shadow-[0_0_15px_rgba(220,38,38,0.4...`
- **spacing**: `{"section":"py-12 md:py-20 lg:py-28","container":"px-4 md:px-8 lg:px-12","card":"p-5 md:p-8","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#080818]","secondary":"bg-[#111122]","accent":["bg-[#dc2626]","bg-[#a020f0]","bg-[#38bdf8]","bg-[#fbbf24]"]},"text":{"primary":"text-white","secondary":"text-[#dc2626]","muted":"text-white/40"},"button":{"primary":"bg-[#dc2626] te...`

## 必须遵循（MUST / Do）
- Use dark navy backgrounds (bg-[#080818])
- Add katana diagonal slash-stroke decorations
- Use torii gate shapes as section frames
- Apply dual-color glow (stroke != glow color)
- Use armor-plate angular card shapes
- Add ink splatter burst accents on hover
- Use calligraphy brush-stroke dividers with neon glow

## 风格红线（NEVER / Don't）
- No soft pastel colors or light backgrounds
- No rounded-full or large border radius
- No organic/irregular rounded shapes
- No serif fonts
- No standard drop shadows (use neon glow only)
