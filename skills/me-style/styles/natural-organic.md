# Natural Organic（自然有机风）

- **Slug**: `natural-organic`
- **类型**: visual · **分类**: minimal
- **关键词**: 自然、有机、大地色、手工、健康、环保、可持续

## 定位与设计哲学
温暖自然的有机风格，大地色系、自然纹理、手工感元素。适合健康品牌、有机食品、环保产品、手工艺品。

> Warm and natural organic style with earth tones, natural textures, and handcrafted elements. Ideal for health brands, organic food, eco-friendly products, and artisan crafts.

Natural Organic 风格从自然界汲取灵感，通过大地色系、有机形状和自然纹理创造温暖亲切的体验。

核心理念：
- 自然和谐：色彩和形状来自自然界
- 温暖亲切：让用户感到舒适和信任
- 手工质感：避免过于工业化的冷感
- 可持续美学：简约但不冷淡

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#5c4033`
- **Secondary**: `#faf6f1`
- **Accent**: `#8b9d77` · `#d4a373` · `#e9e0d4` · `#75a191`
- **typography**: `{"heading":"font-serif","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-4xl md:text-5xl lg:text-6xl","h1":"text-3xl md:text-4xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"text-xs"}}`
- **border**: `{"width":"border","color":"border-stone-200","radius":"rounded-full","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-sm","lg":"shadow-md","none":"shadow-none","hover":"shadow-md","focus":"ring-2 ring-stone-300","colored":{}}`
- **spacing**: `{"section":"py-16 md:py-24","container":"px-6 md:px-12","card":"p-6 md:p-8","gap":{"sm":"gap-4","md":"gap-6 md:gap-8","lg":"gap-8 md:gap-12"}}`
- **colors**: `{"background":{"primary":"bg-[#faf6f1]","secondary":"bg-white","accent":["bg-[#8b9d77]","bg-[#d4a373]","bg-stone-800"]},"text":{"primary":"text-stone-800","secondary":"text-stone-600","muted":"text-stone-600"},"button":{"primary":"bg-stone-800 text-stone-50","...`

## 必须遵循（MUST / Do）
- 使用大地色系 amber, stone, olive, sage
- 背景使用温暖的米色 bg-[#faf6f1], bg-amber-50
- 使用不规则圆角 rounded-[2rem] 或 blob 形状
- 添加纸张/织物纹理 (可通过 CSS 或 SVG)
- 使用手写风格或衬线字体
- 按钮使用柔和的过渡 hover:bg-stone-200
- 图片使用自然/有机/手工内容

## 风格红线（NEVER / Don't）
- 禁止使用冷色调（蓝、紫除非作为辅助）
- 禁止使用纯黑 #000000
- 禁止使用尖锐的几何形状
- 禁止使用高科技感的设计元素
- 禁止使用霓虹/高饱和度颜色
- 禁止使用完美的圆形/矩形
