# JRPG（日式RPG）

- **Slug**: `jrpg`
- **类型**: visual · **分类**: expressive
- **关键词**: JRPG、角色扮演、游戏UI、幻想、魔法、状态面板

## 定位与设计哲学
经典日式 RPG 菜单与对话框美学，斜面边框、渐变背景、状态栏、华丽框架。适合游戏界面、互动叙事、奇幻风格产品。

> Classic Japanese RPG menu and dialogue box aesthetics with beveled borders, gradient backgrounds, status bars, and ornate frames. Ideal for game interfaces, interactive narratives, and fantasy-style products.

JRPG 风格源自经典日式角色扮演游戏的菜单与 UI 设计，通过斜面边框、渐变背景和精致框架重现复古游戏体验。

核心理念：
- 斜面边框：使用内外阴影和渐变模拟立体按钮与面板
- 深色基底：深海军蓝背景搭配金色与水晶白高光
- 状态可视化：HP/MP/EXP 条形图直观展示数值
- 华丽装饰：边角纹饰和框架增强奇幻世界感

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#1e40af`
- **Secondary**: `#0f172a`
- **Accent**: `#fbbf24` · `#f0f9ff` · `#22c55e` · `#56ed40`
- **typography**: `{"heading":"font-bold","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-3xl md:text-5xl lg:text-7xl","h1":"text-2xl md:text-4xl","h2":"text-xl md:text-2xl","h3":"text-lg md:text-xl","body":"text-sm md:text-base","small":"text-xs"}}`
- **border**: `{"width":"border-2","color":"border-blue-700","radius":"rounded-md","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[inset_0_1px_0_rgba(255,255,255,0.1),0_1px_2px_rgba(0,0,0,0.3)]","md":"shadow-[inset_0_1px_0_rgba(255,255,255,0.2),0_2px_4px_rgba(0,0,0,0.5)]","lg":"shadow-[inset_0_1px_0_rgba(255,255,255,0.2),0_4px_12px_rgba(0,0,0,0.6)]","none":"shadow-none","ho...`
- **spacing**: `{"section":"py-12 md:py-20","container":"px-4 md:px-8","card":"p-4 md:p-6","gap":{"sm":"gap-3","md":"gap-4","lg":"gap-6"}}`
- **colors**: `{"background":{"primary":"bg-[#0f172a]","secondary":"bg-slate-900","accent":["bg-[#1e40af]","bg-[#fbbf24]","bg-[#22c55e]"]},"text":{"primary":"text-[#f0f9ff]","secondary":"text-[#fbbf24]","muted":"text-blue-300/60"},"button":{"primary":"bg-gradient-to-b from-b...`

## 必须遵循（MUST / Do）
- 背景使用深海军蓝 bg-[#0f172a] 或 bg-slate-900
- 使用 border-2 border-[#1e40af] 搭配内阴影模拟斜面效果
- 金色高亮文字 text-[#fbbf24] 用于标题和重要信息
- 使用渐变背景 bg-gradient-to-b from-blue-900 to-slate-900
- 状态栏使用 bg-[#22c55e] 表示 HP，bg-blue-500 表示 MP
- 卡片面板使用双层边框 ring-1 ring-blue-400/20 border-2 border-blue-800
- 按钮使用内阴影 shadow-[inset_0_1px_0_rgba(255,255,255,0.2)] 模拟凸起
- 菜单交互使用硬切反馈（duration-75 到 120）模拟手柄选中节奏

## 风格红线（NEVER / Don't）
- 禁止使用极简扁平风格（无边框、无阴影）
- 禁止使用白色或浅色背景
- 禁止仅使用现代无衬线字体（需搭配衬线或像素字体）
- 禁止使用圆角过大 rounded-full 的按钮
- 禁止使用透明/无底色的面板
- 禁止使用低对比度配色
- 禁止使用慢速网页化过渡（duration-300+）稀释游戏菜单手感
