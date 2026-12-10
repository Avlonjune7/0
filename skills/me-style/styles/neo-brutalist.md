# Neo-Brutalist（新野兽派）

- **Slug**: `neo-brutalist`
- **类型**: visual · **分类**: expressive
- **关键词**: 粗边框、硬阴影、无圆角、高对比、功能主义、柔和野兽派、俏皮野兽派

## 定位与设计哲学
大胆的黑色粗边框、硬边缘阴影、无圆角、高对比度配色。源于建筑野兽派，强调功能与原始美学。

> Bold black thick borders, hard-edge shadows, no rounded corners, high-contrast color schemes. Inspired by architectural Brutalism, emphasizing function and raw aesthetics.

Neo-Brutalist（新野兽派）设计风格源于建筑领域的野兽派运动，强调原始、未经修饰的功能美学。在 Web 设计中，这种风格通过大胆的黑色边框、硬边缘阴影、锐利的直角和高对比度的配色方案来表达。

核心理念：
- 功能优先：每个元素都有明确的目的
- 诚实表达：不掩饰结构，不伪装功能
- 大胆直接：用视觉冲击力传达信息
- 反对圆滑：拒绝过度精致，拥抱粗犷

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#000000`
- **Secondary**: `#ffffff`
- **Accent**: `#ff006e` · `#ccff00` · `#00d9ff` · `#ff9500`
- **typography**: `{"heading":"font-black tracking-tight","body":"font-mono","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-4xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"text-xs md...`
- **border**: `{"width":"border-2 md:border-4","color":"border-black","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[2px_2px_0px_0px_rgba(0,0,0,1)] md:shadow-[4px_4px_0px_0px_rgba(0,0,0,1)]","md":"shadow-[4px_4px_0px_0px_rgba(0,0,0,1)] md:shadow-[8px_8px_0px_0px_rgba(0,0,0,1)]","lg":"shadow-[6px_6px_0px_0px_rgba(0,0,0,1)] md:shadow-[12px_12px_0px_0px_rgba(0,0,...`
- **spacing**: `{"section":"py-12 md:py-24 lg:py-32","container":"px-4 md:px-8 lg:px-12","card":"p-4 md:p-6","gap":{"sm":"gap-2 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-8"}}`
- **colors**: `{"background":{"primary":"bg-white","secondary":"bg-black","accent":["bg-[#ff006e]","bg-[#ccff00]","bg-[#00d9ff]","bg-[#ff9500]"]},"text":{"primary":"text-black","secondary":"text-white","muted":"text-gray-700"},"button":{"primary":"bg-[#ff006e] text-white","s...`

## 必须遵循（MUST / Do）
- 使用纯黑边框 border-black border-2 md:border-4
- 使用硬边缘阴影 shadow-[4px_4px_0px_0px_rgba(0,0,0,1)] md:shadow-[8px_8px_0px_0px_rgba(0,0,0,1)]
- 保持直角 rounded-none
- 使用高对比度配色（黑白为主 + 鲜艳强调色）
- 标题使用 font-black，正文使用 font-mono
- 所有样式包含移动端和桌面端响应式值
- 按钮 active:translate-x-[6px] active:translate-y-[6px] active:shadow-none，位移量必须等于原始阴影像素值（Physical Crushing，实体完全压平）
- Hover 背景与阴影默认遵循共享 transition-all duration-200 token；具名 showcase 组件示例使用 150ms ease-out。禁止渐变与 opacity 淡化
- 具名 showcase 卡片的 hover 使用 ease-out duration-150，保持生猛的碰撞感
- 按钮 hover 时增大阴影并向左上角偏移：hover:-translate-y-1 hover:-translate-x-1 hover:shadow-[10px_10px_0px_0px_rgba(0,0,0,1)]

## 风格红线（NEVER / Don't）
- 禁止使用圆角 rounded-lg, rounded-md, rounded-xl
- 禁止使用渐变 bg-gradient-*
- 禁止使用灰色边框 border-gray-*, border-slate-*
- 禁止使用淡入淡出的半透明效果
- 禁止使用 rounded-full（装饰圆除外）
- 禁止按钮 active 状态位移量小于原始阴影像素值（未完全压平，失去碾压感）
- 禁止 hover 背景使用渐变或 opacity 淡化；通用交互遵循 transition-all duration-200 token
- 禁止按钮 hover 时仅用位移替代阴影消失（hover 应增大阴影强调力量，active 才是完全压平）
