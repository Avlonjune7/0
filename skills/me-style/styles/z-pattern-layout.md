# Z-Pattern Layout（Z型布局）

- **Slug**: `z-pattern-layout`
- **类型**: layout · **分类**: modern
- **关键词**: Z型、着陆页、营销、视觉引导、CTA、扫描路径

## 定位与设计哲学
基于眼动追踪的Z型扫描布局，视线从左上到右上，斜穿到左下再到右下，形成Z字路径。适合着陆页、营销页面和简洁信息展示。

> A Z-pattern scanning layout based on eye-tracking, where the gaze moves from top-left to top-right, diagonally to bottom-left, then to bottom-right, forming a Z-path. Ideal for landing pages, marketing pages, and concise information displays.

Z-Pattern Layout 基于用户在视觉简洁页面上的自然扫描路径。视线从左上角（logo/品牌）移到右上角（CTA），然后斜穿到左下角，最后移至右下角（最终CTA）。

核心理念：
- 视觉引导：利用Z型路径引导用户完成预设的信息接收顺序
- 关键点位：四个角是最重要的信息放置点
- 简洁明了：适合内容较少但需要强转化的页面
- 层层推进：每一行都是一个信息层级

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#0f172a`
- **Secondary**: `#ffffff`
- **Accent**: `#6366f1` · `#06b6d4` · `#f59e0b` · `#ec4899`
- **typography**: `{"heading":"font-bold tracking-tight","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-4xl md:text-5xl lg:text-6xl","h1":"text-3xl md:text-4xl","h2":"text-2xl md:text-3xl","h3":"text-lg md:text-xl","body":"text-base md:text-lg","small":"text-sm"}}`
- **border**: `{"width":"border","color":"border-gray-200","radius":"rounded-xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-sm","md":"shadow-md","lg":"shadow-lg shadow-[#6366f1]/25","none":"shadow-none","hover":"hover:shadow-xl hover:shadow-[#6366f1]/30","focus":"focus:shadow-md","colored":{}}`
- **spacing**: `{"section":"py-12 md:py-16 lg:py-20","container":"px-4 md:px-6 lg:px-8","card":"p-6 md:p-8","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-white","secondary":"bg-gray-50","accent":["bg-[#6366f1]","bg-[#06b6d4]","bg-[#f59e0b]","bg-[#ec4899]"]},"text":{"primary":"text-[#0f172a]","secondary":"text-gray-600","muted":"text-gray-400"},"button":{"primary":"bg-[#6366f1] text-...`

## 必须遵循（MUST / Do）
- 左上角放置 logo/品牌标识
- 右上角放置导航或首要 CTA
- 中间区域放置核心价值主张
- 左下角放置辅助信息或信任标识
- 右下角放置最终 CTA 按钮
- 每一行信息独立完整，层层递进

## 风格红线（NEVER / Don't）
- 禁止在Z路径上放置不重要的内容
- 禁止打断Z型视觉流动
- 禁止使用过多的内容干扰路径
- 禁止将 CTA 放在路径之外
- 禁止让页面过于复杂和拥挤
