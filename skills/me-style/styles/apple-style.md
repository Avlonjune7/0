# Apple Style（Apple 风格）

- **Slug**: `apple-style`
- **类型**: visual · **分类**: minimal
- **关键词**: Apple、极简、高端、科技、产品、留白、精致

## 定位与设计哲学
极致简约的高端设计风格，大量留白、精致圆角、微妙阴影和 SF Pro 风格字体，传达高端科技产品的品质感。

> An ultra-minimalist premium design style with generous whitespace, refined border radii, subtle shadows, and SF Pro-style typography, conveying the quality feel of high-end tech products.

Apple Style 是一种源于 Apple 设计语言的极致简约风格，通过大量留白、精致的细节和克制的配色，传达高端科技产品的品质感和信任感。

核心理念：
- 极致简约：去除一切不必要的元素
- 大量留白：让内容呼吸，突出重点
- 精致细节：每个像素都经过精心设计
- 克制配色：黑白灰为主，蓝色点缀

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#000000`
- **Secondary**: `#f5f5f7`
- **Accent**: `#0071e3` · `#34c759` · `#ff3b30` · `#a13ff6`
- **typography**: `{"heading":"font-semibold tracking-tight text-black","body":"text-gray-600","mono":"font-mono text-sm","sizes":{"hero":"text-5xl md:text-7xl lg:text-8xl","h1":"text-4xl md:text-5xl lg:text-6xl","h2":"text-3xl md:text-4xl","h3":"text-xl md:text-2xl","body":"tex...`
- **border**: `{"width":"border-0","color":"border-gray-200","radius":"rounded-2xl","style":"border-none"}`
- **shadow**: `{"sm":"shadow-[0_2px_8px_rgba(0,0,0,0.04)]","md":"shadow-[0_4px_12px_rgba(0,0,0,0.08)]","lg":"shadow-[0_8px_24px_rgba(0,0,0,0.12)]","none":"shadow-none","hover":"hover:shadow-[0_8px_24px_rgba(0,0,0,0.12)]","focus":"focus:shadow-[0_0_0_4px_rgba(0,113,227,0.3)]"...`
- **spacing**: `{"section":"py-20 md:py-32","container":"px-6 md:px-8","card":"p-8 md:p-12","gap":{"sm":"gap-4","md":"gap-8","lg":"gap-12"}}`
- **colors**: `{"background":{"primary":"bg-white","secondary":"bg-[#f5f5f7]","accent":["bg-black","bg-[#0071e3]"]},"text":{"primary":"text-black","secondary":"text-gray-500","muted":"text-gray-400"},"button":{"primary":"bg-[#0071e3] text-white","secondary":"bg-black text-wh...`

## 必须遵循（MUST / Do）
- 使用大量留白，让内容呼吸
- 使用 Apple 灰 #f5f5f7 作为背景
- 使用 Apple 蓝 #0071e3 作为强调色
- 使用精致的圆角 rounded-xl 或 rounded-2xl
- 使用微妙的阴影
- 使用 SF Pro 风格字体（-apple-system）

## 风格红线（NEVER / Don't）
- 禁止使用过多颜色
- 禁止使用渐变背景
- 禁止使用重阴影
- 禁止元素过于拥挤
- 禁止使用花哨的装饰
