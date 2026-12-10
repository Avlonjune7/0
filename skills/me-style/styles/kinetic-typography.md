# Kinetic Typography（动力学排印）

- **Slug**: `kinetic-typography`
- **类型**: visual · **分类**: expressive
- **关键词**: 动态排印、可变字体、文字动画、跑马灯、动效

## 定位与设计哲学
文字即界面的动态排印风格。墨黑舞台上，可变字体的字重与字宽成为动画本体：逐字登场、字重呼吸、滚动速度拉伸字宽。一切动效只属于文字，唯一的信号橙负责指路。

> Type is the interface. On an ink-black stage the variable font itself becomes the animation: staggered mask entrances, breathing weights, scroll-stretched widths — and one signal orange.

动力学排印的信条：文字不是排上去的，是登场的。当文字本身成为唯一主角，动效就不再是装饰，而是语气——字重是音量，字宽是呼吸，入场节奏是断句。

核心理念：
- 文字即界面：没有插图、没有图标堆砌，信息层级全部由字号、字重、字宽的巨大反差承担（12px 的注释与 12vw 的标题同屏）
- 可变字体是引擎：动画的不是位置和颜色，而是 font-variation-settings 的 wght 与 wdth 轴——这是别的风格做不到的原生动效
- 编舞规则：一屏只允许一个主导动效。逐字入场时别的元素安静；跑马灯滚动时标题静止
- 遮罩入场：文字从 overflow 遮罩下方升起（translateY 110% → 0），像幕布后走出的演员，绝不用平淡的 fade
- 唯一信号色：信号橙 #FF4D00 只用于主 CTA、关键词高亮和悬停反馈，永不铺底
- 动效即物理：离散入场与交互过渡使用 expo-out 缓动（cubic-bezier(0.22,1,0.36,1)），快启动慢落定；stagger 30-50ms 制造波浪

设计原则：
- 性能红线：只动 transform / opacity / font-variation-settings，绝不动 top/left/width 触发重排
- 无障碍红线：prefers-reduced-motion 下所有动画降级为静态终态，信息零丢失
- 交互反馈：hover 字重加粗或下划线扫入，active 缩放 0.98，focus 有可见轮廓
- 响应式：标题用 clamp() 流式缩放，移动端 stagger 间隔减半保持利落

## 色彩与物理 Token
- **Primary**: `#0B0B0C`
- **Secondary**: `#F4F1EB`
- **Accent**: `#FF4D00` · `#141416` · `#8A857B`
- **typography**: `{"heading":"font-bold text-[#F4F1EB] tracking-tight leading-[0.95]","body":"text-[#F4F1EB]/70","mono":"font-mono text-[#F4F1EB]/50 uppercase tracking-[0.25em]","sizes":{"hero":"text-[clamp(3rem,10vw,9rem)]","h1":"text-5xl md:text-7xl","h2":"text-3xl md:text-5x...`
- **border**: `{"width":"border","color":"border-[#F4F1EB]/20","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-none","lg":"shadow-none","none":"shadow-none","hover":"hover:shadow-none","focus":"focus:shadow-[0_0_0_2px_rgba(255,77,0,0.4)]","colored":{}}`
- **spacing**: `{"section":"py-20 md:py-32","container":"px-6 md:px-10","card":"py-8 px-1","gap":{"sm":"gap-3","md":"gap-6","lg":"gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#0B0B0C]","secondary":"bg-[#141416]","accent":["bg-[#FF4D00]"]},"text":{"primary":"text-[#F4F1EB]","secondary":"text-[#F4F1EB]/70","muted":"text-[#F4F1EB]/45"},"button":{"primary":"bg-[#FF4D00] text-[#0B0B0C]","secondary":"bg-tran...`

## 必须遵循（MUST / Do）
- 背景用近黑墨色 #0B0B0C，文字用暖骨白 #F4F1EB，制造高对比舞台感
- 加载可变字体（如 Anybody，wght 100-900 + wdth 50-150 双轴）作为展示字体
- 标题入场用遮罩上升：外层 overflow-hidden，内层 translateY(110%) 动画到 0，逐字/逐词 stagger 30-50ms
- 离散入场和交互过渡使用 expo-out：cubic-bezier(0.22,1,0.36,1)，入场 0.7-0.9s、hover 反馈 0.3-0.5s；连续装饰循环单独设定节奏
- 用 font-variation-settings 动画字重（呼吸 300-800）与字宽（滚动速度联动 100-150）
- 字号反差拉满：标签 11-12px 大写宽字距 + 标题 clamp(3rem,10vw,9rem) tracking-tight
- 跑马灯用 CSS 无缝循环（内容复制两份 + translateX -50%），hover 暂停；自动播放且超过 5 秒并与其他内容并列的滚动信息，还要提供可持续使用的暂停／停止／隐藏机制
- 信号橙 #FF4D00 只出现在主 CTA、关键词与悬停态
- 所有动画都写 prefers-reduced-motion 降级到静态终态

## 风格红线（NEVER / Don't）
- 禁止动画 top/left/width/height 等布局属性（重排卡顿）——只许 transform/opacity/font-variation-settings
- 禁止一屏同时跑多个主导动效（编舞规则：一次一个主角）
- 禁止用图片或插画抢文字的戏（本风格里图像最多是背景纹理）
- 禁止超过一个强调色，禁止把信号橙铺成大面积底色
- 禁止平淡的 opacity-only 淡入代替遮罩上升
- 禁止离散入场或交互过渡超过 1.2s，或对这些一次性过渡使用 linear；连续装饰循环不受此时长限制，呼吸可用 2.4s ease-in-out，跑马灯可用 24s linear 保持匀速
- 禁止忽略 prefers-reduced-motion
