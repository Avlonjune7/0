# Steampunk（蒸汽朋克）

- **Slug**: `steampunk`
- **类型**: visual · **分类**: retro
- **关键词**: 蒸汽朋克、维多利亚、齿轮、黄铜、机械、复古未来

## 定位与设计哲学
维多利亚时代工业机械美学，黄铜与铜质金属元素、齿轮机关装饰、蒸汽管道铆钉细节。适合复古科幻、工业风格、创意展示项目。

> Victorian-era industrial machinery aesthetics with brass and copper metallic elements, gear mechanism decorations, and steam pipe rivet details. Ideal for retro sci-fi, industrial style, and creative showcase projects.

Steampunk 风格源自维多利亚时代工业革命的美学想象，通过黄铜/铜质金属质感、齿轮机关元素和精密的机械细节创造复古未来感。

核心理念：
- 金属质感：黄铜与铜质为核心色调，呈现温暖的金属光泽
- 机械装饰：齿轮、管道、铆钉等工业元素融入界面设计
- 维多利亚优雅：使用衬线字体和装饰性边框保持古典优雅
- 做旧纹理：深棕色背景与泛黄纸张色营造年代感

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#b5a642`
- **Secondary**: `#3d2b1f`
- **Accent**: `#b87333` · `#f5f0e1` · `#4a4a4a` · `#5a9025`
- **typography**: `{"heading":"font-serif font-bold","body":"font-serif","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"text-xs"}}`
- **border**: `{"width":"border-2","color":"border-[#b87333]/40","radius":"rounded","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_0_8px_rgba(181,166,66,0.2)]","md":"shadow-[0_0_15px_rgba(181,166,66,0.3)]","lg":"shadow-[0_0_25px_rgba(181,166,66,0.4)]","none":"shadow-none","hover":"shadow-[0_0_20px_rgba(184,115,51,0.4)]","focus":"shadow-[0_0_12px_rgba(181,166,66,0.25)]","c...`
- **spacing**: `{"section":"py-16 md:py-24","container":"px-4 md:px-8","card":"p-6","gap":{"sm":"gap-4","md":"gap-6","lg":"gap-8"}}`
- **colors**: `{"background":{"primary":"bg-[#2a1f15]","secondary":"bg-[#3d2b1f]","accent":["bg-[#b5a642]","bg-[#b87333]","bg-[#4a4a4a]"]},"text":{"primary":"text-[#f5f0e1]","secondary":"text-[#b5a642]","muted":"text-[#b87333]/70"},"button":{"primary":"bg-gradient-to-b from-...`

## 必须遵循（MUST / Do）
- 背景使用深棕色 bg-[#3d2b1f] 或 bg-[#2a1f15]
- 使用 shadow-[0_0_15px_rgba(181,166,66,0.3)] 创造黄铜光泽效果
- 边框使用铜色调 border border-[#b87333]/50
- 文字使用奶油色 text-[#f5f0e1] 或黄铜色 text-[#b5a642]
- 使用装饰性边框和铆钉样式圆点元素
- 按钮使用黄铜色渐变 bg-gradient-to-b from-[#b5a642] to-[#8a7d32]
- 使用 font-serif 衬线字体体现维多利亚风格

## 风格红线（NEVER / Don't）
- 禁止使用纯白色背景或现代极简风格
- 禁止使用霓虹色或高饱和度荧光色
- 禁止使用扁平无质感的设计
- 禁止使用现代无衬线字体作为标题
- 禁止使用过大圆角 rounded-2xl, rounded-3xl
- 禁止使用冷色调蓝色/紫色作为主色
