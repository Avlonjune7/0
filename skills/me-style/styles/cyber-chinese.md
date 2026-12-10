# Cyber Chinese（赛博中华风）

- **Slug**: `cyber-chinese`
- **类型**: visual · **分类**: expressive
- **关键词**: 赛博中华、霓虹灯笼、数字山水、东方未来、国潮、科技国风

## 定位与设计哲学
传统中华美学与赛博朋克科幻的碰撞融合，朱红金黄搭配霓虹蓝紫，龙凤印章与霓虹灯笼交织的未来东方幻想。

> A collision and fusion of traditional Chinese aesthetics with cyberpunk sci-fi -- vermilion and gold paired with neon blue-purple, dragon-phoenix seals intertwined with neon lanterns in a futuristic Eastern fantasy.

Cyber Chinese（赛博中华）是传统中国美学与赛博朋克科幻风格的融合，在暗色基底上用霓虹光效重新演绎东方经典元素。

核心理念：
- 古今碰撞：传统朱红金黄与霓虹蓝紫并存
- 东方未来：龙凤图腾、印章纹样被赛博化重构
- 霓虹灯笼：传统灯笼造型发出赛博光芒
- 锐利线条：直角硬朗造型体现科技感

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#d4553a`
- **Secondary**: `#c9a227`
- **Accent**: `#00d4ff` · `#a020f0` · `#0a0a0a` · `#9f9aff`
- **typography**: `{"heading":"font-bold tracking-wider","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-4xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"text-xs md:...`
- **border**: `{"width":"border","color":"border-[#d4553a]/40","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_0_8px_rgba(212,85,58,0.3)] md:shadow-[0_0_12px_rgba(212,85,58,0.3)]","md":"shadow-[0_0_16px_rgba(212,85,58,0.4)] md:shadow-[0_0_20px_rgba(212,85,58,0.4)]","lg":"shadow-[0_0_24px_rgba(212,85,58,0.5)] md:shadow-[0_0_36px_rgba(212,85,58,0.5)]","n...`
- **spacing**: `{"section":"py-12 md:py-20 lg:py-28","container":"px-4 md:px-8 lg:px-12","card":"p-5 md:p-8","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#0a0a0a]","secondary":"bg-[#0a0a0a]/90","accent":["bg-[#d4553a]","bg-[#c9a227]","bg-[#00d4ff]","bg-[#a020f0]"]},"text":{"primary":"text-[#c9a227]","secondary":"text-[#00d4ff]","muted":"text-[#d4553a]/70"},"button":{"primary":"bg-[...`

## 必须遵循（MUST / Do）
- 使用朱红 #d4553a 和金黄 #c9a227 为主色调
- 搭配霓虹蓝 #00d4ff 和霓虹紫 #a020f0
- 使用直角无圆角的锐利造型
- 添加霓虹发光效果
- 融入中国传统纹样元素（如印章、云纹）
- 深色背景为主基调
- 交互动效保持仪式感：hover 提亮金边与霓虹，active 下压 1-2px
- 可在 hover/focus 使用短时扫描光带或云纹流光，强化东方赛博反馈

## 风格红线（NEVER / Don't）
- 禁止使用明亮白色背景
- 禁止使用柔和圆润的造型
- 禁止省略霓虹发光效果
- 禁止使用过于西式的装饰元素
- 禁止使用弹簧回弹、俏皮抖动或大幅缩放动画
- 禁止控制类组件使用超过 400ms 的缓慢过渡
