# Minimalist Flat（极简扁平风）

- **Slug**: `minimalist-flat`
- **类型**: visual · **分类**: minimal
- **关键词**: 极简、扁平、无阴影、作品集、创意、艺术

## 定位与设计哲学
极致简约的扁平设计，无阴影无渐变，通过颜色和留白创造层次。适合作品集、创意机构、艺术网站。

> Ultra-minimal flat design with no shadows or gradients, creating hierarchy through color and whitespace. Ideal for portfolios, creative agencies, and art websites.

Minimalist Flat 风格追求设计的本质，去除一切不必要的装饰，让内容成为主角。

核心理念：
- 少即是多：每个元素都必须有存在的理由
- 扁平纯粹：拒绝阴影、渐变等仿真效果
- 颜色说话：用色彩区分层次而非光影
- 大量留白：让设计呼吸，突出核心内容

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#000000`
- **Secondary**: `#ffffff`
- **Accent**: `#ff3366` · `#00d4aa` · `#ffcc00` · `#b45700`
- **typography**: `{"heading":"font-bold tracking-tight","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-3xl","h3":"text-lg md:text-xl","body":"text-sm md:text-base","small":"text-xs md:t...`
- **border**: `{"width":"border-2","color":"border-black","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-none","lg":"shadow-none","none":"shadow-none","hover":"shadow-none","focus":"shadow-none","colored":{}}`
- **spacing**: `{"section":"py-16 md:py-24 lg:py-32","container":"px-4 md:px-8 lg:px-16","card":"p-6 md:p-8","gap":{"sm":"gap-4 md:gap-6","md":"gap-6 md:gap-8","lg":"gap-8 md:gap-12"}}`
- **colors**: `{"background":{"primary":"bg-white","secondary":"bg-black","accent":["bg-[#ff3366]","bg-[#00d4aa]","bg-[#ffcc00]"]},"text":{"primary":"text-black","secondary":"text-white","muted":"text-gray-500"},"button":{"primary":"bg-black text-white border-2 border-black"...`

## 必须遵循（MUST / Do）
- 使用纯色背景 bg-white, bg-black, bg-[accent]
- 边框使用 border-2 border-black 或无边框
- 圆角保持一致：全部 rounded-none 或全部 rounded-full
- 使用高对比度配色
- 大量使用留白 space-y-12 md:space-y-24
- 文字使用纯黑或纯白 text-black, text-white
- 悬停使用颜色变化而非阴影

## 风格红线（NEVER / Don't）
- 禁止使用任何阴影 shadow-*
- 禁止使用渐变 bg-gradient-*
- 禁止使用透明度低于 0.5 的颜色
- 禁止混用不同的圆角值
- 禁止使用灰色文字（除非是有意为之）
- 禁止使用图案背景
