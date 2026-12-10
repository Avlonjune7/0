# Neo-Brutalist Soft（柔和野兽派）

- **Slug**: `neo-brutalist-soft`
- **类型**: visual · **分类**: expressive
- **关键词**: 柔和野兽派、温和对比、浅色阴影、细边框、淡彩

## 定位与设计哲学
Neo-Brutalist 的温和版本。保留硬边缘阴影和无圆角特性，但使用更柔和的配色、较细的边框和更温和的对比度。

> A gentler version of Neo-Brutalist. Retains hard-edge shadows and no-rounded-corner characteristics, but uses softer colors, thinner borders, and milder contrast.

Neo-Brutalist Soft（柔和野兽派）是原版 Neo-Brutalist 的温和变体。它保留了核心的结构特征——无圆角、硬边缘阴影、hover 位移效果——但通过以下方式软化了视觉冲击：

调整策略：
- 边框从 4px 减为 2px
- 阴影颜色使用灰色而非纯黑
- 配色使用柔和的马卡龙色调
- 对比度适度降低，更护眼

适用场景：需要野兽派风格但目标用户偏好温和视觉的产品

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#1a1a1a`
- **Secondary**: `#f5f5f5`
- **Accent**: `#f472b6` · `#a3e635` · `#38bdf8` · `#fbbf24`
- **typography**: `{"heading":"font-bold tracking-tight","body":"font-mono","mono":"font-mono","sizes":{"hero":"text-3xl md:text-5xl lg:text-7xl","h1":"text-3xl md:text-4xl","h2":"text-xl md:text-2xl","h3":"text-lg md:text-xl","body":"text-sm md:text-base","small":"text-xs md:te...`
- **border**: `{"width":"border-2","color":"border-gray-800","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[3px_3px_0px_0px_rgba(0,0,0,0.15)]","md":"shadow-[4px_4px_0px_0px_rgba(0,0,0,0.2)]","lg":"shadow-[6px_6px_0px_0px_rgba(0,0,0,0.2)]","none":"shadow-none","hover":"hover:shadow-none","focus":"focus:shadow-[4px_4px_0px_0px_rgba(56,189,248,0.3)]","co...`
- **spacing**: `{"section":"py-10 md:py-16 lg:py-24","container":"px-4 md:px-8 lg:px-12","card":"p-4 md:p-6","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-8"}}`
- **colors**: `{"background":{"primary":"bg-[#f5f5f5]","secondary":"bg-white","accent":["bg-[#f472b6]","bg-[#a3e635]","bg-[#38bdf8]","bg-[#fbbf24]"]},"text":{"primary":"text-gray-800","secondary":"text-white","muted":"text-gray-600"},"button":{"primary":"bg-pink-400 text-whi...`

## 必须遵循（MUST / Do）
- 保持无圆角 rounded-none
- 使用较细边框 border-2 border-gray-800（非纯黑）
- 使用灰色阴影 shadow-[4px_4px_0px_0px_rgba(0,0,0,0.2)]
- 配色使用柔和版本（如 pink-400 而非 #ff006e）
- hover 阴影消失 + 位移效果保留
- 背景使用浅灰 bg-gray-50 而非纯白
- 文字使用深灰 text-gray-800 而非纯黑

## 风格红线（NEVER / Don't）
- 禁止圆角
- 禁止纯黑边框 border-black
- 禁止高饱和度的纯色
- 禁止纯黑背景
- 禁止渐变
