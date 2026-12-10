# Gothic（哥特式风）

- **Slug**: `gothic`
- **类型**: visual · **分类**: retro
- **关键词**: 哥特、暗黑、尖拱、华丽、神秘、中世纪

## 定位与设计哲学
中世纪哥特建筑美学，尖拱、玫瑰窗、手抄本装饰、大教堂氛围。深紫与血红配色，金色装饰线条，充满黑暗而庄严的神秘气息。

> Medieval Gothic architectural aesthetics -- pointed arches, rose windows, manuscript decorations, and cathedral atmosphere. Deep purple and blood red palette with gold ornamental lines, filled with dark and solemn mystery.

Gothic（哥特式）设计灵感源自中世纪晚期的大教堂建筑和手抄本装饰艺术，强调垂直线条、尖拱结构和精致的装饰纹样。

核心理念：
- 大教堂美学：尖拱、飞扶壁和玫瑰窗的结构之美
- 黑暗庄严：深色调营造神秘而肃穆的氛围
- 金色点缀：以金色装饰线条和细节突出奢华感
- 手抄本风格：繁复的装饰边框和花体字

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#2d1b4e`
- **Secondary**: `#8b1a1a`
- **Accent**: `#c9a227` · `#0a0a0a` · `#4a2d6e` · `#4bc542`
- **typography**: `{"heading":"font-serif tracking-wider uppercase","body":"font-serif","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-4xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":...`
- **border**: `{"width":"border-2","color":"border-[#c9a227]/40","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_2px_8px_rgba(10,10,10,0.6)]","md":"shadow-[0_4px_16px_rgba(10,10,10,0.7)]","lg":"shadow-[0_8px_30px_rgba(10,10,10,0.8)]","none":"shadow-none","hover":"hover:shadow-[0_6px_24px_rgba(201,162,39,0.4)]","focus":"focus:shadow-[0_0_16px_rgba(201,162...`
- **spacing**: `{"section":"py-12 md:py-20 lg:py-28","container":"px-4 md:px-8 lg:px-12","card":"p-5 md:p-8","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#0a0a0a]","secondary":"bg-[#2d1b4e]","accent":["bg-[#8b1a1a]","bg-[#c9a227]","bg-[#4a2d6e]"]},"text":{"primary":"text-[#c9a227]","secondary":"text-[#8b1a1a]","muted":"text-[#c9a227]/50"},"button":{"primary":"bg-[#2d1b4e] text-[#c9...`

## 必须遵循（MUST / Do）
- 使用深紫、血红、黑色为主色调
- 添加金色装饰线条和边框
- 使用衬线字体传达古典感
- 营造黑暗、神秘的氛围
- 使用尖拱形状和哥特式图案
- 添加精致的装饰纹样
- 交互以缓慢光影增强为主，保持庄严厚重感

## 风格红线（NEVER / Don't）
- 禁止使用明亮欢快的配色
- 禁止使用圆润可爱的元素
- 禁止使用现代无衬线字体作为主标题
- 禁止使用过于简约的设计
- 禁止快速抖动、弹性跳动等轻浮动效
