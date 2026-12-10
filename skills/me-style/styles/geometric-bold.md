# Geometric Bold（几何大胆风）

- **Slug**: `geometric-bold`
- **类型**: visual · **分类**: expressive
- **关键词**: 几何、大胆、色块、艺术、创意、设计、先锋

## 定位与设计哲学
大胆的几何图形设计，强烈的形状对比、鲜明的色块、动态的构图。适合艺术展览、设计机构、创意品牌。

> Bold geometric design with strong shape contrasts, vivid color blocks, and dynamic compositions. Ideal for art exhibitions, design agencies, and creative brands.

Geometric Bold 风格受包豪斯和构成主义艺术的影响，通过简单但强烈的几何形状创造视觉冲击。

核心理念：
- 形状优先：几何形状是设计的核心语言
- 大胆对比：强烈的颜色和形状对比
- 动态平衡：通过不对称创造视觉张力
- 艺术表达：每个页面都是一件艺术品

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#000000`
- **Secondary**: `#ffffff`
- **Accent**: `#ff0000` · `#0000ff` · `#ffff00` · `#6c3b00`
- **typography**: `{"heading":"font-black uppercase tracking-tight","body":"font-sans font-medium","mono":"font-mono","sizes":{"hero":"text-6xl md:text-8xl lg:text-[10rem]","h1":"text-4xl md:text-6xl","h2":"text-3xl md:text-4xl","h3":"text-xl md:text-2xl","body":"text-sm md:text...`
- **border**: `{"width":"border-4","color":"border-black","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-none","lg":"shadow-none","none":"shadow-none","hover":"shadow-none","focus":"shadow-none","colored":{}}`
- **spacing**: `{"section":"py-12 md:py-24 lg:py-32","container":"px-4 md:px-8 lg:px-12","card":"p-6 md:p-8","gap":{"sm":"gap-2 md:gap-4","md":"gap-4 md:gap-8","lg":"gap-8 md:gap-12"}}`
- **colors**: `{"background":{"primary":"bg-white","secondary":"bg-black","accent":["bg-red-500","bg-blue-600","bg-yellow-400"]},"text":{"primary":"text-black","secondary":"text-white","muted":"text-gray-600"},"button":{"primary":"bg-black text-white","secondary":"bg-white t...`

## 必须遵循（MUST / Do）
- 使用纯色色块 bg-black, bg-white, bg-red-500, bg-blue-600
- 使用规则几何形状 circle, square, triangle
- 大胆使用超大字体 text-6xl, text-8xl, text-[10rem]
- 使用 absolute 定位创造重叠效果
- 边角使用 rounded-none 或 rounded-full
- 使用 rotate-* 旋转元素增加动态感
- 黑白为主，一到两种强调色

## 风格红线（NEVER / Don't）
- 禁止使用渐变色
- 禁止使用柔和/低对比度的颜色
- 禁止使用阴影效果
- 禁止过多颜色（最多3-4种）
- 禁止对称/常规的布局
