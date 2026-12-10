# Hand-Drawn Doodle（手绘涂鸦风）

- **Slug**: `hand-drawn-doodle`
- **类型**: visual · **分类**: expressive
- **关键词**: 手绘、涂鸦、插画、不规则、手写、创意

## 定位与设计哲学
手绘线条、涂鸦插画、不规则形状和手写字体。像在笔记本上随手画出的设计，充满创意和趣味性，传达温暖亲切的手工感。

> Hand-drawn lines, doodle illustrations, irregular shapes, and handwritten fonts. Like designs casually sketched in a notebook -- full of creativity and fun, conveying a warm and approachable handmade feel.

Hand-Drawn Doodle 风格模拟手工绘制的质感，营造温暖、亲切、创意十足的视觉体验。

核心理念：
- 笔记本纸张：奶白色背景模拟真实笔记本，带有蓝色横线和红色页边线
- 手绘线条：使用虚线边框模拟手绘笔触，避免精确几何
- 不规则形态：微妙的旋转和偏移营造手工感
- 标记笔配色：红、蓝绿、黄三色标记笔点缀
- 装饰元素：胶带、图钉、回形针、咖啡渍等纸张装饰
- 涂鸦点缀：随手画的星星、波浪线、箭头等装饰

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#2c2c2c`
- **Secondary**: `#fffef5`
- **Accent**: `#ff6b6b` · `#4ecdc4` · `#ffd93d` · `#a98d16`
- **typography**: `{"heading":"font-sans font-bold","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-4xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"text-xs md:text-...`
- **border**: `{"width":"border-2","color":"border-[#2c2c2c]","radius":"rounded-sm","style":"border-dashed"}`
- **shadow**: `{"sm":"shadow-[2px_2px_0px_#4ecdc4]","md":"shadow-[3px_3px_0px_#4ecdc4]","lg":"shadow-[4px_4px_0px_#4ecdc4]","none":"shadow-none","hover":"hover:shadow-[6px_6px_0px_#4ecdc4]","focus":"focus:shadow-[2px_2px_0px_#ffd93d]","colored":{"red":"shadow-[4px_4px_0px_#f...`
- **spacing**: `{"section":"py-12 md:py-20 lg:py-28","container":"px-4 md:px-8 lg:px-12","card":"p-5 md:p-8","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#fffef5]","secondary":"bg-[#f8f7f0]","accent":["bg-[#ff6b6b]","bg-[#4ecdc4]","bg-[#ffd93d]"]},"text":{"primary":"text-[#2c2c2c]","secondary":"text-[#ff6b6b]","muted":"text-[#2c2c2c]/45"},"button":{"primary":"bg-[#2c2c2c] text-[#ff...`

## 必须遵循（MUST / Do）
- 使用虚线边框（border-dashed）模拟手绘线条
- 使用奶白纸张色 #fffef5 背景
- 使用墨黑 #2c2c2c 作为主色
- 添加微妙旋转（rotate）模拟手绘不规则感
- 使用标记笔配色：红 #ff6b6b、蓝绿 #4ecdc4、黄 #ffd93d
- 使用无衬线字体，保持随意感
- 添加笔记本横线背景
- 使用胶带/图钉/回形针等装饰元素

## 风格红线（NEVER / Don't）
- 禁止使用精确的几何形状和直角（rounded-none）
- 禁止使用渐变效果
- 禁止使用精确阴影（shadow-md 等）
- 禁止使用等宽字体
- 禁止使用实线边框（border-solid）
- 禁止使用大圆角（rounded-lg 及以上）
