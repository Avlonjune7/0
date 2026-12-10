# Art Nouveau（新艺术运动风）

- **Slug**: `art-nouveau`
- **类型**: visual · **分类**: retro
- **关键词**: 新艺术、有机曲线、藤蔓、花卉、穆夏、装饰线条

## 定位与设计哲学
源自19世纪末的有机曲线美学，以流动的藤蔓纹样、自然花卉元素、Mucha风格海报装饰和优雅的衬线字体为特征，传递自然与艺术的和谐统一。

> Organic curve aesthetics from the late 19th century, characterized by flowing vine patterns, natural floral elements, Mucha-style poster decorations, and elegant serif typography -- conveying the harmony of nature and art.

Art Nouveau（新艺术运动）是19世纪末至20世纪初的国际性艺术运动，以自然界的有机形态为灵感，将装饰艺术推向极致。

核心理念：
- 有机曲线：受植物和花卉启发的流动线条
- 自然统一：艺术与自然的和谐融合
- 整体设计：从建筑到家具到海报的统一美学
- 装饰之美：精致的装饰纹样赋予功能性物品以艺术价值
- 生长律动：交互应如植物生长般缓慢、柔和、有机

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#2d5016`
- **Secondary**: `#f5f0e1`
- **Accent**: `#c9a227` · `#8b6db5` · `#4a7c3f` · `#4bc542`
- **typography**: `{"heading":"font-serif tracking-wide","body":"font-serif","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-4xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"text-xs md...`
- **border**: `{"width":"border-2","color":"border-[#c9a227]/60","radius":"rounded-2xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-sm","md":"shadow-md","lg":"shadow-lg","none":"shadow-none","hover":"hover:shadow-lg","focus":"focus:shadow-[0_0_12px_rgba(201,162,39,0.3)]","colored":{"gold":"shadow-[0_4px_20px_rgba(201,162,39,0.2)]","green":"shadow-[0_4px_20px_rgba(45,80,22,0.1...`
- **spacing**: `{"section":"py-12 md:py-20 lg:py-28","container":"px-4 md:px-8 lg:px-12","card":"p-5 md:p-8","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#f5f0e1]","secondary":"bg-[#e8dcc8]","accent":["bg-[#2d5016]","bg-[#c9a227]","bg-[#8b6db5]"]},"text":{"primary":"text-[#2d5016]","secondary":"text-[#c9a227]","muted":"text-[#2d5016]/60"},"button":{"primary":"bg-[#2d5016] text-[#f5...`

## 必须遵循（MUST / Do）
- 使用有机曲线和流动线条
- 采用深绿、金色、象牙白为主色调
- 添加藤蔓、花卉等自然装饰元素
- 使用衬线或装饰性字体
- 保持优雅精致的整体质感
- 圆润的边角和柔和的过渡
- 使用 duration-500 或 duration-700 配合 ease-in-out 表现自然律动
- 悬停时光晕柔和扩散（shadow 变大变柔和）
- 装饰元素在悬停时轻微放大或旋转，像花朵绽放

## 风格红线（NEVER / Don't）
- 禁止使用生硬的直角和几何形状
- 禁止使用霓虹或高饱和度的现代色彩
- 禁止使用粗犷的无装饰设计
- 禁止使用现代无衬线字体作为标题
- 禁止使用短促生硬的 duration-150 或 duration-200
