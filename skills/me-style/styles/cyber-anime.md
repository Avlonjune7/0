# Cyber Anime（赛博动漫风）

- **Slug**: `cyber-anime`
- **类型**: visual · **分类**: expressive
- **关键词**: 赛博动漫、科幻UI、全息、霓虹、动漫、未来

## 定位与设计哲学
融合赛博朋克科幻UI与动漫美学，以HUD抬头显示、全息投影面板、机甲边框和多层霓虹光效，打造未来感十足的动漫界面风格。

> Fusing cyberpunk sci-fi UI with anime aesthetics, featuring HUD overlays, holographic projection panels, mecha-frame borders, and multi-layer neon glow effects for a futuristic anime interface style.

Cyber Anime fuses cyberpunk HUD interfaces with anime's expressive power. Every panel is a data terminal, every border a mecha frame.

Core principles:
- HUD Overlay: Corner frame decorations, targeting brackets, and data readout overlays create the feel of piloting a mecha cockpit
- Holographic Panels: Vertical scan line textures layered over glassmorphic surfaces simulate flickering holographic displays
- Mecha Borders: Angled clip-path corners on panels reference mechanical armor plating and cockpit instrument frames
- Multi-layer Neon: Purple, cyan, and pink neon glows stack in multiple layers for depth - never a single flat glow
- Neural Data Streams: Monospace text readouts, status indicators, and data visualization patterns fill negative space
- Hexagonal Grid: The background grid uses hexagons, not squares, referencing sci-fi energy field patterns

## 色彩与物理 Token
- **Primary**: `#7c3aed`
- **Secondary**: `#0f0f1a`
- **Accent**: `#06d6a0` · `#ff006e` · `#38bdf8` · `#51b1ff`
- **typography**: `{"heading":"font-sans font-bold uppercase tracking-widest","body":"font-sans text-[#e0e0ff]/80","mono":"font-mono","sizes":{"hero":"text-5xl md:text-7xl lg:text-9xl","h1":"text-4xl md:text-6xl","h2":"text-2xl md:text-4xl","h3":"text-xl md:text-2xl","body":"tex...`
- **border**: `{"width":"border","color":"border-[#7c3aed]/30","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_0_10px_rgba(124,58,237,0.3)]","md":"shadow-[0_0_15px_rgba(124,58,237,0.4)]","lg":"shadow-[0_0_25px_rgba(124,58,237,0.5)]","none":"shadow-none","hover":"hover:shadow-[0_0_30px_rgba(124,58,237,0.6)]","focus":"focus:shadow-[0_0_15px_rgba(6,214,16...`
- **spacing**: `{"section":"py-16 md:py-24 lg:py-32","container":"px-4 md:px-8 lg:px-12","card":"p-4 md:p-6","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#0f0f1a]","secondary":"bg-[#0f0f1a]/90","accent":["bg-[#7c3aed]","bg-[#06d6a0]","bg-[#ff006e]","bg-[#38bdf8]"]},"text":{"primary":"text-[#e0e0ff]","secondary":"text-[#06d6a0]","muted":"text-[#e0e0ff]/50"},"button":{"primary":"bg-[...`

## 必须遵循（MUST / Do）
- Use HUD corner frame decorations on major containers (angled bracket corners)
- Layer vertical scan line overlays on holographic panels
- Apply multi-layer neon glow (2-3 shadow layers with decreasing opacity)
- Use mecha-style angled corners via clip-path on panel borders
- Include terminal/data readout style text with monospace font
- Use hexagonal grid background pattern instead of square grid
- Keep all backgrounds dark (#0f0f1a) with semi-transparent overlays
- Use cockpit-like micro interactions: fast hover lift, active press, and glow amplification within 180-280ms

## 风格红线（NEVER / Don't）
- Never use soft pastel colors or natural organic tones
- Never use serif fonts - only geometric sans-serif or monospace
- Never use rounded-full - all shapes must be angular/geometric
- Never use light or white backgrounds as primary surfaces
- Never use bouncy spring animations or playful elastic motion
- Never use slow cinematic transitions over 400ms for controls
