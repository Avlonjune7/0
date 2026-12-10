# Glassmorphism（玻璃拟态）

- **Slug**: `glassmorphism`
- **类型**: visual · **分类**: modern
- **关键词**: 毛玻璃、透明、模糊、现代、层叠

## 定位与设计哲学
夜航质感的高级毛玻璃。深墨夜景配克制光源，玻璃只借光、不带色：高斯模糊、饱和度增强、受光顶边与噪点颗粒，营造真实玻璃的安静高级感。

> Premium frosted glass inspired by Apple Liquid Glass. High gaussian blur, saturation boost, multi-layer inner glow and chromatic edges create the sensation of light flowing through real glass.

玻璃拟态的本质是光学，不是配色。真实的玻璃没有颜色——它只是借用、弯曲、柔化背后的光。这也是 Apple 在 Liquid Glass 材质规范里坚持的原则：玻璃从内容层取色，自己保持中性。

核心理念：
- 玻璃无色：面板只用白色低透明度（5%-12%），所有颜色来自背景场景
- 深色夜景：背景是接近黑的深墨蓝场景，配少量柔和光源（light wells），玻璃才有东西可折射
- 光有方向：顶边受光（inset 高光）、底边背光（inset 暗缘），这是真玻璃与"半透明色块"的分界线
- 唯一强调色：香槟金 #E4B863 只出现在主要动作和高亮文字，绝不大面积铺色
- 颗粒质感：2%-3% 噪点叠加消除塑料感
- 流体动效：所有过渡使用 spring easing，模拟玻璃的物理惯性

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `rgba(255, 255, 255, 0.08)`
- **Secondary**: `rgba(255, 255, 255, 0.05)`
- **Accent**: `#0B1322` · `#33517A` · `#7C9CC4` · `#E4B863`
- **typography**: `{"heading":"font-semibold text-white","body":"text-white/80","mono":"font-mono text-white/85","sizes":{"hero":"text-4xl md:text-6xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"text-...`
- **border**: `{"width":"border","color":"border-white/15","radius":"rounded-3xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_2px_8px_rgba(3,7,18,0.35),inset_0_1px_0_rgba(255,255,255,0.18)]","md":"shadow-[0_8px_24px_rgba(3,7,18,0.45),inset_0_1px_0_rgba(255,255,255,0.22),inset_0_-1px_0_rgba(2,6,16,0.3)]","lg":"shadow-[0_16px_48px_rgba(3,7,18,0.55),0_0_0_1px_rgba(255,2...`
- **spacing**: `{"section":"py-16 md:py-24","container":"px-6 md:px-8","card":"p-6 md:p-8","gap":{"sm":"gap-4","md":"gap-6","lg":"gap-8"}}`
- **colors**: `{"background":{"primary":"bg-white/8 backdrop-blur-[40px] backdrop-saturate-[180%]","secondary":"bg-white/12 backdrop-blur-[60px] backdrop-saturate-[180%]","accent":["bg-[radial-gradient(640px_circle_at_85%_10%,rgba(124,156,196,0.25),transparent_60%),radial-gr...`

## 必须遵循（MUST / Do）
- 背景使用深墨夜景底色（#0B1322 一类）+ 2-3 个大半径柔和光源光斑（radial-gradient light wells）
- 玻璃面板使用 bg-white/5 到 bg-white/12，配 backdrop-blur-[40px] 或 backdrop-blur-[60px]
- 添加饱和度增强 backdrop-saturate-[180%]
- 光有方向：inset 0 1px 0 白色高光（顶边受光）+ inset 0 -1px 0 深色暗缘（底边背光）+ 外层深阴影
- 叠加 2%-3% 噪点纹理（SVG feTurbulence）保留玻璃颗粒感
- 唯一强调色香槟金 #E4B863，只用于主 CTA、关键数字和高亮文字
- 边框使用 border-white/15，hover 时提升到 border-white/30
- 圆角使用 rounded-2xl 或 rounded-3xl
- 过渡使用 duration-500 + cubic-bezier(0.16,1,0.3,1) spring easing，hover 轻微上浮

## 风格红线（NEVER / Don't）
- 禁止紫粉 AI 渐变背景（#667eea、#764ba2、#f093fb 一类的 indigo-purple-pink 组合）
- 禁止在纯色平面背景上使用（必须有光源或图片，玻璃才有东西可模糊）
- 禁止玻璃透明度超过 15%（会变成实心色块，失去玻璃感）
- 禁止使用低模糊值 backdrop-blur-sm 或 backdrop-blur
- 禁止省略 backdrop-saturate（饱和度增强让暗景光源透过玻璃发亮）
- 禁止给玻璃面板本身上色（玻璃无色，颜色属于背景）
- 禁止使用不透明背景 bg-white, bg-black
- 禁止使用快速过渡 duration-100, duration-150
- 禁止使用单层扁平阴影（必须外层深度 + 顶边高光 + 底边暗缘）
