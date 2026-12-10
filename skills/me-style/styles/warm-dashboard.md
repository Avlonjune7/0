# Warm Dashboard（暖色仪表盘）

- **Slug**: `warm-dashboard`
- **类型**: visual · **分类**: modern
- **关键词**: 暖色、仪表盘、珊瑚色、赤陶、奶油白、数据可视化、舒适

## 定位与设计哲学
温暖柔和的仪表盘设计风格，采用珊瑚/赤陶色背景、奶油白卡片、柔和阴影，营造舒适专业的数据展示体验。

> A warm and soft dashboard design style with coral/terracotta backgrounds, cream-white cards, and gentle shadows, creating a comfortable and professional data display experience.

Warm Dashboard（暖色仪表盘）是一种温暖、专业的界面设计风格，通过暖色调背景和柔和的卡片设计，让数据展示更加亲和友好。

核心理念：
- 温暖舒适：珊瑚/赤陶色背景传递温暖感
- 清晰层次：奶油白卡片在暖色背景上形成清晰对比
- 柔和触感：大圆角、漫射阴影营造柔软视觉
- 专业可读：深灰文字确保数据可读性
- 点缀色彩：青绿、金黄作为数据高亮和图表色

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#d4a088`
- **Secondary**: `#faf8f5`
- **Accent**: `#4a9d9a` · `#e8b86d` · `#c17767` · `#6b8e8e`
- **typography**: `{"heading":"font-semibold text-gray-800","body":"text-gray-600","mono":"font-mono text-gray-700","sizes":{"hero":"text-3xl md:text-4xl","h1":"text-2xl md:text-3xl","h2":"text-xl md:text-2xl","h3":"text-lg md:text-xl","body":"text-sm md:text-base","small":"text...`
- **border**: `{"width":"border","color":"border-gray-200/50","radius":"rounded-2xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-lg shadow-black/5","md":"shadow-xl shadow-black/8","lg":"shadow-2xl shadow-black/10","none":"shadow-none","hover":"hover:shadow-2xl hover:-translate-y-1","focus":"focus:ring-2 focus:ring-[#4a9d9a]/30","colored":{"teal":"shadow-lg shadow-[#4a9d9a]...`
- **spacing**: `{"section":"py-12 md:py-16","container":"px-6 md:px-8 lg:px-10","card":"p-5 md:p-6 lg:p-8","gap":{"sm":"gap-3","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#d4a088]","secondary":"bg-[#faf8f5]","accent":["bg-[#4a9d9a]","bg-[#e8b86d]","bg-[#c17767]","bg-[#6b8e8e]"]},"text":{"primary":"text-gray-800","secondary":"text-gray-600","muted":"text-gray-400"},"button":{"primary":"bg-[#4a9d9a] ...`

## 必须遵循（MUST / Do）
- 背景使用暖色调 bg-[#d4a088] 或 bg-[#c9967a]
- 卡片使用奶油白 bg-[#faf8f5] 或 bg-white
- 使用大圆角 rounded-2xl 或 rounded-3xl
- 使用柔和漫射阴影 shadow-xl shadow-black/10
- 图表使用青绿 #4a9d9a 和金黄 #e8b86d 配色
- 文字使用深灰 text-gray-800 或 text-gray-600
- 侧边栏使用半透明白色 bg-white/80 backdrop-blur
- 数据高亮使用点缀色圆形背景

## 风格红线（NEVER / Don't）
- 禁止使用冷色背景（蓝色、紫色）
- 禁止使用纯黑文字 text-black
- 禁止使用硬边阴影
- 禁止使用高饱和度霓虹色
- 禁止使用粗边框 border-2 及以上
