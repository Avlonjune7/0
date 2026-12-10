# Neon Gradient（霓虹渐变）

- **Slug**: `neon-gradient`
- **类型**: visual · **分类**: expressive
- **关键词**: 霓虹、渐变、深色、发光、科技、SaaS、年轻化

## 定位与设计哲学
深色背景上的鲜艳渐变卡片，配合粗彩色边框和霓虹发光效果，适合科技产品、SaaS 着陆页、年轻化品牌。

> Vivid gradient cards on dark backgrounds with thick colored borders and neon glow effects. Ideal for tech products, SaaS landing pages, and youth-oriented brands.

Neon Gradient（霓虹渐变）是一种大胆、现代的设计风格，在深色背景上使用鲜艳的渐变色卡片和粗彩色边框，营造出未来感和科技感。

核心理念：
- 深色画布：深紫/深蓝背景作为霓虹色的完美衬托
- 鲜艳渐变：紫粉、青绿、黄绿等高饱和度渐变填充
- 粗彩色边框：3-4px 的亮色边框增强视觉冲击
- 发光效果：box-shadow 模拟霓虹灯光晕
- 漂浮元素：星星、火箭、几何图形作为装饰

适用场景：SaaS 产品、开发者工具、游戏平台、年轻化品牌

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#a855f7`
- **Secondary**: `#0f0a1e`
- **Accent**: `#f472b6` · `#22d3ee` · `#a3e635` · `#fbbf24` · `#fb7185`
- **typography**: `{"heading":"font-bold text-white","body":"text-white/80","mono":"font-mono text-white/90","sizes":{"hero":"text-4xl md:text-6xl lg:text-7xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small...`
- **border**: `{"width":"border-4","color":"border-yellow-400","radius":"rounded-2xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_0_15px_rgba(168,85,247,0.3)]","md":"shadow-[0_0_30px_rgba(168,85,247,0.4)]","lg":"shadow-[0_0_40px_rgba(168,85,247,0.6)]","none":"shadow-none","hover":"hover:shadow-[0_0_40px_rgba(168,85,247,0.6)]","focus":"focus:shadow-[0_0_20px_rgba(34,211,2...`
- **spacing**: `{"section":"py-16 md:py-24","container":"px-4 md:px-8","card":"p-6 md:p-8","gap":{"sm":"gap-3","md":"gap-4 md:gap-6","lg":"gap-8 md:gap-12"}}`
- **colors**: `{"background":{"primary":"bg-[#0f0a1e]","secondary":"bg-gradient-to-br from-purple-500 via-pink-500 to-rose-500","accent":["bg-gradient-to-br from-purple-500 to-pink-500","bg-gradient-to-br from-cyan-400 via-teal-500 to-green-500","bg-gradient-to-br from-pink-...`

## 必须遵循（MUST / Do）
- 使用深色背景 bg-[#0f0a1e] 或 bg-slate-900
- 卡片使用渐变填充 bg-gradient-to-br from-purple-500 to-pink-500
- 添加粗彩色边框 border-4 border-yellow-400
- 使用圆角 rounded-2xl 或 rounded-3xl
- 添加发光阴影 shadow-[0_0_30px_rgba(168,85,247,0.5)]
- 标题使用渐变文字或纯白色
- 装饰元素使用 Lucide 图标（Star, Rocket, Sparkles）
- 按钮使用渐变背景 + 发光效果

## 风格红线（NEVER / Don't）
- 禁止使用浅色背景
- 禁止使用低饱和度颜色
- 禁止使用细边框 border 或 border-2
- 禁止使用灰色调卡片
- 禁止省略发光效果
- 禁止使用 emoji（用 Lucide 图标替代）
