# Frutiger Aero（Frutiger Aero）

- **Slug**: `frutiger-aero`
- **类型**: visual · **分类**: retro
- **关键词**: aero glass、translucent、sky blue、glossy、Vista、Y2K、nature、bubbles

## 定位与设计哲学
Windows Vista/7时代的玻璃质感美学，天空蓝渐变、半透明毛玻璃面板与自然元素融合，营造清新通透的数字自然感。

> Glass-textured aesthetics from the Windows Vista/7 era, blending sky-blue gradients, translucent frosted glass panels, and natural elements for a fresh, airy digital-nature feel.

Frutiger Aero draws inspiration from the Windows Vista/7 Aero glass aesthetic -- sky-blue gradients, frosted glass panels, water droplets, and a feeling of floating in clean air.

Core principles:
- Translucency: Semi-transparent white panels over bright sky gradients
- Nature meets technology: Organic shapes, bubbles, and leaves blended with digital UI
- Light and airy: Generous whitespace, soft shadows, rounded corners everywhere
- Glossy reflections: Subtle gradient highlights that simulate light on glass surfaces

## 色彩与物理 Token
- **Primary**: `#87CEEB`
- **Secondary**: `#5FB3CC`
- **Accent**: `#ffffff` · `#e0f2fe` · `#34d399` · `#7dd3fc`
- **typography**: `{"heading":"font-sans font-bold text-white drop-shadow-lg","body":"font-sans text-white/80","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-bas...`
- **border**: `{"width":"border","color":"border-white/40","radius":"rounded-3xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-md","md":"shadow-lg","lg":"shadow-2xl","none":"shadow-none","hover":"hover:shadow-xl","focus":"focus:shadow-lg","colored":{"glow":"shadow-[0_0_30px_rgba(135,206,235,0.3)]","inner":"shadow-[inset_0_1px_1px_rgba(255,255,255,0.4)]","sky":"shadow-[0_...`
- **spacing**: `{"section":"py-16 md:py-24","container":"px-6 md:px-8","card":"p-6 md:p-8","gap":{"sm":"gap-4","md":"gap-6","lg":"gap-8"}}`
- **colors**: `{"background":{"primary":"bg-gradient-to-b from-sky-300 via-sky-400 to-sky-500","secondary":"bg-white/30 backdrop-blur-xl","accent":["bg-sky-200/30","bg-emerald-200/30","bg-blue-200/30"]},"text":{"primary":"text-white","secondary":"text-sky-900","muted":"text-...`

## 必须遵循（MUST / Do）
- Use sky blue gradient backgrounds (from-sky-300 to-sky-500)
- Apply backdrop-blur and translucent white panels (bg-white/30 to bg-white/50)
- Use large rounded corners (rounded-2xl to rounded-3xl)
- Add glossy top-half highlight div (absolute, bg-gradient-to-b from-white/60 to-white/10, h-1/2) on buttons and cards
- Include nature-inspired decorative elements (bubbles, leaves, water) as absolute positioned blur divs
- Use clean sans-serif typography
- Aurora orbs on cards: two absolute blur-3xl divs (green + sky-blue) that group-hover:scale-150
- Buttons use active:scale-95 for bouncy jelly press physics
- Luminous glow on button hover: hover:shadow-[0_8px_20px_rgba(2,132,199,0.6)]
- focus:ring-2 focus:ring-sky-300 focus:ring-offset-2 focus:ring-offset-sky-500 for all focusable elements

## 风格红线（NEVER / Don't）
- Don't use dark or black backgrounds
- Don't use sharp corners or angular shapes
- Don't use neon or harsh colors
- Don't use monospace fonts
- Don't use flat/matte surfaces without any glass effect
- Don't use active:scale-[0.98] — use active:scale-95 for the jelly bounce physics
- Don't use focus:ring without focus:ring-offset-sky-500 (focus ring invisible on sky blue background)
