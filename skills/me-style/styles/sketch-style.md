# Sketch Style（铅笔手绘风）

- **Slug**: `sketch-style`
- **类型**: visual · **分类**: expressive
- **关键词**: 手绘、铅笔、素描、纸张、手写、涂鸦、不规则

## 定位与设计哲学
模拟铅笔手绘的设计风格，不规则线条边框、纸张纹理背景、手写字体感、素描阴影和涂鸦装饰，传达亲切温暖的手工质感。

> A design style simulating pencil hand-drawing, with irregular line borders, paper texture backgrounds, handwritten font feel, sketch shadows, and doodle decorations, conveying a warm and approachable handcrafted texture.

Sketch Style 是一种模拟手绘铅笔素描的设计风格，通过不规则的线条、纸张纹理和手写感元素，为数字界面注入温暖的手工质感。

核心理念：
- 手工感：线条和形状不追求完美对齐，保留手绘的不规则感
- 纸张质感：使用暖色调米色背景模拟素描本纸张
- 铅笔线条：边框使用不均匀的手绘风格线条
- 素描阴影：使用交叉线条（cross-hatching）模拟阴影效果

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#2c2c2c`
- **Secondary**: `#f5f0e8`
- **Accent**: `#e74c3c` · `#3498db` · `#27ae60` · `#f39c12`
- **typography**: `{"heading":"font-sans font-semibold tracking-normal","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-3xl md:text-5xl lg:text-6xl","h1":"text-2xl md:text-4xl","h2":"text-xl md:text-2xl","h3":"text-lg md:text-xl","body":"text-sm md:text-base","small"...`
- **border**: `{"width":"border-2","color":"border-[#2c2c2c]","radius":"rounded-sm","style":"border-dashed"}`
- **shadow**: `{"sm":"shadow-[1px_1px_0px_rgba(44,44,44,0.3)]","md":"shadow-[2px_2px_0px_rgba(44,44,44,0.3)]","lg":"shadow-[3px_3px_0px_rgba(44,44,44,0.3)]","none":"shadow-none","hover":"hover:shadow-[2px_2px_0px_rgba(44,44,44,0.5)]","focus":"focus:shadow-[2px_2px_0px_rgba(4...`
- **spacing**: `{"section":"py-10 md:py-16 lg:py-24","container":"px-4 md:px-6 lg:px-10","card":"p-4 md:p-6","gap":{"sm":"gap-2 md:gap-3","md":"gap-3 md:gap-5","lg":"gap-5 md:gap-8"}}`
- **colors**: `{"background":{"primary":"bg-[#f5f0e8]","secondary":"bg-[#e8e2d8]","accent":["bg-[#2c2c2c]","bg-[#6b6b6b]","bg-[#a0a0a0]"]},"text":{"primary":"text-[#2c2c2c]","secondary":"text-[#5a5a5a]","muted":"text-[#8a8a8a]"},"button":{"primary":"bg-[#2c2c2c] text-[#f5f0e...`

## 必须遵循（MUST / Do）
- 使用纸张色背景 bg-[#f5f0e8]
- 边框使用不规则风格 border-2 border-dashed 或 wavy
- 使用手写风格字体或 serif 字体
- 阴影使用交叉线条效果而非纯色
- 元素保留轻微倾斜 rotate-[-1deg] 增加手绘感
- 使用铅笔灰色 #2c2c2c 作为主色调
- hover 时可模拟铅笔涂黑：从透明底迅速过渡到铅笔灰背景并反白文字
- 标题和链接的强调线使用虚线/波浪式手绘下划线而非完美直线
- active 状态强化按压感：减少阴影并增加轻微倾斜抖动

## 风格红线（NEVER / Don't）
- 禁止使用完美的直线和圆角
- 禁止使用纯白背景（应使用纸张色）
- 禁止使用渐变效果
- 禁止使用玻璃模糊效果
- 禁止使用过于饱和的颜色
- 禁止长时间平滑动画（手绘反馈应短促直接）
- 禁止过度规则的 hover 变化（需保留笔触粗糙感）
