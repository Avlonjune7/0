# Monochrome（单色极简）

- **Slug**: `monochrome`
- **类型**: visual · **分类**: minimal
- **关键词**: 单色、黑白、灰阶、极简、无色彩、高级感、摄影、建筑

## 定位与设计哲学
纯黑白灰的极致单色设计，通过精确的灰阶层次、字重对比和负空间构建视觉层次，不依赖任何色彩即达到高级感。适合摄影、建筑和高端品牌。

> An ultimate monochrome design in pure black, white, and gray, building visual hierarchy through precise grayscale levels, font-weight contrast, and negative space without relying on any color. Ideal for photography, architecture, and premium brands.

单色极简（Monochrome）是对色彩的彻底放弃，仅凭黑、白、灰三者的精确调度构建完整的视觉层次。

核心理念：
- 零色相依赖：不使用任何带有色相（hue）的颜色，所有视觉信息由灰阶传达
- 灰阶层次：通过 #111111 到 #fafafa 之间的精确灰度梯度建立信息优先级
- 字重对比：以 font-light 与 font-bold 的差异替代色彩区分
- 负空间构图：大量留白不是空白，是设计的一部分
- 网格秩序：严格的网格系统确保每一个元素都有精确的位置

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#111111`
- **Secondary**: `#fafafa`
- **Accent**: `#666666` · `#999999` · `#cccccc` · `#666666`
- **typography**: `{"heading":"font-bold tracking-tight","body":"font-light","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-4xl","h3":"text-lg md:text-xl","body":"text-sm md:text-base","small":"text-xs"}}`
- **border**: `{"width":"border","color":"border-[#e5e5e5]","radius":"rounded-sm","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-sm","md":"shadow-sm","lg":"shadow-md","none":"shadow-none","hover":"shadow-sm","focus":"ring-1 ring-[#cccccc]","colored":{}}`
- **spacing**: `{"section":"py-16 md:py-24","container":"px-6 md:px-8","card":"p-6","gap":{"sm":"gap-4","md":"gap-6","lg":"gap-8"}}`
- **colors**: `{"background":{"primary":"bg-[#fafafa]","secondary":"bg-[#f5f5f5]","accent":["bg-[#e5e5e5]","bg-[#cccccc]","bg-[#111111]"]},"text":{"primary":"text-[#111111]","secondary":"text-[#666666]","muted":"text-[#999999]"},"button":{"primary":"bg-[#111111] text-[#fafaf...`

## 必须遵循（MUST / Do）
- 使用纯灰色调背景 bg-[#fafafa] 或 bg-white
- 主要文字使用深灰 text-[#111111]，次要文字 text-[#666666]
- 通过 font-light 和 font-bold 的字重对比建立层次
- 大量负空间留白 py-24 px-8
- 极细边框分隔 border-[#e5e5e5]
- 网格布局对齐 grid-based layout

## 风格红线（NEVER / Don't）
- 禁止使用任何带色相的颜色（无 blue/red/green/pink 等）
- 禁止使用 rounded-full 圆形圆角
- 禁止使用重阴影 shadow-lg shadow-xl shadow-2xl
- 禁止使用渐变 bg-gradient-to-*
