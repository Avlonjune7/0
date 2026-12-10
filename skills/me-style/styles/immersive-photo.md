# Immersive Photo（沉浸摄影）

- **Slug**: `immersive-photo`
- **类型**: visual · **分类**: expressive
- **关键词**: 沉浸、摄影、全幅、大图、遮罩、Ken Burns

## 定位与设计哲学
摄影即界面。全幅大图铺满视口，文字压在图上、靠可读性遮罩浮起；缓慢的 Ken Burns 推拉让静照呼吸，模糊占位先行、真图渐显。图是内容不是背景，排版为让照片说话而生。

> Photography is the interface. Full-bleed images fill the viewport with text over readability scrims; a slow Ken Burns drift lets stills breathe, a blur-up placeholder loads first and the real frame fades in.

沉浸摄影的信条：照片不是配图，是主角。当一张全幅大图铺满视口，界面就退居其后——文字只是压在光影上的说明，UI 是为了不挡住照片而存在。

核心理念：
- 图即内容：每屏一张能独立成立的照片，占满视口（full-bleed）。它承担情绪、色调与信息，排版为它让路
- 可读性遮罩（scrim）：文字压图必须先铺一层渐变暗罩或局部模糊，保证 4.5:1 对比。scrim 是纪律不是可选项
- Ken Burns：静照用极缓慢的 scale + translate 推拉（8-20s），让照片有呼吸感，但绝不快到让人眩晕
- 渐进加载：先上 LQIP 模糊占位（20px 内联 base64），真图 decode 后交叉淡入。首屏永不白屏
- 从图取色：唯一强调色从照片里采一支暖光（如琥珀金 #E8B04B），别硬塞品牌色
- 留白即呼吸：满图段落之间要有安静的纯色/纯文字段，否则视觉过载

设计原则：
- 性能红线：图用 AVIF + WebP 双格式、responsive srcset、hero 之外全部 lazy；显式 aspect-ratio 防 CLS；Ken Burns 只用 transform（合成器层）
- 无障碍红线：所有图有意义的 alt；prefers-reduced-motion 下 Ken Burns 停、交叉淡入变瞬时；scrim 保证文字对比达标
- LCP 纪律：首屏 hero 图 preload + fetchpriority=high，其余 loading=lazy + decoding=async
- 移动端：竖屏用 object-fit: cover + 焦点对齐，绝不拉伸变形

## 色彩与物理 Token
- **Primary**: `#0C0D10`
- **Secondary**: `#F4F1EA`
- **Accent**: `#E8B04B` · `#1A1C22` · `#B8BCC4`
- **typography**: `{"heading":"font-semibold text-white tracking-tight","body":"text-white/80 leading-relaxed","mono":"font-mono text-[#E8B04B] uppercase tracking-widest","sizes":{"hero":"text-5xl md:text-7xl","h1":"text-4xl md:text-6xl","h2":"text-3xl md:text-4xl","h3":"text-xl...`
- **border**: `{"width":"border","color":"border-white/25","radius":"rounded-2xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_2px_8px_rgba(0,0,0,0.3)]","md":"shadow-[0_8px_28px_rgba(0,0,0,0.4)]","lg":"shadow-[0_24px_60px_rgba(0,0,0,0.5)]","none":"shadow-none","hover":"hover:shadow-[0_16px_44px_rgba(0,0,0,0.5)]","focus":"focus-visible:ring-2 focus-visible:ring-white/6...`
- **spacing**: `{"section":"py-24 md:py-32","container":"px-6 md:px-8","card":"p-6","gap":{"sm":"gap-4","md":"gap-8","lg":"gap-12"}}`
- **colors**: `{"background":{"primary":"bg-[#0C0D10]","secondary":"bg-[#1A1C22]","accent":["bg-[#E8B04B]"]},"text":{"primary":"text-white","secondary":"text-white/80","muted":"text-white/60"},"button":{"primary":"bg-white/12 backdrop-blur-md text-white border border-white/3...`

## 必须遵循（MUST / Do）
- 每屏一张全幅照片 object-cover 铺满视口，图是主角、UI 让路
- 文字压图必铺可读性遮罩：linear-gradient 暗罩或局部 backdrop-blur，保证 4.5:1 对比
- Ken Burns 缓慢推拉：transform: scale(1.08) + translate，8-20s ease-in-out，只用 transform
- 渐进加载：LQIP 20px 模糊占位内联 base64 先显，真图 decode 后 opacity 交叉淡入
- 图用 AVIF + WebP 双格式 + srcset；hero preload fetchpriority=high，其余 loading=lazy decoding=async
- 显式 aspect-ratio 或固定容器高度防 CLS
- 唯一强调色从照片采暖光（如琥珀金 #E8B04B），只用于关键 CTA 与高亮
- 满图段与安静纯色/纯文字段交替，给视觉呼吸
- prefers-reduced-motion 下停 Ken Burns、淡入变瞬时；每张图写有意义 alt

## 风格红线（NEVER / Don't）
- 禁止把照片当纯装饰背景后铺一堆卡片挡住它（图是主角）
- 禁止文字直接压在图上不加遮罩（读不清 + 对比不达标）
- 禁止用未优化大图（必须 AVIF/WebP + srcset，绝不首屏加载多张全尺寸 JPG）
- 禁止 Ken Burns 过快或改布局属性（只用 transform，8s 起步）
- 禁止无 aspect-ratio 直接塞图（触发 CLS）
- 禁止多个强调色，禁止硬塞与照片冲突的品牌色
- 禁止省略 LQIP 占位（首屏白屏 / 跳版）与 prefers-reduced-motion 降级
