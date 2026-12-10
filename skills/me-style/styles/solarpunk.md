# Solarpunk（太阳朋克）

- **Slug**: `solarpunk`
- **类型**: visual · **分类**: modern
- **关键词**: 太阳朋克、生态未来、可持续、绿色科技、乌托邦、自然

## 定位与设计哲学
乐观的生态未来主义风格，融合自然与科技的和谐美学。有机曲线、植物元素、温暖渐变、柔和圆角。适合环保、可持续发展、绿色科技产品。

> An optimistic eco-futurism style blending nature and technology in harmonious aesthetics. Organic curves, plant elements, warm gradients, and soft rounded corners. Ideal for eco-friendly, sustainable development, and green tech products.

Solarpunk 风格源自对未来的乐观想象，描绘人与自然和谐共存的世界。通过有机曲线、植物元素和温暖色调传递希望与生机。

核心理念：
- 自然融合：将植物与科技元素有机结合
- 温暖色调：叶绿、金黄、天蓝构成温暖调色板
- 有机曲线：使用柔和圆角和流动线条
- 乐观情感：明亮、清新、充满生命力的视觉语言

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#4ade80`
- **Secondary**: `#fbbf24`
- **Accent**: `#38bdf8` · `#a16207` · `#fef3c7` · `#b692ff`
- **typography**: `{"heading":"font-bold","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"text-xs"}}`
- **border**: `{"width":"border","color":"border-green-200","radius":"rounded-2xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-md shadow-green-100/40","md":"shadow-lg shadow-green-200/40","lg":"shadow-xl shadow-green-200/50","none":"shadow-none","hover":"shadow-xl shadow-green-300/50","focus":"shadow-lg shadow-green-200/40","colored":{"green":"shadow-lg shadow-green-300/...`
- **spacing**: `{"section":"py-16 md:py-24","container":"px-4 md:px-8","card":"p-6","gap":{"sm":"gap-4","md":"gap-6","lg":"gap-8"}}`
- **colors**: `{"background":{"primary":"bg-[#f0fdf4]","secondary":"bg-[#fef3c7]","accent":["bg-green-400","bg-amber-400","bg-sky-400"]},"text":{"primary":"text-gray-800","secondary":"text-green-700","muted":"text-gray-500"},"button":{"primary":"bg-gradient-to-r from-green-4...`

## 必须遵循（MUST / Do）
- 背景使用温暖浅色 bg-[#fef3c7] 或 bg-green-50
- 主色调使用叶绿 text-green-400 或 bg-green-400
- 强调色使用金黄 text-amber-400 或 bg-amber-400
- 使用大圆角 rounded-2xl 或 rounded-3xl 体现有机感
- 使用温暖渐变 bg-gradient-to-br from-green-400 to-amber-400
- 卡片添加植物主题装饰元素
- 使用柔和阴影 shadow-lg shadow-green-200/50

## 风格红线（NEVER / Don't）
- 禁止使用纯黑背景或暗色主题
- 禁止使用尖锐直角 rounded-none
- 禁止使用冷酷工业风元素
- 禁止使用高对比度霓虹发光效果
- 禁止使用反乌托邦、废土元素
- 禁止使用灰暗压抑的配色方案
