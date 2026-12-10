# Watercolor Style（水彩画风）

- **Slug**: `watercolor-style`
- **类型**: visual · **分类**: expressive
- **关键词**: 水彩、渐变、柔和、纸张、艺术、流动、诗意

## 定位与设计哲学
灵感源自水彩画的设计风格，柔和的颜色渐变、模糊的边缘效果、纸张质感背景和流动的色彩扩散，传递艺术感与诗意。

> A design style inspired by watercolor painting, featuring soft color gradients, blurred edge effects, paper texture backgrounds, and flowing color diffusion, conveying artistry and poetry.

Watercolor Style 是一种模拟水彩画效果的设计风格，通过柔和的颜色渐变、模糊的边缘和流动的色彩扩散，为界面注入艺术气息和诗意感受。

核心理念：
- 流动感：颜色像水彩一样自然渗透和扩散
- 柔和边缘：没有硬朗的边界线，一切都柔和过渡
- 纸张质感：底层保留水彩纸的温暖纹理
- 透明叠加：水彩的半透明特性，颜色层层叠加

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#4a6fa5`
- **Secondary**: `#faf8f5`
- **Accent**: `#e8a87c` · `#85cdca` · `#c38d94` · `#d4a373`
- **typography**: `{"heading":"font-serif font-light tracking-wide","body":"font-sans font-light","mono":"font-mono","sizes":{"hero":"text-3xl md:text-5xl lg:text-6xl","h1":"text-2xl md:text-4xl","h2":"text-xl md:text-3xl","h3":"text-lg md:text-xl","body":"text-sm md:text-base",...`
- **border**: `{"width":"border","color":"border-[#4a6fa5]/20","radius":"rounded-2xl md:rounded-3xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_2px_10px_rgba(74,111,165,0.1)]","md":"shadow-[0_4px_20px_rgba(74,111,165,0.12)]","lg":"shadow-[0_8px_30px_rgba(74,111,165,0.15)]","none":"shadow-none","hover":"hover:shadow-[0_8px_30px_rgba(74,111,165,0.2)]","focus":"focus:shadow-[0_4px_20px_r...`
- **spacing**: `{"section":"py-12 md:py-20 lg:py-28","container":"px-4 md:px-8 lg:px-12","card":"p-5 md:p-8","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#faf8f5]","secondary":"bg-[#f0ebe3]","accent":["bg-[#4a6fa5]/20","bg-[#b4788c]/20","bg-[#78a082]/20","bg-[#c9a84c]/20"]},"text":{"primary":"text-[#3a3a3a]","secondary":"text-[#4a6fa5]","muted":"text-[#8a8a8a]"},"button":{"primary"...`

## 必须遵循（MUST / Do）
- 使用柔和的渐变 bg-gradient-to-* 模拟水彩渗透
- 使用半透明色彩 opacity 或 rgba 模拟水彩透明
- 使用大圆角 rounded-3xl 或 rounded-full 柔化边缘
- 使用温暖的纸张色背景 bg-[#faf8f5]
- 使用柔和的阴影 shadow-lg 配合低透明度
- 使用衬线字体增加艺术感

## 风格红线（NEVER / Don't）
- 禁止使用硬边框 border-4 border-black
- 禁止使用纯黑色背景
- 禁止使用直角 rounded-none
- 禁止使用过于饱和或刺眼的颜色
