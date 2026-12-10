# Broadcast Glitch（故障广播）

- **Slug**: `broadcast-glitch`
- **类型**: visual · **分类**: retro
- **关键词**: 故障艺术、故障广播、CRT、扫描线、MG动画

## 定位与设计哲学
老电视信号的动态包装。CRT 黑底上，扫描线缓缓滚动、RGB 通道红青错位抖动、SMPTE 测试卡彩条横扫、画面偶尔像信号不良般跳帧位移。这是 90 年代电视台呼号与 VHS 故障艺术的复兴——不是合成波日落，是坏掉的信号本身在发光。

> The motion packaging of a dying broadcast signal. On CRT black: crawling scanlines, red-cyan channel jitter, SMPTE color bars and stepped glitch jumps. A revival of 90s TV idents and VHS glitch, not a synthwave sunset.

故障广播的信条：把"信号不良"当成美学。当一台老 CRT 电视信号出错时，它会漏出扫描线、把颜色错位成红青重影、让画面抽搐跳帧——这些"缺陷"恰恰是最有生命力的动态语言。它复兴的是 90 年代电视台呼号（ident）、测试卡、VHS 磁带的质感，而不是合成波那种浪漫的霓虹日落。

核心理念：
- 信号即舞台：CRT 近黑 #0B0B0E 背景，永远覆一层缓缓滚动的扫描线，画面像从阴极射线管里发出来的
- 三原信号色：故障红 #FF2E4C、CRT 青 #00E5D8、测试卡黄 #F5E000——取自电视三原色与测试卡，绝不用合成波的紫粉渐变
- 通道分离是招牌：重要文字与图形做 RGB 红青错位（chromatic aberration），并带轻微随机抖动，像信号没对齐
- 故障即动效：跳帧位移（clip + translate 的 steps 硬切）、VHS 横向撕裂、信号条横扫、开机白闪——都是"坏信号"的动作
- 硬边无圆角：这是电子信号不是柔光 UI，方角、实色、粗边、等宽字，一切都硬
- 禁止日落：绝不做 outrun/synthwave 的紫粉橙渐变与地平线网格——那是另一个风格，本风格是坏掉的广播信号

设计原则：
- 性能红线：扫描线用 CSS 渐变叠层 + transform 滚动，故障用 transform/clip-path，绝不触发重排
- 无障碍红线：prefers-reduced-motion 下关闭抖动、跳帧与闪烁（防眩晕），停在清晰的测试卡终态
- 克制红线：故障是"点睛"，不是满屏癫痫——抖动幅度小、频率低，关键时刻才撕裂一下
- 可读红线：正文层不做通道分离（只在标题/装饰上做），保证正文清晰

## 色彩与物理 Token
- **Primary**: `#0B0B0E`
- **Secondary**: `#EDEDED`
- **Accent**: `#FF2E4C` · `#00E5D8` · `#F5E000`
- **typography**: `{"heading":"font-mono font-bold uppercase text-[#EDEDED] tracking-tight","body":"font-mono text-[#EDEDED]/70","mono":"font-mono uppercase tracking-[0.2em] text-[#00E5D8]","sizes":{"hero":"text-[clamp(3rem,12vw,9rem)]","h1":"text-5xl md:text-7xl","h2":"text-3xl...`
- **border**: `{"width":"border-2","color":"border-[#EDEDED]/30","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-none","lg":"shadow-none","none":"shadow-none","hover":"hover:shadow-none","focus":"focus:shadow-none","colored":{}}`
- **spacing**: `{"section":"py-20 md:py-28","container":"px-6 md:px-10","card":"p-6","gap":{"sm":"gap-3","md":"gap-6","lg":"gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#0B0B0E]","secondary":"bg-[#101014]","accent":["bg-[#FF2E4C]","bg-[#00E5D8]","bg-[#F5E000]"]},"text":{"primary":"text-[#EDEDED]","secondary":"text-[#EDEDED]/70","muted":"text-[#EDEDED]/45"},"button":{"primary":"bg-[#FF2E4C] text-[...`

## 必须遵循（MUST / Do）
- 背景用 CRT 近黑 #0B0B0E，永远覆一层缓缓滚动的扫描线（repeating-linear-gradient + transform 滚动）
- 只用三原信号色：故障红 #FF2E4C、CRT 青 #00E5D8、测试卡黄 #F5E000，取自电视/测试卡
- 标题做 RGB 通道分离：红青双影 text-shadow + 轻微随机抖动，制造信号错位感
- 故障动效用 steps() 硬切：跳帧位移、VHS 横向撕裂、信号条横扫，绝不平滑过渡
- 硬边方角、实色平涂、粗边框、等宽/压缩粗体字，一切都硬
- 用 SMPTE 测试卡彩条作为标志性装饰（白黄青绿品红红蓝七条）
- 开场用 CRT 开机白闪 + 收缩（scaleY 0→1）
- 所有故障/闪烁/抖动写 prefers-reduced-motion 关闭，停在清晰测试卡终态防眩晕

## 风格红线（NEVER / Don't）
- 禁止合成波/outrun 的紫粉橙日落渐变与地平线网格——那是另一个风格
- 禁止圆角、柔光、柔和阴影——这是硬电子信号不是柔 UI
- 禁止第四种颜色，禁止把三原信号色调浑或降饱和
- 禁止满屏持续癫痫式抖动——故障是点睛，幅度小频率低
- 禁止在正文层做通道分离（只在标题/装饰做），否则正文不可读
- 禁止动画 top/left/width/height——扫描线/故障用 transform/clip-path
- 禁止忽略 prefers-reduced-motion（抖动闪烁有眩晕风险）
