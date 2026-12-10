# Bauhaus（包豪斯风格）

- **Slug**: `bauhaus`
- **类型**: visual · **分类**: modern
- **关键词**: 包豪斯、功能主义、几何、原色、现代主义、极简

## 定位与设计哲学
德国包豪斯学派的设计理念，强调功能主义、几何形式和原色运用，形式追随功能的现代主义经典。

> The design philosophy of the German Bauhaus school, emphasizing functionalism, geometric forms, and primary color usage -- a modernist classic where form follows function.

Bauhaus（包豪斯）是1919年在德国创立的设计学派，其核心理念"形式追随功能"深刻影响了现代设计。

核心理念：
- 功能主义：设计服务于功能，去除多余装饰
- 几何形式：圆形、方形、三角形的纯粹运用
- 原色运用：红、黄、蓝三原色 + 黑白
- 统一性：艺术与工艺的结合
- 机械精密：交互如精密仪器运转，短促有力

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#000000`
- **Secondary**: `#ffffff`
- **Accent**: `#ff0000` · `#ffcc00` · `#0000ff` · `#6c3b00`
- **typography**: `{"heading":"font-sans font-bold uppercase tracking-widest","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-5xl md:text-7xl lg:text-9xl","h1":"text-4xl md:text-6xl","h2":"text-2xl md:text-4xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base"...`
- **border**: `{"width":"border-2","color":"border-black","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-none","lg":"shadow-none","none":"shadow-none","hover":"hover:shadow-none","focus":"focus:shadow-none","colored":{}}`
- **spacing**: `{"section":"py-12 md:py-24 lg:py-32","container":"px-4 md:px-8 lg:px-16","card":"p-6 md:p-8","gap":{"sm":"gap-2 md:gap-4","md":"gap-4 md:gap-8","lg":"gap-8 md:gap-12"}}`
- **colors**: `{"background":{"primary":"bg-white","secondary":"bg-black","accent":["bg-[#dd0000]","bg-[#ffd700]","bg-[#0057b8]"]},"text":{"primary":"text-black","secondary":"text-white","muted":"text-gray-600"},"button":{"primary":"bg-[#dd0000] text-white","secondary":"bg-b...`

## 必须遵循（MUST / Do）
- 使用原色（红、黄、蓝）+ 黑白
- 运用基础几何形状（圆、方、三角）
- 保持简洁的功能性设计
- 使用无衬线字体
- 强调网格和对齐
- 去除不必要的装饰
- 使用极短的 duration-150 或 duration-200
- 色彩交互为原色之间的硬切换，不用透明度渐变
- 利用伪元素做几何色块的滑入/覆盖动画
- 几何装饰元素在悬停时 scale 或 rotate

## 风格红线（NEVER / Don't）
- 禁止使用复杂的渐变
- 禁止使用装饰性元素
- 禁止使用衬线字体
- 禁止使用非原色的复杂配色
- 禁止使用柔和缓慢的 duration-500 以上过渡
- 禁止使用 ease-in-out（使用 ease-out）
- 禁止使用圆角（rounded-lg 等），仅允许 rounded-full 用于圆形
