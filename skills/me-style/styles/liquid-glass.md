# Liquid Glass（液态玻璃）

- **Slug**: `liquid-glass`
- **类型**: visual · **分类**: modern
- **关键词**: 液态玻璃、流动玻璃、Apple、透明材质、光学折射、浮动导航、回弹

## 定位与设计哲学
通透的玻璃浮在内容之上：中心清晰、边缘轻折光，白色细高光勾勒厚度。用在浮动导航、搜索和控制面板，触碰时轻压、拖动时伸展、松手后回弹。

> Clear glass floats above the content, bending detail near a fine white rim. Floating navigation, search, and controls compress on press, stretch with the gesture, and spring back on release.

玻璃属于操作层。先布置清晰的内容，再把用户下一步要用的导航、搜索和控制放在其上方。玻璃从场景借色，靠一条细高光表现厚度。折射集中在边缘，中心要能辨认原来的线条和纹理。

材质分成三种：清透玻璃给有纹理的图片或图形上的小控件；着色玻璃给菜单、搜索和设置；实体表面承载正文、列表和表格。动效来自手势：按下轻压，拖动时沿方向伸展，释放后迅速归位。

## 色彩与物理 Token
- **Primary**: `#f3f2ed`
- **Secondary**: `#202929`
- **Accent**: `#25414a` · `#e4efeb` · `#c7e4e5` · `#557b79`
- **typography**: `{"heading":"font-medium tracking-[-0.025em] text-[#202929]","body":"font-sans text-[#202929]","mono":"font-mono tabular-nums text-[#25414a]","sizes":{"hero":"text-5xl md:text-7xl lg:text-8xl","h1":"text-4xl md:text-5xl","h2":"text-3xl md:text-4xl","h3":"text-x...`
- **border**: `{"width":"border","color":"border-white/24","radius":"rounded-[24px]","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_2px_8px_rgba(8,24,50,0.08)]","md":"shadow-[0_8px_22px_rgba(8,24,50,0.12)]","lg":"shadow-[0_12px_32px_rgba(8,24,50,0.16)]","none":"shadow-none","hover":"hover:shadow-[0_14px_32px_rgba(8,24,50,0.16)]","focus":"focus-visible:outline-none focus-vi...`
- **spacing**: `{"section":"py-16 md:py-24","container":"px-6 md:px-8","card":"p-6 md:p-8","gap":{"sm":"gap-4","md":"gap-6","lg":"gap-8"}}`
- **colors**: `{"background":{"primary":"bg-[#f3f2ed]","secondary":"bg-[#e4efeb]","accent":["bg-[#e4efeb]","bg-white","bg-[#c7e4e5]"]},"text":{"primary":"text-[#202929]","secondary":"text-[#25414a]","muted":"text-[#4c5d57]"},"button":{"primary":"bg-[#25414a]/85 text-white bo...`

## 必须遵循（MUST / Do）
- 把浮动导航和主要控件作为玻璃层，正文和长列表放在实体表面。
- 让中心保留背景细节，把中性折射和约 1px 的白色高光集中在边缘。
- 过亮、复杂或变化大的背景上提高着色浓度，保持文字和焦点清晰。
- 短操作用胶囊，浮层用 22–28px 圆角；底栏内共用一块移动的选中胶囊。
- 按压约 110ms，释放在约 420ms 内归位；键盘和触屏都能操作。
- 提供静止和实体材质选项；不支持实时折射时保留色调、细边和可读性。

## 风格红线（NEVER / Don't）
- 避免霓虹标题、彩虹边框、发光描边和夸张的 RGB 分离；真实折射边缘允许微量色散。
- 不要给每个卡片或每个导航按钮单独加一层玻璃。
- 不要用重度模糊掩盖背景，也不要把 CSS 模糊描述成实时折射。
- 不要让内容文字变形或让动效循环；也不要用纯颜色区分选中、禁用与聚焦。
- 不要将清透白字控件直接放在高亮背景上，或把拖动作为唯一操作方式。
