# Sci-Fi HUD（科幻HUD）

- **Slug**: `sci-fi-hud`
- **类型**: visual · **分类**: modern
- **关键词**: 科幻、HUD、全息、雷达、指挥中心、太空、发光边框、数据流

## 定位与设计哲学
源自星际飞船驾驶舱和战术指挥中心的全息显示界面。深空背景、青色发光边框、半透明玻璃面板、雷达扫描动效，营造'正在操作高科技设备'的沉浸体验。

> A holographic display interface inspired by starship cockpits and tactical command centers. Deep space backgrounds, cyan glowing borders, translucent glass panels, and radar sweep animations create an immersive experience of operating high-tech equipment.

Sci-Fi HUD 风格源自电影、游戏中的未来科技界面，核心在于"信息即界面"。

设计原则：
- 深空背景：极深的蓝灰色背景模拟太空指挥室
- 发光几何：所有元素使用青色/蓝绿色发光边框，创造全息投影感
- 信息密集：通过分层和模块化保持大量实时数据的可读性
- 实时动态：雷达扫描、数据流滚动、状态脉冲传递"系统运行中"的感觉
- 半透明材质：面板使用玻璃态效果 + 模糊背景

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#06B6D4`
- **Secondary**: `#020617`
- **Accent**: `#0EA5E9` · `#22D3EE` · `#22C55E` · `#9e74ff`
- **typography**: `{"heading":"font-bold font-mono","body":"font-mono","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-7xl","h1":"text-3xl md:text-4xl","h2":"text-2xl md:text-3xl","h3":"text-lg md:text-xl","body":"text-sm","small":"text-xs"}}`
- **border**: `{"width":"border","color":"border-cyan-500/30","radius":"rounded","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_0_10px_rgba(6,182,212,0.2)]","md":"shadow-[0_0_15px_rgba(6,182,212,0.3)]","lg":"shadow-[0_0_25px_rgba(6,182,212,0.5)]","none":"shadow-none","hover":"shadow-[0_0_25px_rgba(6,182,212,0.5)]","focus":"shadow-[0_0_20px_rgba(6,182,212,0.4)]","colore...`
- **spacing**: `{"section":"py-12 md:py-20","container":"px-6 md:px-8","card":"p-6","gap":{"sm":"gap-3","md":"gap-6","lg":"gap-8"}}`
- **colors**: `{"background":{"primary":"bg-[#020617]","secondary":"bg-slate-900/85","accent":["bg-cyan-500/20","bg-sky-500/20","bg-green-500/20"]},"text":{"primary":"text-[#E5F2FF]","secondary":"text-slate-400","muted":"text-slate-500"},"button":{"primary":"bg-slate-900/80 ...`

## 必须遵循（MUST / Do）
- 背景使用深空色 bg-[#020617] 或 bg-slate-950
- 面板使用半透明 bg-slate-900/85 backdrop-blur-xl
- 边框使用发光效果 border-cyan-500/30 shadow-[0_0_20px_rgba(6,182,212,0.5)]
- 文字使用冷色调 text-[#E5F2FF] 或 text-slate-300
- 使用 font-mono uppercase tracking-wider 营造科技感
- 角标装饰使用 L 型边框 border-t-2 border-l-2
- 状态指示器使用发光脉冲动画
- 进度条使用渐变填充 + 发光扫描效果
- 交互时角标做锁定位移（收缩/外扩）以体现 Tactical Lock
- 扫描线在 hover 时提升对比或位移，模拟数据过载
- active 状态使用高亮内发光反馈全息点击而非重力下沉

## 风格红线（NEVER / Don't）
- 禁止使用浅色/白色背景
- 禁止使用暖色调（橙、粉等暖色仅限警告状态）
- 禁止使用衬线字体
- 禁止使用圆润可爱的设计语言
- 禁止大圆角 rounded-2xl+
- 禁止面板交互只有普通阴影加深（缺少系统激活感）
- 禁止状态灯静止不动（HUD 需持续脉冲或闪烁）
