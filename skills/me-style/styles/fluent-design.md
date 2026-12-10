# Fluent Design（流利设计）

- **Slug**: `fluent-design`
- **类型**: visual · **分类**: modern
- **关键词**: Fluent、微软、亚克力、Reveal、光效、深度、动效

## 定位与设计哲学
微软推出的设计系统，融合了光效、深度、动效、材质和缩放五大元素，打造自然直观的跨平台体验。

> Microsoft's design system integrating five key elements -- light, depth, motion, material, and scale -- to create natural and intuitive cross-platform experiences.

Fluent Design System（流利设计系统）是微软于 2017 年推出的设计语言，旨在创造跨设备的一致体验。

核心五元素：
- Light（光）：通过光效指示焦点和交互
- Depth（深度）：创造层次感和空间感
- Motion（动效）：自然流畅的过渡动画
- Material（材质）：亚克力等半透明材质
- Scale（缩放）：适应不同尺寸的设备

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#0078d4`
- **Secondary**: `#106ebe`
- **Accent**: `#ffb900` · `#e81123` · `#00cc6a` · `#3bf022`
- **typography**: `{"heading":"font-sans font-semibold tracking-tight","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-4xl md:text-5xl lg:text-6xl","h1":"text-3xl md:text-4xl","h2":"text-2xl md:text-3xl","h3":"text-lg md:text-xl","body":"text-sm md:text-base","small"...`
- **border**: `{"width":"border","color":"border-[#e1e1e1]","radius":"rounded-md md:rounded-lg","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_1.6px_3.6px_rgba(0,0,0,0.13),0_0.3px_0.9px_rgba(0,0,0,0.1)]","md":"shadow-[0_3.2px_7.2px_rgba(0,0,0,0.13),0_0.6px_1.8px_rgba(0,0,0,0.1)]","lg":"shadow-[0_6.4px_14.4px_rgba(0,0,0,0.13),0_1.2px_3.6px_rgba(0,0,0,0.1)]","none":"shadow-none","hover...`
- **spacing**: `{"section":"py-10 md:py-16 lg:py-24","container":"px-4 md:px-6 lg:px-8","card":"p-4 md:p-5","gap":{"sm":"gap-2 md:gap-3","md":"gap-3 md:gap-4","lg":"gap-4 md:gap-6"}}`
- **colors**: `{"background":{"primary":"bg-white","secondary":"bg-[#f3f2f1]","accent":["bg-[#0078d4]","bg-[#106ebe]","bg-[#005a9e]","bg-[#deecf9]"]},"text":{"primary":"text-[#323130]","secondary":"text-[#605e5c]","muted":"text-[#a19f9d]"},"button":{"primary":"bg-[#0078d4] t...`

## 必须遵循（MUST / Do）
- 使用亚克力（Acrylic）半透明效果 bg-white/70 backdrop-blur-xl
- 添加 Reveal 高亮边框效果（hover 时 border-white/60）
- 使用微软标志性蓝色 bg-[#0078d4]
- 保持简洁现代的布局
- 使用 Z 轴深度：hover:-translate-y-0.5 搭配阴影层级提升
- 使用 Segoe UI 字体风格
- 按钮 active:scale-[0.97] 触觉按压确认
- 所有可交互元素 focus:ring-2 focus:ring-[#0078d4] focus:ring-offset-2
- 卡片 hover:-translate-y-1 + 阴影扩张（亚克力材质浮起）
- 图标容器 hover 时蓝色填充 + group-hover:scale-105 微交互

## 风格红线（NEVER / Don't）
- 禁止过度使用亚克力效果
- 禁止使用不协调的配色
- 禁止忽略焦点状态
- 禁止使用过重的阴影（Fluent 阴影是柔和分层的）
- 禁止按钮缺少 active:scale-[0.97]（无触觉确认）
- 禁止 focus:ring 缺少 focus:ring-offset-2
- 禁止动画超过 duration-200（Fluent 是流畅利落的，不是缓慢漂移的）
