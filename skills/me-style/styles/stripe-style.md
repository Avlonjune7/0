# Stripe Style（Stripe 风格）

- **Slug**: `stripe-style`
- **类型**: visual · **分类**: modern
- **关键词**: Stripe、金融、支付、SaaS、开发者、专业、科技

## 定位与设计哲学
精致专业的金融科技风格，以 Stripe 紫为主色调，配合渐变网格背景、精致卡片阴影和流畅动画，适合支付产品和开发者工具。

> A refined and professional fintech style featuring Stripe purple as the primary color, complemented by gradient grid backgrounds, elegant card shadows, and smooth animations, ideal for payment products and developer tools.

Stripe Style 是一种源于 Stripe 的精致设计风格，以其标志性的紫色和专业的视觉语言著称。通过渐变网格背景、精致的卡片阴影和流畅的动画，传达信任感和技术实力。

核心理念：
- 专业信任：精致的设计传达可靠性
- 技术感：网格背景和代码元素展示技术实力
- 品牌一致：Stripe 紫贯穿整个设计
- 流畅体验：微妙的动画增强交互感

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#635bff`
- **Secondary**: `#0a2540`
- **Accent**: `#00d4ff` · `#7a73ff` · `#80e9ff` · `#9f9aff`
- **typography**: `{"heading":"font-semibold text-[#0a2540]","body":"text-gray-600","mono":"font-mono text-sm","sizes":{"hero":"text-5xl md:text-7xl","h1":"text-4xl md:text-5xl","h2":"text-3xl md:text-4xl","h3":"text-xl md:text-2xl","body":"text-base","small":"text-sm"}}`
- **border**: `{"width":"border","color":"border-gray-200","radius":"rounded-lg","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_1px_2px_rgba(0,0,0,0.05)]","md":"shadow-[0_2px_4px_rgba(0,0,0,0.04),0_8px_16px_rgba(0,0,0,0.08)]","lg":"shadow-[0_4px_8px_rgba(0,0,0,0.06),0_16px_32px_rgba(0,0,0,0.1)]","none":"shadow-none","hover":"hover:shadow-[0_4px_8px_rgba(0,0,0,0.06),0_1...`
- **spacing**: `{"section":"py-16 md:py-24","container":"px-6 md:px-8","card":"p-6 md:p-8","gap":{"sm":"gap-4","md":"gap-6","lg":"gap-8"}}`
- **colors**: `{"background":{"primary":"bg-white","secondary":"bg-[#f6f9fc]","accent":["bg-[#635bff]","bg-[#0a2540]","bg-gradient-to-r from-[#635bff] to-[#00d4ff]"]},"text":{"primary":"text-[#0a2540]","secondary":"text-gray-600","muted":"text-gray-400"},"button":{"primary":...`

## 必须遵循（MUST / Do）
- 使用 Stripe 紫 #635bff 作为主色调
- 添加渐变网格背景增加技术感
- 使用精致的多层阴影
- 保持适中的圆角 rounded-lg 或 rounded-xl
- 使用流畅的过渡动画
- 代码块使用深色背景
- Fluid SaaS Motion: button hover uses `hover:-translate-y-0.5 transition-all duration-[300ms] ease-out` — SaaS products feel responsive but never jarring, always smooth and controlled
- Floating Matrix: card hover lifts with `hover:-translate-y-1 hover:shadow-[0_12px_30px_rgba(0,0,0,0.08)] transition-all duration-[400ms] ease-out` — the card floats up as if becoming interactive
- Liquid Gradient Focus: button uses inset highlight `shadow-[0_2px_5px_rgba(99,91,255,0.4),inset_0_1px_0_rgba(255,255,255,0.2)]` — simulates light catching the convex surface of a real button
- Hairline Crispness: active press uses `active:scale-[0.98] active:translate-y-0 active:shadow-[inset_0_2px_4px_rgba(0,0,0,0.2)]` — button physically depresses on click, inset shadow replaces outer glow

## 风格红线（NEVER / Don't）
- 禁止使用过于鲜艳的配色
- 禁止使用过大的圆角
- 禁止使用粗糙的阴影
- 禁止忽略网格背景元素
- 禁止使用不专业的字体
- 禁止使用 `hover:scale-*`（Stripe 按钮只上浮，不放大——放大破坏精密感）
- 禁止省略 inset 高光阴影（Liquid Gradient Focus 是 Stripe 按钮质感的核心，不可省略）
- 禁止使用 `ease-in-out` 或 `ease`（Stripe 动画总是 `ease-out`——出发快、落地轻）
