# Kawaii Minimal（可爱极简）

- **Slug**: `kawaii-minimal`
- **类型**: visual · **分类**: minimal
- **关键词**: 可爱、极简、粉彩、圆润、温柔、日系、卡哇伊

## 定位与设计哲学
融合日系可爱文化与极简设计的温柔风格。柔和的粉彩色系、圆润形状、轻盈留白和细腻的微交互，适合生活方式应用、儿童产品和创意工具。

> A gentle style blending Japanese kawaii culture with minimalist design. Soft pastel palettes, rounded shapes, airy whitespace, and delicate micro-interactions, ideal for lifestyle apps, children's products, and creative tools.

Kawaii Minimal 风格融合日本可爱文化的温暖感与北欧极简主义的克制感。

核心理念：
- 柔和粉彩：使用低饱和度的粉、紫、蓝、黄色系，营造温柔氛围
- 圆润形状：大圆角、圆形元素、避免尖锐边角
- 轻盈留白：充足的呼吸空间让界面感觉轻松舒适
- 微交互：细腻的弹跳、摇摆动效增加趣味性
- 功能优先：可爱但不杂乱，保持信息清晰

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#F9A8D4`
- **Secondary**: `#FFF7ED`
- **Accent**: `#A78BFA` · `#67E8F9` · `#FDE68A` · `#f47abd`
- **typography**: `{"heading":"font-semibold","body":"font-medium","mono":"font-mono","sizes":{"hero":"text-4xl md:text-5xl lg:text-6xl","h1":"text-3xl md:text-4xl","h2":"text-2xl md:text-3xl","h3":"text-lg md:text-xl","body":"text-sm md:text-base","small":"text-xs"}}`
- **border**: `{"width":"border-2","color":"border-pink-200","radius":"rounded-2xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-sm","md":"shadow-md","lg":"shadow-lg","none":"shadow-none","hover":"shadow-lg","focus":"ring-4 ring-pink-100","colored":{"pink":"shadow-[0_4px_14px_rgba(249,168,212,0.3)]","purple":"shadow-[0_4px_14px_rgba(167,139,250,0.3)]","cyan":"shadow-[0_4px...`
- **spacing**: `{"section":"py-16 md:py-24","container":"px-6 md:px-8","card":"p-6","gap":{"sm":"gap-4","md":"gap-6","lg":"gap-8"}}`
- **colors**: `{"background":{"primary":"bg-[#FFF7ED]","secondary":"bg-white","accent":["bg-pink-100","bg-purple-100","bg-cyan-100"]},"text":{"primary":"text-gray-800","secondary":"text-gray-500","muted":"text-gray-400"},"button":{"primary":"bg-pink-300 text-white","secondar...`

## 必须遵循（MUST / Do）
- 背景使用暖白 bg-[#FFF7ED] 或 bg-orange-50
- 使用大圆角 rounded-2xl rounded-3xl rounded-full
- 使用柔和阴影 shadow-sm shadow-md（避免深色强阴影）
- 文字使用圆润无衬线字体 font-sans font-medium
- 按钮使用粉彩渐变或柔和纯色
- 卡片使用浅色边框 border-pink-200 或无边框
- 交互使用弹跳缩放 hover:scale-105 active:scale-95
- 间距宽松 p-6 p-8 gap-6 gap-8
- 交互加入果冻式挤压回弹（squash and stretch）增强软糯触感

## 风格红线（NEVER / Don't）
- 禁止使用深色/黑色背景
- 禁止使用发光/霓虹效果
- 禁止使用高饱和度荧光色
- 禁止使用粗体黑色边框
- 禁止信息过密，保持留白
- 禁止生硬线性过渡，优先使用带回弹感的缓动曲线
