# Dopamine Design（多巴胺设计）

- **Slug**: `dopamine-design`
- **类型**: visual · **分类**: expressive
- **关键词**: 多巴胺、高饱和、霓虹、快乐、大胆、能量

## 定位与设计哲学
高饱和度霓虹配色、大胆排版、充满能量感的视觉冲击力。2025-2026 年度设计趋势，用色彩直接刺激多巴胺分泌，让界面充满快乐和兴奋。

> A high-energy visual style built from saturated neon colors and bold typography. A defining 2025-2026 design trend that uses color to create an immediate sense of joy and excitement.

Dopamine Design 是 2025-2026 年最火热的设计趋势，核心理念是通过高饱和度色彩、大胆排版和充满能量的视觉元素直接刺激用户的愉悦感。

核心理念：
- 色彩爆炸：使用 5-6 种高饱和度颜色，拒绝灰暗和低调
- 大胆排版：超大字号、加粗字重、紧凑行距
- 圆润友好：大圆角、pill 形状、bubble 元素
- 动效活泼：弹性动画、过冲回弹、愉快的 micro-interactions
- 反灰色：最小化灰色使用，用彩色替代中性色

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#ff006e`
- **Secondary**: `#8338ec`
- **Accent**: `#ffbe0b` · `#3a86ff` · `#06d6a0` · `#fb5607`
- **typography**: `{"heading":"font-sans font-black tracking-tight","body":"font-sans text-base font-medium","mono":"font-mono","sizes":{"hero":"text-5xl md:text-7xl font-black tracking-tight leading-[0.95]","h1":"text-3xl md:text-5xl font-extrabold tracking-tight","h2":"text-xl...`
- **border**: `{"width":"border-2","color":"border-[#ff006e]/20","radius":"rounded-3xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_4px_15px_rgba(255,0,110,0.25)]","md":"shadow-[0_8px_30px_rgba(255,0,110,0.4)]","lg":"shadow-[0_12px_40px_rgba(131,56,236,0.5)]","none":"shadow-none","hover":"hover:shadow-[0_12px_40px_rgba(255,0,110,0.6)]","focus":"focus:shadow-[0_0_0_4px_rgba...`
- **spacing**: `{"section":"py-16 md:py-24","container":"px-6 md:px-8","card":"p-6 md:p-8","gap":{"sm":"gap-3","md":"gap-6","lg":"gap-8"}}`
- **colors**: `{"background":{"primary":"bg-white","secondary":"bg-[#f8f0ff]","accent":["bg-[#ff006e]","bg-[#8338ec]","bg-[#3a86ff]"]},"text":{"primary":"text-[#1a1a2e]","secondary":"text-[#1a1a2e]/70","muted":"text-[#1a1a2e]/50"},"button":{"primary":"bg-[#ff006e] text-white...`

## 必须遵循（MUST / Do）
- 使用高饱和度配色 bg-[#ff006e] bg-[#8338ec] bg-[#ffbe0b] bg-[#3a86ff]
- 圆角设为最大 rounded-full rounded-3xl rounded-2xl
- 标题使用超大字号 text-5xl md:text-7xl font-black
- 按钮使用 pill 形状 rounded-full px-8
- 使用彩色阴影 shadow-[0_8px_30px_rgba(255,0,110,0.4)]
- 渐变背景 bg-gradient-to-br from-pink-500 via-purple-500 to-blue-500
- hover 效果加弹性 hover:scale-105 transition-transform
- 使用 emoji 和趣味图标点缀

## 风格红线（NEVER / Don't）
- 禁止大面积使用灰色 text-gray-500 bg-gray-100
- 禁止低饱和度/马卡龙色
- 禁止严肃/商务风格排版
- 禁止使用 serif 字体
