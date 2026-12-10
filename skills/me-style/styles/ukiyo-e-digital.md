# Ukiyo-e Digital（浮世绘数字风）

- **Slug**: `ukiyo-e-digital`
- **类型**: visual · **分类**: retro
- **关键词**: 浮世绘、版画、日本、扁平色块、线描、葛饰北斋

## 定位与设计哲学
灵感源自日本浮世绘木版画，以靛蓝、朱红、金叶为主色调，扁平化设计、强烈的轮廓线、波浪纹样和北斋式构图，将传统东方美学融入现代数字界面。

> Inspired by Japanese ukiyo-e woodblock prints, featuring indigo, vermilion, and gold leaf as primary colors, flat design, bold outlines, wave patterns, and Hokusai-style composition -- blending traditional Eastern aesthetics into modern digital interfaces.

Ukiyo-e Digital（浮世绘数字风）将江户时代的木版画艺术转化为现代数字设计语言，保留其独特的扁平透视和色彩分区技法。

核心理念：
- 扁平透视：无景深的层叠式构图
- 色彩分区：大面积的纯色填充和强烈轮廓
- 自然意象：波浪、山川、花鸟的装饰性表达
- 东方韵味：含蓄、留白与意境的美学追求

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#1a3055`
- **Secondary**: `#f5f0e1`
- **Accent**: `#d4553a` · `#c9a227` · `#2a5a8c` · `#747800`
- **typography**: `{"heading":"font-bold tracking-wider","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-4xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"text-xs md:...`
- **border**: `{"width":"border-2","color":"border-[#1a3055]","radius":"rounded-sm","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[2px_2px_0px_#1a3055]","md":"shadow-[4px_4px_0px_#1a3055]","lg":"shadow-[6px_6px_0px_#1a3055]","none":"shadow-none","hover":"hover:shadow-[6px_6px_0px_#1a3055]","focus":"focus:shadow-[2px_2px_0px_#d4553a]","colored":{"indigo":"shadow-[4px_4px_0px...`
- **spacing**: `{"section":"py-12 md:py-20 lg:py-28","container":"px-4 md:px-8 lg:px-12","card":"p-5 md:p-8","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#f5f0e1]","secondary":"bg-[#1a3055]","accent":["bg-[#d4553a]","bg-[#c9a227]","bg-[#2a5a8c]"]},"text":{"primary":"text-[#1a3055]","secondary":"text-[#d4553a]","muted":"text-[#1a3055]/60"},"button":{"primary":"bg-[#d4553a] text-[#f5...`

## 必须遵循（MUST / Do）
- 使用靛蓝、朱红、金叶为主色调
- 采用扁平设计和强烈的轮廓线
- 使用硬边阴影模拟版画质感
- 添加波浪和自然纹样装饰
- 米白色为背景营造和纸质感
- 使用粗体文字配合宽字距
- hover 采用木版错位：硬边偏移阴影 + 小幅位移，不用任何模糊
- active 模拟印章按压：取消阴影并切换朱红边框/文字反馈
- 交互节奏保持短促硬切（duration-75~100, ease-linear）

## 风格红线（NEVER / Don't）
- 禁止使用渐变阴影或柔和模糊
- 禁止使用透明度和玻璃效果
- 禁止使用西式圆角和圆形按钮
- 禁止使用霓虹色或高饱和度现代色彩
- 禁止弹簧式回弹和现代 App 的丝滑动效
- 禁止软阴影与 glassmorphism 破坏木版硬朗质感
