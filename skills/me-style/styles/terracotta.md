# Terracotta（赤陶暖调）

- **Slug**: `terracotta`
- **类型**: visual · **分类**: minimal
- **关键词**: 赤陶、大地色、地中海、暖调、手工、陶土、自然、温暖

## 定位与设计哲学
地中海赤陶与暖色大地的设计风格，温暖的陶土色调、粗糙手工质感和自然纹理。适合生活方式品牌、餐饮、旅行和手工艺品展示。

> A Mediterranean terracotta and warm earth design style with warm clay tones, rough handcrafted textures, and natural patterns. Ideal for lifestyle brands, dining, travel, and artisan product showcases.

赤陶暖调（Terracotta）源自地中海沿岸数千年的陶艺传统，将烧制泥土的温暖色泽融入数字设计。

核心理念：
- 大地之温：以赤陶色（#b5654a）为主色调，传递泥土经火焰淬炼后的温暖
- 手工质感：圆润的边角与柔和的阴影模拟手工制品的触感
- 自然调和：奶油白底色搭配大地色系点缀，如同阳光洒落在陶器上
- 生命气息：橄榄绿（#8b9d77）作为植物色彩点缀，赋予设计生机
- 朴素之美：拒绝过度装饰，让材质与色彩本身说话

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#b5654a`
- **Secondary**: `#faf5ef`
- **Accent**: `#d4a373` · `#7a6350` · `#8b9d77` · `#8fb86a`
- **typography**: `{"heading":"font-semibold","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-4xl md:text-5xl lg:text-6xl","h1":"text-3xl md:text-4xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"text-xs"}}`
- **border**: `{"width":"border","color":"border-[#d4a373]/30","radius":"rounded-lg","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-sm shadow-[#b5654a]/5","md":"shadow-md shadow-[#b5654a]/10","lg":"shadow-lg shadow-[#b5654a]/12","none":"shadow-none","hover":"hover:shadow-lg hover:shadow-[#b5654a]/15","focus":"ring-2 ring-[#b5654a]/20","colored":{}}`
- **spacing**: `{"section":"py-16 md:py-24","container":"px-6 md:px-12","card":"p-6 md:p-8","gap":{"sm":"gap-4","md":"gap-6 md:gap-8","lg":"gap-8 md:gap-12"}}`
- **colors**: `{"background":{"primary":"bg-[#faf5ef]","secondary":"bg-white","accent":["bg-[#b5654a]","bg-[#d4a373]","bg-[#8b9d77]"]},"text":{"primary":"text-[#7a6350]","secondary":"text-[#7a6350]/75","muted":"text-[#d4a373]"},"button":{"primary":"bg-[#b5654a] text-[#faf5ef...`

## 必须遵循（MUST / Do）
- 使用温暖的奶油色背景 bg-[#faf5ef]
- 用赤陶色作为主要强调色 text-[#b5654a]
- 圆润的边角营造手工质感 rounded-lg rounded-xl
- 温暖柔和的阴影 shadow-md shadow-[#b5654a]/10
- 自然舒适的间距 py-20 px-6
- 使用大地色系的渐变层次 #d4a373 #7a6350
- 交互加入暖色光晕和稳重过渡，模拟日晒陶土的温热触感
- 点击反馈使用下沉压印（active:translate-y）而非弹性缩放
- 表单焦点边框使用赤陶或橄榄绿，避免冷色高亮外圈

## 风格红线（NEVER / Don't）
- 禁止使用冷色调如蓝色、紫色 bg-blue-* bg-purple-*
- 禁止使用霓虹色或高饱和度荧光色
- 禁止使用厚重的纯黑色 text-black bg-black
- 禁止使用 bounce/spring 等轻飘弹性动画
- 禁止使用刺眼的冷色 focus ring
