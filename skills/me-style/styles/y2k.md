# Y2K（千禧风格）

- **Slug**: `y2k`
- **类型**: visual · **分类**: retro
- **关键词**: Y2K、千禧、未来主义、金属、透明、气泡、2000年代

## 定位与设计哲学
2000年代初的未来主义美学，金属质感、透明塑料、气泡元素、银色和彩虹渐变，充满对数字时代的乐观想象。

> Early-2000s futuristic aesthetic with metallic textures, transparent plastics, bubble elements, silver and rainbow gradients, brimming with optimistic visions of the digital age.

Y2K（千禧风格）是1990年代末至2000年代初的设计美学，反映了人们对新千年和数字未来的乐观想象。

核心理念：
- 未来感：对数字时代的乐观憧憬
- 金属质感：银色、铬合金、反光材质
- 透明元素：透明塑料、气泡、水滴效果
- 彩虹渐变：全息效果、彩虹反光

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#c0c0c0`
- **Secondary**: `#ff69b4`
- **Accent**: `#00ffff` · `#ff00ff` · `#87ceeb` · `#93c4ff`
- **typography**: `{"heading":"font-bold tracking-wide","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-7xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"text-xs md:t...`
- **border**: `{"width":"border-2","color":"border-[#c0c0c0]","radius":"rounded-2xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_2px_8px_rgba(255,105,180,0.3)] md:shadow-[0_4px_12px_rgba(255,105,180,0.3)]","md":"shadow-[0_4px_16px_rgba(255,105,180,0.4)] md:shadow-[0_6px_24px_rgba(255,105,180,0.4)]","lg":"shadow-[0_8px_32px_rgba(255,105,180,0.5)] md:shadow-[0_12px_48px_r...`
- **spacing**: `{"section":"py-10 md:py-20 lg:py-28","container":"px-4 md:px-8 lg:px-12","card":"p-5 md:p-7","gap":{"sm":"gap-2 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-8"}}`
- **colors**: `{"background":{"primary":"bg-gradient-to-br from-[#e0e0e0] to-[#f5f5f5]","secondary":"bg-[#c0c0c0]","accent":["bg-[#ff69b4]","bg-[#00bfff]","bg-[#c0c0c0]","bg-[#ff6ec7]"]},"text":{"primary":"text-[#333333]","secondary":"text-[#ff69b4]","muted":"text-[#808080]"...`

## 必须遵循（MUST / Do）
- 使用银色/金属渐变 bg-gradient-to-r from-gray-300 via-white to-gray-300
- 添加气泡/球体装饰元素
- 使用透明/半透明效果 bg-white/30 backdrop-blur
- 彩虹渐变文字效果
- 圆润的未来感造型 rounded-full
- 添加星星、闪光装饰

## 风格红线（NEVER / Don't）
- 禁止使用暗沉的配色
- 禁止使用过于扁平的设计
- 禁止省略光泽/反光效果
- 禁止使用粗糙的纹理
