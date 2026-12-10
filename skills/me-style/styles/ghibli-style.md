# Ghibli Style（吉卜力风格）

- **Slug**: `ghibli-style`
- **类型**: visual · **分类**: expressive
- **关键词**: 吉卜力、宫崎骏、手绘、治愈、自然、梦幻、动画

## 定位与设计哲学
灵感源自吉卜力工作室动画的设计风格，温暖柔和的色调、手绘质感、自然元素和梦幻氛围，传递治愈与诗意。

> A design style inspired by Studio Ghibli animations, featuring warm soft tones, hand-drawn textures, natural elements, and a dreamy atmosphere that conveys healing and poetry.

Ghibli Style（吉卜力风格）受日本吉卜力工作室动画影响，以温暖、治愈、富有诗意的视觉语言著称。

核心理念：
- 手绘质感：保留手工绘制的温度和不完美
- 自然主题：云朵、森林、天空等自然元素
- 柔和色调：温暖的大地色系和天空色
- 梦幻氛围：创造宁静治愈的视觉体验

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#7cb9a8`
- **Secondary**: `#f4e4bc`
- **Accent**: `#e8a87c` · `#85cdca` · `#c38d94` · `#9ec069`
- **typography**: `{"heading":"font-sans font-semibold tracking-normal","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-3xl md:text-5xl lg:text-6xl","h1":"text-2xl md:text-4xl","h2":"text-xl md:text-3xl","h3":"text-lg md:text-xl","body":"text-sm md:text-base","small"...`
- **border**: `{"width":"border","color":"border-[#7cb9a8]/40","radius":"rounded-2xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_2px_8px_rgba(124,185,168,0.15)]","md":"shadow-[0_4px_16px_rgba(124,185,168,0.2)]","lg":"shadow-[0_8px_32px_rgba(124,185,168,0.25)]","none":"shadow-none","hover":"hover:shadow-[0_8px_24px_rgba(124,185,168,0.3)]","focus":"focus:shadow-[0_4px_16p...`
- **spacing**: `{"section":"py-12 md:py-20 lg:py-28","container":"px-4 md:px-8 lg:px-12","card":"p-5 md:p-8","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-8"}}`
- **colors**: `{"background":{"primary":"bg-[#f4e4bc]","secondary":"bg-[#7cb9a8]","accent":["bg-[#7cb9a8]","bg-[#e8c07a]","bg-[#d4a574]","bg-[#8fb996]"]},"text":{"primary":"text-[#3a3226]","secondary":"text-[#5a4f42]","muted":"text-[#8a7a6a]"},"button":{"primary":"bg-[#7cb9a...`

## 必须遵循（MUST / Do）
- 使用柔和温暖的色调
- 添加手绘风格的插图或边框
- 融入自然元素（云、树、花）
- 使用圆润柔和的形状
- 添加微妙的纹理效果
- 创造梦幻般的渐变背景
- 交互动效保持微风感（duration-500 到 700，轻微浮动和小角度旋转）

## 风格红线（NEVER / Don't）
- 禁止使用过于锐利的边缘
- 禁止使用高对比的刺眼配色
- 禁止使用冰冷的科技感元素
- 禁止过于复杂的动效
- 禁止快速硬切与突兀的高频动效
