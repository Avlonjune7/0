# Skeuomorphism（拟物设计）

- **Slug**: `skeuomorphism`
- **类型**: visual · **分类**: retro
- **关键词**: 拟物、写实、纹理、质感、真实、3D、阴影

## 定位与设计哲学
模拟真实世界物体的数字设计风格，通过纹理、光影、材质模仿现实物品，带来熟悉感和直觉性体验。

> A digital design style that simulates real-world objects through textures, lighting, and materials to mimic physical items, bringing familiarity and intuitive experiences.

Skeuomorphism（拟物设计）是一种模拟真实世界物体外观和行为的设计方法，曾在早期 iOS 和数字产品中广泛使用。

核心理念：
- 真实模拟：界面元素模仿现实物品的外观和触感
- 材质纹理：皮革、木材、金属等真实材质纹理
- 光影深度：通过高光、阴影创造立体感
- 熟悉直觉：利用用户对现实世界的认知减少学习成本

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#8b7355`
- **Secondary**: `#d4c4a8`
- **Accent**: `#c9a227` · `#5c4033` · `#2e5a3c` · `#4bc542`
- **typography**: `{"heading":"font-sans font-bold","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-3xl md:text-5xl lg:text-6xl","h1":"text-2xl md:text-4xl","h2":"text-xl md:text-3xl","h3":"text-lg md:text-xl","body":"text-sm md:text-base","small":"text-xs md:text-sm...`
- **border**: `{"width":"border","color":"border-[#a89880]","radius":"rounded-lg","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_1px_3px_rgba(0,0,0,0.12),0_1px_2px_rgba(0,0,0,0.24)]","md":"shadow-[0_3px_6px_rgba(0,0,0,0.16),0_3px_6px_rgba(0,0,0,0.23)]","lg":"shadow-[0_10px_20px_rgba(0,0,0,0.19),0_6px_6px_rgba(0,0,0,0.23)]","none":"shadow-none","hover":"hover:shadow-[0_1...`
- **spacing**: `{"section":"py-10 md:py-16 lg:py-24","container":"px-4 md:px-8 lg:px-12","card":"p-4 md:p-6","gap":{"sm":"gap-2 md:gap-3","md":"gap-3 md:gap-5","lg":"gap-5 md:gap-8"}}`
- **colors**: `{"background":{"primary":"bg-gradient-to-b from-[#e8dfd1] to-[#d4c4a8]","secondary":"bg-[#8b7355]","accent":["bg-[#b8a88a]","bg-[#6b5b45]","bg-[#c9b896]","bg-[#a0926e]"]},"text":{"primary":"text-[#3a2f22]","secondary":"text-[#6b5b45]","muted":"text-[#8b7355]"}...`

## 必须遵循（MUST / Do）
- 使用真实材质纹理（皮革、木材、金属）
- 添加逼真的光影效果
- 模拟物理按钮的按压反馈
- 使用渐变创造立体感
- 添加细腻的边缘高光
- 模拟真实物品的形态和比例

## 风格红线（NEVER / Don't）
- 禁止使用纯扁平的色块
- 禁止省略阴影和高光
- 禁止使用过于简化的图标
- 禁止忽视材质细节
