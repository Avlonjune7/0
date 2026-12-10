# Memphis（孟菲斯风格）

- **Slug**: `memphis`
- **类型**: visual · **分类**: retro
- **关键词**: 孟菲斯、几何、撞色、80年代、波普、图案、大胆

## 定位与设计哲学
80年代意大利设计运动，大胆的几何图形、鲜艳的撞色、不规则形状和有趣的图案，打破传统设计规则。

> An 80s Italian design movement featuring bold geometric shapes, vivid contrasting colors, irregular forms, and playful patterns that break traditional design rules.

Memphis（孟菲斯）是1980年代由意大利设计师 Ettore Sottsass 创立的设计运动，以打破传统、拥抱混乱和趣味性著称。

核心理念：
- 反叛传统：打破功能主义的严肃设计
- 大胆撞色：鲜艳、对比强烈的色彩组合
- 几何图形：圆形、三角形、波浪线的自由组合
- 趣味性：设计应该有趣、令人愉悦

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#ff6b6b`
- **Secondary**: `#feca57`
- **Accent**: `#48dbfb` · `#ff9ff3` · `#1dd1a1` · `#5f27cd`
- **typography**: `{"heading":"font-black tracking-tight","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-5xl md:text-7xl lg:text-9xl","h1":"text-4xl md:text-6xl","h2":"text-3xl md:text-4xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"text-xs md...`
- **border**: `{"width":"border-4","color":"border-black","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[3px_3px_0px_0px_rgba(0,0,0,1)] md:shadow-[5px_5px_0px_0px_rgba(0,0,0,1)]","md":"shadow-[5px_5px_0px_0px_rgba(0,0,0,1)] md:shadow-[8px_8px_0px_0px_rgba(0,0,0,1)]","lg":"shadow-[8px_8px_0px_0px_rgba(0,0,0,1)] md:shadow-[12px_12px_0px_0px_rgba(0,0,...`
- **spacing**: `{"section":"py-12 md:py-24 lg:py-32","container":"px-4 md:px-8 lg:px-16","card":"p-5 md:p-8","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#fef9ef]","secondary":"bg-black","accent":["bg-[#ff6b6b]","bg-[#feca57]","bg-[#48dbfb]","bg-[#ff9ff3]"]},"text":{"primary":"text-black","secondary":"text-white","muted":"text-gray-600"},"button":{"primary":"bg-[#ff6b6b] text-black...`

## 必须遵循（MUST / Do）
- 使用鲜艳的撞色组合
- 添加几何图形装饰（圆、三角、波浪）
- 使用粗边框 border-4
- 不规则的布局和形状
- 添加点状、条纹、波浪图案
- 使用粗体无衬线字体
- 卡片使用 group 类，内部几何装饰在 hover 时各自向不同方向位移或旋转（Playful Chaos，游乐场活泼感）
- 标题和文字在 group-hover 时可瞬间切换高饱和撞色（Pop Swap，波普色彩反转），使用 transition-colors duration-150
- 所有动画使用 duration-150 ease-out，保持波普玩具的干脆感
- 按钮 hover 时换色并增大阴影：hover:bg-pink-400 hover:shadow-[8px_8px_0px_#000]（撞色波普强化）

## 风格红线（NEVER / Don't）
- 禁止使用单调的配色
- 禁止过于对称规整的布局
- 禁止使用细边框
- 禁止省略几何装饰元素
- 禁止几何装饰在 hover 时保持静止（失去孟菲斯游乐场的灵魂）
- 禁止按钮 hover 使用位移减小阴影（应是增大阴影 + 换色，而非向阴影方向移动）
