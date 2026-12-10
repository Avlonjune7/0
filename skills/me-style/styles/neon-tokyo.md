# Neon Tokyo（霓虹东京）

- **Slug**: `neon-tokyo`
- **类型**: visual · **分类**: modern
- **关键词**: 霓虹、东京、夜景、歌舞伎町、都市、招牌、倒影

## 定位与设计哲学
东京歌舞伎町霓虹夜景风格，湿润的街道倒影、叠层霓虹招牌、赛博朋克城市夜色。不同于cyberpunk-neon的科幻感，更偏向真实都市夜景。

> Tokyo Kabukicho neon nightscape style with rain-slicked street reflections, layered neon signage, and cyberpunk urban night vibes. Unlike cyberpunk-neon's sci-fi feel, this leans toward authentic urban nightscapes.

Neon Tokyo（霓虹东京）灵感源自东京歌舞伎町、新宿和涩谷的霓虹夜景。不同于 Cyberpunk Neon 的科幻未来感，这个风格更贴近真实的都市夜色——雨后的街道倒映着层叠的霓虹招牌，暖色与冷色交织在潮湿的沥青上。

核心理念：
- 都市夜色：以近黑的深蓝灰为基底，模拟东京深夜的城市天际线
- 霓虹招牌：多色霓虹灯光叠加，粉色、青色、橙色和紫色交错闪烁
- 湿润反射：元素带有微妙的反射感，如同雨后街道上的霓虹倒影
- 层次纵深：前景明亮、背景幽暗，模拟城市街巷的视觉纵深

与 Cyberpunk Neon 的关键区别在于：Neon Tokyo 更温暖、更有机、更接近真实摄影质感。它不追求冰冷的科技感，而是捕捉深夜独行者在霓虹丛林中的那种孤独浪漫。

适合场景：夜生活应用、音乐流媒体、潮流品牌、城市摄影作品集、日式居酒屋菜单。

## 色彩与物理 Token
- **Primary**: `#ff1493`
- **Secondary**: `#0a0a1a`
- **Accent**: `#00f0ff` · `#ff6b00` · `#bc13fe` · `#97b6ff`
- **typography**: `{"heading":"font-bold","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"text-xs"}}`
- **border**: `{"width":"border-2","color":"border-[#ff1493]/30","radius":"rounded-sm","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_0_10px_rgba(255,20,147,0.2)]","md":"shadow-[0_0_15px_rgba(255,20,147,0.3)]","lg":"shadow-[0_0_25px_rgba(255,20,147,0.4)]","none":"shadow-none","hover":"hover:shadow-[0_0_30px_rgba(255,20,147,0.5)]","focus":"focus:shadow-[0_0_20px_rgba(255,20,1...`
- **spacing**: `{"section":"py-16 md:py-24","container":"px-4 md:px-8","card":"p-6","gap":{"sm":"gap-4","md":"gap-6","lg":"gap-8"}}`
- **colors**: `{"background":{"primary":"bg-[#0a0a1a]","secondary":"bg-[#0a0a1a]/80","accent":["bg-[#ff1493]","bg-[#00f0ff]","bg-[#ff6b00]","bg-[#bc13fe]"]},"text":{"primary":"text-white","secondary":"text-[#ff1493]","muted":"text-gray-400"},"button":{"primary":"bg-transpare...`

## 必须遵循（MUST / Do）
- 背景使用深夜蓝黑 bg-[#0a0a1a] 或 bg-gradient-to-b from-[#0a0a1a] to-[#12041e]
- 霓虹粉色文字 text-[#ff1493] 搭配发光 [text-shadow:0_0_10px_rgba(255,20,147,0.6)]
- 多色霓虹边框交替使用 border-[#ff1493]、border-[#00f0ff]、border-[#ff6b00]
- 悬停时增强霓虹光晕 hover:shadow-[0_0_30px_rgba(255,20,147,0.5)]
- 使用 sans-serif 粗体字搭配日文假名装饰元素
- 卡片背景添加微透明 bg-[#0a0a1a]/80 backdrop-blur-md 模拟玻璃反射
- 渐变文字效果 bg-gradient-to-r from-[#ff1493] to-[#00f0ff] bg-clip-text text-transparent
- 使用 box-shadow 多层叠加模拟霓虹灯管的光晕扩散

## 风格红线（NEVER / Don't）
- 禁止使用白色或浅色背景
- 禁止使用低饱和度、灰暗的颜色
- 禁止使用柔和的渐变（如柔粉、淡蓝）
- 禁止使用衬线字体（除非作为日式装饰元素）
- 禁止使用过于规整、企业化的布局
- 禁止使用单一颜色的霓虹（必须多色交织）
