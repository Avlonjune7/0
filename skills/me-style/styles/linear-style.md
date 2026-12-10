# Linear Style（Linear 风格）

- **Slug**: `linear-style`
- **类型**: visual · **分类**: minimal
- **关键词**: Linear、极简、暗色、开发者、精确、工具

## 定位与设计哲学
受 Linear 应用启发的极简暗色设计风格。精确的排版、克制的动效、开发者审美的极致表达。深色背景配合微妙的渐变和精细的边框。

> A restrained dark interface inspired by Linear, combining precise typography, subtle motion, fine borders, and a polished developer-tool aesthetic.

Linear Style 源自备受开发者推崇的项目管理工具 Linear。其设计理念是"每一个像素都有目的"。

核心理念：
- 深色优先：几乎纯黑的背景（#0a0a0b），让内容成为唯一焦点
- 精确排版：Inter 字体，letter-spacing 微调，恰到好处的行高
- 克制渐变：紫色渐变仅用于主要 CTA 和品牌元素
- 微妙边框：1px 的半透明白色边框划分层级
- 无多余装饰：没有阴影、没有圆角过大的元素、没有花哨的效果

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#5e6ad2`
- **Secondary**: `#0a0a0b`
- **Accent**: `#f2c94c` · `#27ae60` · `#eb5757` · `#2d9cdb`
- **typography**: `{"heading":"font-sans font-semibold tracking-tight","body":"font-sans text-sm","mono":"font-mono","sizes":{"hero":"text-4xl font-semibold tracking-tight","h1":"text-2xl font-semibold tracking-tight","h2":"text-xl font-semibold tracking-tight","h3":"text-base f...`
- **border**: `{"width":"border","color":"border-white/10","radius":"rounded-lg","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-none","lg":"shadow-none","none":"shadow-none","hover":"shadow-none","focus":"shadow-none","colored":{}}`
- **spacing**: `{"section":"py-12 md:py-20","container":"px-4 md:px-8","card":"p-5","gap":{"sm":"gap-1.5","md":"gap-3","lg":"gap-5"}}`
- **colors**: `{"background":{"primary":"bg-[#0a0a0b]","secondary":"bg-white/[0.03]","accent":["bg-[#5e6ad2]"]},"text":{"primary":"text-white","secondary":"text-zinc-400","muted":"text-zinc-500"},"button":{"primary":"bg-gradient-to-r from-[#5e6ad2] to-[#8b5cf6] text-white","...`

## 必须遵循（MUST / Do）
- 背景使用近黑 bg-[#0a0a0b] 或 bg-zinc-950
- 文字使用 text-white 和 text-zinc-400 双层级
- 边框使用 border border-white/10
- 按钮渐变 bg-gradient-to-r from-[#5e6ad2] to-[#8b5cf6]
- 字体使用 Inter，tracking-tight 或 -tracking-[0.01em]
- 交互使用 opacity 变化而非颜色变化 hover:text-white
- 圆角克制 rounded-lg 为最大值
- 使用 backdrop-blur-sm 为浮层增加质感

## 风格红线（NEVER / Don't）
- 禁止使用白色/浅色背景（暗色是根基）
- 禁止使用彩色阴影或大面积阴影
- 禁止使用多种字体（只用 Inter）
- 禁止使用饱和度过高的颜色（除品牌紫色外）
- 禁止装饰性元素（渐变背景、blob、噪点纹理等）
