# Pixel Anime（像素动漫风）

- **Slug**: `pixel-anime`
- **类型**: visual · **分类**: retro
- **关键词**: 像素动漫、8-bit、复古游戏、Q版、像素、怀旧

## 定位与设计哲学
将经典JRPG游戏UI与像素动漫美学融合，以RPG对话框、状态条、像素边框和NES色板打造怀旧8-bit游戏界面风格。

> Merging classic JRPG game UI with pixel anime aesthetics, featuring RPG dialogue boxes, status bars, pixel borders, and NES color palette for a nostalgic 8-bit game interface style.

Pixel Anime merges classic JRPG game UI with pixel-art anime aesthetics. Every element feels like it belongs in a 16-bit RPG menu screen.

Core principles:
- RPG Dialogue Boxes: Window frames with chunky borders and corner block decorations, referencing Final Fantasy and Dragon Quest menu systems
- Health/Status Bars: HP, MP, and EXP progress bars with pixel-precise flat fills and bordered containers
- Pixel Borders: All borders are 2px+ solid with hard edges, using image-rendering: pixelated where applicable
- NES/SNES Palette: Limited color palette of bold primary colors (blue, red, gold, green) on deep purple backgrounds
- Step-based Interactions: Hover states use translate-x/y in pixel-aligned steps, not smooth transforms
- Blinking Cursor: Selection arrows and continue prompts use blinking pixel arrows

## 色彩与物理 Token
- **Primary**: `#4a90d9`
- **Secondary**: `#2d1b69`
- **Accent**: `#ff6b6b` · `#ffd93d` · `#50c878` · `#a98d16`
- **typography**: `{"heading":"font-mono font-bold uppercase tracking-wider","body":"font-mono text-[#e0e0ff]/80","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-7xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-3xl","h3":"text-lg md:text-xl","body":"text-...`
- **border**: `{"width":"border-2","color":"border-[#1a1040]","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[2px_2px_0px_#1a1040]","md":"shadow-[4px_4px_0px_#1a1040]","lg":"shadow-[6px_6px_0px_#1a1040]","none":"shadow-none","hover":"hover:shadow-[6px_6px_0px_#1a1040]","focus":"focus:shadow-[2px_2px_0px_#4a90d9]","colored":{"blue":"shadow-[4px_4px_0px_#...`
- **spacing**: `{"section":"py-12 md:py-20 lg:py-28","container":"px-4 md:px-8 lg:px-12","card":"p-4 md:p-6","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-8"}}`
- **colors**: `{"background":{"primary":"bg-[#2d1b69]","secondary":"bg-[#1a1040]","accent":["bg-[#4a90d9]","bg-[#ff6b6b]","bg-[#ffd93d]","bg-[#50c878]"]},"text":{"primary":"text-[#e0e0ff]","secondary":"text-[#ffd93d]","muted":"text-[#e0e0ff]/50"},"button":{"primary":"bg-[#4a...`

## 必须遵循（MUST / Do）
- Use RPG dialogue box frames with 4px borders and corner block decorations
- Include HP/MP/EXP status bar UI elements with flat fills
- Apply hard offset shadows (4px_4px_0px) for pixel depth
- Use monospace font exclusively for all text
- Keep interactions step-based (translate-x/y in 2px increments)
- Use NES-palette colors: blue #4a90d9, red #ff6b6b, gold #ffd93d, green #50c878
- Add pixel corner block decorations on major containers
- Framerate Drop: use `duration-75 ease-linear` for all transitions to simulate 15fps GBA/NDS-era animation cadence
- Blocky Aura: hover glow must be hard-edge multi-directional colored shadows with zero blur: `hover:shadow-[4px_4px_0_#ffd93d,-2px_-2px_0_#ffd93d]`
- Anime Action: button active state applies squash-and-stretch `active:scale-x-110 active:scale-y-90` — classic Japanese animation physics on press
- Corner Blink: card corner pixel squares use `group-hover:animate-pulse` to simulate game UI idle standby animation; never animate in non-hover state

## 风格红线（NEVER / Don't）
- Never use smooth gradients (linear-gradient, radial-gradient)
- Never use rounded corners (rounded-lg/xl/full)
- Never use blur effects (blur, backdrop-blur)
- Never use serif fonts
- Never use `ease-in-out` or `ease` curves — only `ease-linear` or `transition-none` (pixel animations are abrupt, not organic)
- Never use blurred glow shadows for the Blocky Aura effect — zero blur is mandatory for 8-bit authenticity
- Never trigger Corner Blink animation outside of `group-hover` state — idle blinking on load creates visual noise
