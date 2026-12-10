# Cel Shading（赛璐璐动画风）

- **Slug**: `cel-shading`
- **类型**: visual · **分类**: expressive
- **关键词**: 赛璐璐、卡通、轮廓线、平面阴影、动画、游戏、toon、bold

## 定位与设计哲学
模拟传统动画赛璐璃片的渲染风格，粗黑轮廓线、平面色块填充、无渐变阴影和鲜艳饱和色彩，充满卡通游戏的活力感。

> A rendering style inspired by traditional cel animation, featuring bold black outlines, flat color fills, hard shadows without gradients, and vivid saturated colors full of cartoon and game energy.

赛璐璐动画风（Cel Shading / Toon Shading）模拟传统手绘动画的视觉效果。

核心理念：
- 粗黑轮廓：所有元素都有明确的3px黑色边框
- 平面色块：使用纯色填充，无渐变
- 硬阴影：阴影是实体位移，不是模糊
- 高饱和度：色彩鲜艳、对比强烈
- 游戏化 UI：按钮、卡片像游戏菜单一样生动有趣
- 动画抽帧感：交互极短促，模拟关键帧而非丝滑过渡

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#1a1a2e`
- **Secondary**: `#fafaf5`
- **Accent**: `#e63946` · `#4ea8de` · `#2ecc71` · `#f1c40f`
- **typography**: `{"heading":"font-black uppercase tracking-tight","body":"font-bold","mono":"font-mono font-bold","sizes":{"hero":"text-4xl md:text-6xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-4xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base"...`
- **border**: `{"width":"border-[3px]","color":"border-[#1a1a2e]","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[2px_2px_0_#1a1a2e]","md":"shadow-[3px_3px_0_#1a1a2e]","lg":"shadow-[4px_4px_0_#1a1a2e]","none":"shadow-none","hover":"hover:shadow-[1px_1px_0_#1a1a2e]","focus":"focus:shadow-[3px_3px_0_#1a1a2e]","colored":{"red":"shadow-[3px_3px_0_#e63946]","blu...`
- **spacing**: `{"section":"py-12 md:py-20","container":"px-4 md:px-8","card":"p-6","gap":{"sm":"gap-3","md":"gap-6","lg":"gap-8"}}`
- **colors**: `{"background":{"primary":"bg-[#fafaf5]","secondary":"bg-white","accent":["bg-[#e63946]","bg-[#4ea8de]","bg-[#2ecc71]","bg-[#f1c40f]"]},"text":{"primary":"text-[#1a1a2e]","secondary":"text-[#1a1a2e]/60","muted":"text-[#1a1a2e]/40"},"button":{"primary":"bg-[#e63...`

## 必须遵循（MUST / Do）
- 所有元素使用3px粗黑边框 border-[3px] border-[#1a1a2e]
- 硬阴影效果 shadow-[3px_3px_0_#1a1a2e]
- 使用纯色填充，不使用渐变 bg-[#e63946]
- 字体加粗 font-black uppercase
- 点击交互：阴影缩小+位移 hover:translate-x-0.5
- 高饱和度配色：红、蓝、绿、黄
- 使用极短 duration-75，模拟动画抽帧感
- active 时 scale-x-110 scale-y-90 Squash & Stretch
- hover 时白色高光斜条纹扫过按钮

## 风格红线（NEVER / Don't）
- 禁止使用渐变色（保持平面色块）
- 禁止使用细边框 border
- 禁止使用低饱和度或灰色调
- 禁止使用丝滑的 duration-300 以上过渡（太柔和）
- 禁止使用 ease-in-out（卡通物理用 linear 或 ease-in）
