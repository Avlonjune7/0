# Soft UI（柔和界面风）

- **Slug**: `soft-ui`
- **类型**: visual · **分类**: modern
- **关键词**: 柔和、圆润、友好、消费类、App、社交、生活服务

## 定位与设计哲学
温和友好的界面风格，柔和的阴影、圆润的边角、低饱和度的配色。适合消费类应用、社交产品、生活服务类 App。

> Gentle and friendly interface style with soft shadows, rounded corners, and low-saturation colors. Ideal for consumer apps, social products, and lifestyle service apps.

Soft UI 设计风格强调友好、亲和、舒适的视觉体验，让用户感到放松和愉悦。

核心理念：
- 温和友好：通过柔和的阴影和圆角传达亲和力
- 低对比度：避免强烈对比，使用柔和的色彩过渡
- 触感设计：让界面元素看起来可以触摸
- 情感连接：通过设计传达温暖和关怀

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#6366f1`
- **Secondary**: `#f1f5f9`
- **Accent**: `#ec4899` · `#10b981` · `#f59e0b` · `#d15d1a`
- **typography**: `{"heading":"font-semibold","body":"font-normal","mono":"font-mono","sizes":{"hero":"text-4xl md:text-5xl lg:text-6xl","h1":"text-3xl md:text-4xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"text-xs"}}`
- **border**: `{"width":"border-0","color":"border-transparent","radius":"rounded-2xl","style":"border-none"}`
- **shadow**: `{"sm":"shadow-md shadow-gray-200/50","md":"shadow-lg shadow-gray-200/50","lg":"shadow-xl shadow-gray-200/50","none":"shadow-none","hover":"shadow-xl shadow-indigo-500/20","focus":"ring-2 ring-indigo-500/50","colored":{"indigo":"shadow-lg shadow-indigo-500/30",...`
- **spacing**: `{"section":"py-16 md:py-24","container":"px-4 md:px-6 lg:px-8","card":"p-6 md:p-8","gap":{"sm":"gap-4","md":"gap-6 md:gap-8","lg":"gap-8 md:gap-12"}}`
- **colors**: `{"background":{"primary":"bg-slate-50","secondary":"bg-white","accent":["bg-indigo-500","bg-pink-500","bg-emerald-500"]},"text":{"primary":"text-gray-800","secondary":"text-gray-600","muted":"text-gray-400"},"button":{"primary":"bg-indigo-600 text-white shadow...`

## 必须遵循（MUST / Do）
- 使用 rounded-2xl 或 rounded-3xl 作为主要圆角
- 使用 shadow-lg 或 shadow-xl 配合透明度 shadow-[accent]/20
- 背景使用浅色调 bg-slate-50, bg-gray-50
- 使用低饱和度的主色调
- 按钮使用 hover:shadow-xl hover:-translate-y-0.5 的悬浮效果
- 卡片间使用 gap-6 或 gap-8 的宽松间距
- 图标使用圆形背景 rounded-full bg-[color]/10

## 风格红线（NEVER / Don't）
- 禁止使用尖锐边角 rounded-none
- 禁止使用纯黑色 #000000
- 禁止使用高饱和度的纯色
- 禁止使用硬边框 border-black
- 禁止使用硬阴影（无模糊的阴影）
- 禁止元素间距过于紧凑
