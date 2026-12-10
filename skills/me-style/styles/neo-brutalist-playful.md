# Neo-Brutalist Playful（俏皮野兽派）

- **Slug**: `neo-brutalist-playful`
- **类型**: visual · **分类**: expressive
- **关键词**: 俏皮野兽派、多彩、倾斜元素、年轻化

## 定位与设计哲学
Neo-Brutalist 的活泼版本。保留核心特征，加入更多色彩、旋转倾斜元素、图标化装饰和有趣的微交互，适合年轻化品牌。

> A lively version of Neo-Brutalist. Retains core characteristics while adding more colors, rotated/tilted elements, icon decorations, and playful micro-interactions -- ideal for youth-oriented brands.

Neo-Brutalist Playful（俏皮野兽派）是原版 Neo-Brutalist 的活泼变体。在保持硬边缘、无圆角的结构基础上，通过以下方式增加趣味性：

特色元素：
- 元素轻微旋转 rotate-[-2deg] 或 rotate-[1deg]
- 多彩色块组合
- 适当使用图标作为装饰（Lucide React 等）
- 更活泼的 hover 动画（scale、bounce）
- 手写风格的装饰文字

适用场景：年轻化品牌、创意工作室、儿童产品、趣味应用

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#000000`
- **Secondary**: `#ffffff`
- **Accent**: `#ff6b6b` · `#4ecdc4` · `#ffe66d` · `#95e1d3` · `#f38181`
- **typography**: `{"heading":"font-black uppercase","body":"font-mono","mono":"font-mono","sizes":{"hero":"text-5xl md:text-7xl lg:text-9xl","h1":"text-4xl md:text-6xl","h2":"text-2xl md:text-4xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"text-xs md:text...`
- **border**: `{"width":"border-4","color":"border-black","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[4px_4px_0px_0px_rgba(0,0,0,1)]","md":"shadow-[6px_6px_0px_0px_rgba(0,0,0,1)]","lg":"shadow-[8px_8px_0px_0px_rgba(0,0,0,1)]","none":"shadow-none","hover":"hover:shadow-none","focus":"focus:shadow-[6px_6px_0px_0px_rgba(78,205,196,1)]","colored":{"...`
- **spacing**: `{"section":"py-12 md:py-20 lg:py-28","container":"px-4 md:px-8 lg:px-12","card":"p-4 md:p-6","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-8"}}`
- **colors**: `{"background":{"primary":"bg-white","secondary":"bg-black","accent":["bg-[#ff6b6b]","bg-[#4ecdc4]","bg-[#ffe66d]","bg-[#95e1d3]","bg-[#f38181]"]},"text":{"primary":"text-black","secondary":"text-white","muted":"text-gray-700"},"button":{"primary":"bg-[#ff6b6b]...`

## 必须遵循（MUST / Do）
- 保持无圆角 rounded-none
- 使用纯黑边框 border-4 border-black
- 元素添加轻微旋转 rotate-[-2deg] rotate-[1deg]
- 使用多种强调色，色彩丰富
- hover 可用 scale-105 放大效果
- 适当使用图标装饰（Lucide React 等）
- 阴影可使用彩色 shadow-[...rgba(255,107,107,1)]

## 风格红线（NEVER / Don't）
- 禁止圆角
- 禁止模糊阴影
- 禁止渐变
- 禁止旋转超过 3 度
- 禁止使用 emoji 或符号字符
- 禁止使用柔和的灰色
