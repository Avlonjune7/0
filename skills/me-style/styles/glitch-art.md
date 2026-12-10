# Glitch Art（故障艺术风）

- **Slug**: `glitch-art`
- **类型**: visual · **分类**: expressive
- **关键词**: 故障、像素、RGB分离、扫描线、数字损坏、错位、glitch

## 定位与设计哲学
数字故障美学风格，通过RGB色彩通道分离、水平位移带、扫描线纹理、VHS追踪错误和数据损坏块，呈现赛博朋克式的视觉冲击和信号腐蚀质感。

> An avant-garde cyberpunk aesthetic that embraces digital errors, severe chromatic aberration, and jarring screen-tearing effects.

Glitch Art 是一种拥抱数字错误与技术故障的艺术形式，将系统崩溃和数据损坏转化为视觉表达。完美是数字世界的幻觉——我们在断裂的代码、丢失的帧和剧烈失同步的像素中发现美。

核心理念：
- RGB通道分离：将CMY三通道故意错位，产生色彩偏移阴影效果
- 水平位移带：通过clip-path随机裁切区域产生水平错位
- 扫描线纹理：CRT显示器的水平扫描线覆盖层
- VHS追踪错误：模拟老式录像带的追踪错误横线
- 数据损坏块：随机分布的半透明色彩块模拟数据丢失

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#00ffff`
- **Secondary**: `#0a0a0a`
- **Accent**: `#ff00ff` · `#ffff00` · `#ffffff` · `#ff0506`
- **typography**: `{"heading":"font-mono font-bold uppercase tracking-widest","body":"font-mono","mono":"font-mono","sizes":{"hero":"text-6xl md:text-8xl lg:text-9xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-4xl","h3":"text-lg md:text-xl","body":"text-sm md:text-base",...`
- **border**: `{"width":"border","color":"border-[#00ffff]/20","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[2px_0_#ff00ff,-2px_0_#ffff00]","md":"shadow-[3px_0_#ff00ff,-3px_0_#ffff00]","lg":"shadow-[6px_0_#ff00ff,-6px_0_#ffff00]","none":"shadow-none","hover":"hover:shadow-[6px_0_#ff00ff,-6px_0_#ffff00]","focus":"focus:shadow-[0_0_10px_#00ffff30,3px_0_#...`
- **spacing**: `{"section":"py-12 md:py-20 lg:py-28","container":"px-4 md:px-8 lg:px-12","card":"p-5 md:p-8","gap":{"sm":"gap-1 md:gap-2","md":"gap-2 md:gap-4","lg":"gap-4 md:gap-6"}}`
- **colors**: `{"background":{"primary":"bg-[#0a0a0a]","secondary":"bg-[#111111]","accent":["bg-[#00ffff]","bg-[#ff00ff]","bg-[#ffff00]"]},"text":{"primary":"text-[#00ffff]","secondary":"text-[#ff00ff]","muted":"text-[#ffffff]/25"},"button":{"primary":"bg-[#00ffff] text-[#0a...`

## 必须遵循（MUST / Do）
- 全局使用等宽字体 font-mono，标题加粗 font-black + 全大写 uppercase + 宽字距 tracking-widest
- 用 Tailwind 任意值 text-shadow 模拟 RGB 色彩分离，如 [text-shadow:3px_0_#ff00ff,-3px_0_#00ffff]
- 所有状态切换使用 transition-none，营造帧丢失的断裂感
- 卡片使用粗左边框（border-l-4 ~ border-l-8）标记，hover 时切换边框颜色
- 按钮 :active 状态使用 skew-x + scale-y 组合制造屏幕撕裂效果
- 背景叠加扫描线纹理覆盖层（repeating-linear-gradient 间隔 2-4px）
- hover 时执行前景/背景色快速反转 + RGB 偏移放大至 6px 级别

## 风格红线（NEVER / Don't）
- 禁止任何圆角——所有元素必须 rounded-none，棱角分明
- 禁止平滑过渡动画（duration-300、ease-in-out 等），动画应像丢帧一样突变
- 禁止使用毛玻璃效果（backdrop-blur）或柔和渐变背景
- 禁止使用 CMY 三色以外的装饰色（粉色、自然色系、暖色调等）
- 禁止使用衬线或无衬线字体——只允许 monospace 等宽字体
