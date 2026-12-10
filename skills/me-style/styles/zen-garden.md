# Zen Garden（枯山水）

- **Slug**: `zen-garden`
- **类型**: visual · **分类**: minimal
- **关键词**: 枯山水、日式、禅、砂纹、石组、苔藓、冥想、庭园、karesansui

## 定位与设计哲学
日本枯山水庭园的数字化诠释，以砂纹、石组、苔藓为灵感，追求极致静谧与冥想感。沙白与苔绿的搭配传递出自然之道的宁静力量。

> A digital interpretation of Japanese Karesansui dry landscape gardens, inspired by raked sand patterns, stone arrangements, and moss, pursuing ultimate tranquility and meditative calm. The pairing of sand white and moss green conveys the serene power of nature.

枯山水（Karesansui）是日本禅宗庭园的最高表现形式。

核心理念：
- 以砂代水：白砂上的纹路象征水面的涟漪与波纹，无水却见水
- 石组之美：精心放置的石组代表山岳与岛屿，以少胜多
- 苔藓之生：苔绿是时间沉淀的痕迹，是静中有动的生命力
- 冥想之境：整座庭园是一个供人静观、内省的空间
- 借景与留白：将周围自然纳入构图，空间本身即是表达

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#4a5548`
- **Secondary**: `#f5f3ee`
- **Accent**: `#8a9a7b` · `#c4bba8` · `#7a7062` · `#799d91`
- **typography**: `{"heading":"font-serif font-light tracking-wide","body":"font-serif font-light","mono":"font-mono font-light","sizes":{"hero":"text-3xl md:text-5xl lg:text-6xl","h1":"text-2xl md:text-4xl","h2":"text-xl md:text-2xl","h3":"text-lg md:text-xl","body":"text-sm md...`
- **border**: `{"width":"border","color":"border-[#c4bba8]/30","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-sm","lg":"shadow-sm","none":"shadow-none","hover":"hover:shadow-sm","focus":"focus:ring-1 focus:ring-[#8a9a7b]/20","colored":{}}`
- **spacing**: `{"section":"py-24 md:py-32 lg:py-40","container":"px-8 md:px-16 lg:px-24","card":"p-8 md:p-10","gap":{"sm":"gap-6","md":"gap-10","lg":"gap-16"}}`
- **colors**: `{"background":{"primary":"bg-[#f5f3ee]","secondary":"bg-[#ede9e1]","accent":["bg-[#8a9a7b]/10","bg-[#c4bba8]/10","bg-[#7a7062]/10"]},"text":{"primary":"text-[#4a5548]","secondary":"text-[#7a7062]","muted":"text-[#c4bba8]"},"button":{"primary":"bg-transparent b...`

## 必须遵循（MUST / Do）
- 使用沙白色背景 bg-[#f5f3ee]
- 苔藓绿作为重点色 text-[#8a9a7b]
- 极致留白，慷慨的垂直间距 py-32
- 纤细自然的边框 border-[#c4bba8]/30
- 衬线字体搭配轻字重 font-serif font-light
- 非常缓慢的过渡动画 transition duration-700

## 风格红线（NEVER / Don't）
- 禁止使用明亮鲜艳的色彩
- 禁止使用厚重边框和粗线条
- 禁止使用快速动画和弹跳效果
- 禁止密集排列元素，留白是核心
