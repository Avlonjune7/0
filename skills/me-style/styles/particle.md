# Particle System（粒子系统）

- **Slug**: `particle`
- **类型**: visual · **分类**: modern
- **关键词**: particles、network、connections、floating、tech、nodes、constellation

## 定位与设计哲学
深色科技背景上漂浮的粒子网络，以连线、脉冲和轨迹营造数据流动感。适合科技公司、数据可视化、创意作品集。

> A floating particle network on deep dark tech backgrounds, using connection lines, pulses, and trails to create a sense of data flow. Ideal for tech companies, data visualization, and creative portfolios.

A living network of floating particles and connection lines creates a sense of data flowing through space — tech-forward yet organic and mesmerizing.

Core principles:
- Deep dark backgrounds provide the canvas for luminous particle effects
- Particles drift slowly and randomly, forming organic constellations
- Connection lines appear between nearby particles at low opacity
- Foreground content stays clean, readable, and unobstructed
- Cool-toned accents (blue, teal, violet) reinforce the tech atmosphere

## 色彩与物理 Token
- **Primary**: `#0a0e1a`
- **Secondary**: `#0f1419`
- **Accent**: `#e0e8ff` · `#64c8ff` · `#64ffc8` · `#a78bfa`
- **typography**: `{"heading":"font-sans font-semibold","body":"font-sans text-sm","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-7xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"text...`
- **border**: `{"width":"border","color":"border-white/5","radius":"rounded-xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_0_10px_rgba(59,130,246,0.1)]","md":"shadow-[0_0_20px_rgba(59,130,246,0.2)]","lg":"shadow-[0_0_40px_rgba(59,130,246,0.3)]","none":"shadow-none","hover":"hover:shadow-[0_0_20px_rgba(59,130,246,0.15)]","focus":"focus:shadow-[0_0_15px_rgba(59,130,...`
- **spacing**: `{"section":"py-16 md:py-24 lg:py-32","container":"px-6 md:px-8 lg:px-12","card":"p-6 md:p-8","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#0a0e1a]","secondary":"bg-[#0f1419]","accent":["bg-blue-500/5","bg-teal-500/5","bg-violet-500/5"]},"text":{"primary":"text-[#e0e8ff]","secondary":"text-white/50","muted":"text-white/25"},"button":{"primary":"bg-blue-600 text-white...`

## 必须遵循（MUST / Do）
- Use deep dark backgrounds (blue-black #0a0e1a or #0f1419)
- Add floating particle elements as background decoration
- Show connection lines between nearby particles at low opacity
- Keep foreground content clean and highly readable
- Use cool-toned accent colors (blue, teal, violet)
- Apply subtle glow effects to particles and key UI elements
- Use backdrop-blur for glass-like card surfaces
- Hover 时强化节点激活感（角落亮点、细边框高光、局部电流光）
- 阴影保持低不透明度大范围扩散，营造星云式幽灵光晕
- 前景组件响应要快（duration-150~200），与背景慢速粒子形成反差

## 风格红线（NEVER / Don't）
- Don't let particles obscure content readability
- Don't use warm or earthy colors for primary palette
- Don't use heavy borders or thick outlines
- Don't use patterns that compete with particle animation
- Don't use light backgrounds
- Don't use conventional box shadows (use glow effects instead)
- Don't let hover glow become solid opaque blocks (must stay airy and translucent)
- Don't apply long bouncy easing to controls (particle UI should feel precise)
