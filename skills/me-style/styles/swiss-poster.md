# Swiss Poster（瑞士海报风）

- **Slug**: `swiss-poster`
- **类型**: visual · **分类**: modern
- **关键词**: 海报、大字体、网格、实验排版、国际主义、平面设计

## 定位与设计哲学
大胆排版、网格对齐、原色色块和实验性布局。源于瑞士国际主义海报设计传统，以超大字体和强烈的视觉层次构建信息传达。与 swiss-style 的区别在于更注重海报级别的实验性大排版。

> Bold typography, grid alignment, primary color blocks, and experimental layouts. Rooted in the Swiss International Style poster design tradition, building information delivery through oversized type and strong visual hierarchy. Differs from swiss-style by focusing more on poster-level experimental large-scale typography.

Swiss Poster 风格源于瑞士国际主义设计运动的海报传统，追求极致的排版表现力。

核心理念：
- 超大排版：使用极端大小的字体创造视觉冲击（160px 标题 vs 10px 标签）
- 12列网格系统：所有内容严格对齐到 grid-cols-12，使用非对称分栏
- 原色色块：黑白为主，红蓝黄作为大面积色块强调
- 边框分隔：使用 border-2 border-[#000000] 分隔区域，不使用阴影或间距
- 零间距：gap-0 让元素边缘紧贴，以边框线作为视觉分隔
- 无装饰：没有圆角、阴影、渐变、模糊，只有纯色和线条

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#000000`
- **Secondary**: `#ffffff`
- **Accent**: `#ff0000` · `#0057b8` · `#ffcc00` · `#6c3b00`
- **typography**: `{"heading":"font-sans font-black uppercase tracking-tighter","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-6xl md:text-[10rem] lg:text-[12rem]","h1":"text-5xl md:text-7xl lg:text-8xl","h2":"text-3xl md:text-5xl lg:text-6xl","h3":"text-xl md:text-...`
- **border**: `{"width":"border-2","color":"border-[#000000]","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-none","lg":"shadow-none","none":"shadow-none","hover":"shadow-none","focus":"shadow-none","colored":{}}`
- **spacing**: `{"section":"py-0","container":"px-0","card":"p-6 md:p-8","gap":{"sm":"gap-0","md":"gap-0","lg":"gap-0"}}`
- **colors**: `{"background":{"primary":"bg-[#ffffff]","secondary":"bg-[#f5f5f5]","accent":["bg-[#ff0000]","bg-[#0057b8]","bg-[#ffcc00]"]},"text":{"primary":"text-[#000000]","secondary":"text-[#000000]/70","muted":"text-[#000000]/30"},"button":{"primary":"bg-[#000000] text-[...`

## 必须遵循（MUST / Do）
- 使用超大号无衬线粗体字（font-sans font-black）
- 严格遵循 12 列网格对齐（grid-cols-12）
- 使用黑白为主色调
- 使用原色（红 #ff0000、蓝 #0057b8、黄 #ffcc00）作为色块强调
- 保持直角边缘（rounded-none）
- 文字全部大写（uppercase tracking-widest）
- 使用 border-2 border-[#000000] 分隔区域
- 使用 gap-0 让元素紧贴
- 使用非对称布局（如 3/9、8/4 分栏）
- Absolute Objectivity: zero translate, scale, or shadow on any element — Swiss Poster communicates through color and typography alone, motion is noise
- Snap Transitions: all interactions use `transition-none` — color changes are instantaneous hard cuts, like ink stamped onto paper
- Color Block Invasion: hover replaces background with solid black `hover:bg-[#000000]` and text inverts to white `hover:text-[#ffffff]` — the color block takes over the entire element
- Typographic Highlighting: year/label element switches to `group-hover:text-[#ff0000] transition-none` on hover — the red typographic accent activates like a stamp

## 风格红线（NEVER / Don't）
- 禁止使用装饰性字体或等宽字体
- 禁止使用超过 rounded-sm 的圆角
- 禁止使用渐变
- 禁止使用虚线边框（border-dashed）
- 禁止使用元素间距（gap-4 等），用 gap-0 + 边框
- 禁止使用任何 `translate`、`scale` 或 `rotate` 动画（Absolute Objectivity — Swiss Poster 用色彩和排版传达，不用运动）
- 禁止使用 `active:scale-[0.98]` 或任何 scale（海报不会因为被触碰而缩放）
- 禁止使用 `transition-all duration-*` 中任何非零延迟（必须 `transition-none` — 印刷颜色切换是瞬时的）
- 禁止 hover 只改变文字颜色而不改变背景（Color Block Invasion 要求整块颜色翻转，不只是文字变色）
