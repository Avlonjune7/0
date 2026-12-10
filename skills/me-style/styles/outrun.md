# Outrun（Outrun 复古未来）

- **Slug**: `outrun`
- **类型**: visual · **分类**: retro
- **关键词**: Outrun、复古未来、霓虹、网格、赛车、80年代

## 定位与设计哲学
80年代日落、棕榈树剪影、跑车、网格地平线和复古浪潮美学。洋红与紫色霓虹、青色天空，充满速度感和怀旧未来主义。

> 80s sunsets, palm tree silhouettes, sports cars, grid horizons, and retro wave aesthetics. Magenta and purple neon with cyan skies -- brimming with speed and nostalgic futurism.

Outrun 是一种根植于80年代流行文化的视觉美学，命名自同名电子游戏。它将夕阳、跑车、棕榈树和霓虹灯光融为一体，创造出一种永恒的复古未来主义视觉语言。

核心理念：
- 日落驾驶：橙粉紫的日落天空下永恒的公路之旅
- 霓虹速度：洋红与紫色的霓虹灯光表达速度与激情
- 网格地平线：透视网格地板延伸向无限的地平线
- 棕榈剪影：黑色棕榈树映衬渐变天空

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#ff006e`
- **Secondary**: `#a020f0`
- **Accent**: `#00d4ff` · `#0a0a0a` · `#ff6b35` · `#9f9aff`
- **typography**: `{"heading":"font-bold tracking-widest uppercase","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-4xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"...`
- **border**: `{"width":"border","color":"border-[#ff006e]/50","radius":"rounded-lg","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_0_8px_rgba(255,0,110,0.4)] md:shadow-[0_0_12px_rgba(255,0,110,0.4)]","md":"shadow-[0_0_16px_rgba(255,0,110,0.5)] md:shadow-[0_0_24px_rgba(255,0,110,0.5)]","lg":"shadow-[0_0_24px_rgba(255,0,110,0.6)] md:shadow-[0_0_40px_rgba(255,0,110,0.6)]","n...`
- **spacing**: `{"section":"py-12 md:py-20 lg:py-28","container":"px-4 md:px-8 lg:px-12","card":"p-5 md:p-8","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#0a0a0a]","secondary":"bg-[#1a0a2e]","accent":["bg-[#ff006e]","bg-[#00d4ff]","bg-[#a020f0]","bg-[#ff6b35]"]},"text":{"primary":"text-[#ff006e]","secondary":"text-[#00d4ff]","muted":"text-[#a020f0]/70"},"button":{"primary":"bg-grad...`

## 必须遵循（MUST / Do）
- 使用洋红、紫色、青色霓虹配色
- 添加日落渐变天空背景
- 使用透视网格地面效果
- 添加霓虹发光效果
- 使用粗体无衬线字体
- 添加棕榈树或跑车剪影元素
- 交互叠加双霓虹光晕：hover:shadow-[0_0_20px_#ff006e,0_0_40px_#00d4ff]（Dual Neon Glow）
- 网格或扫描线在 hover 时可用 bg-position 产生位移，制造向地平线冲刺感（Perspective Drive）
- active 状态加入轻微屏幕闪烁（active:bg-[#ff006e]/20）与短促下压反馈

## 风格红线（NEVER / Don't）
- 禁止使用明亮的白色背景
- 禁止使用现代简约风格
- 禁止省略霓虹发光效果
- 禁止使用柔和低饱和配色
- 禁止只使用单色发光（Outrun 必须有洋红+青色的色散层次）
- 禁止完全静止的网格背景（缺少速度幻觉会丢失风格核心）
