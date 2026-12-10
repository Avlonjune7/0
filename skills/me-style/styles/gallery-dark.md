# Dark Gallery（暗色画廊风）

- **Slug**: `gallery-dark`
- **类型**: visual · **分类**: minimal
- **关键词**: 摄影、画廊、暗色、作品集、全出血、大图、极简、视觉艺术家

## 定位与设计哲学
暗色调摄影画廊作品集风格：近黑背景让全出血图片成为绝对主角，温琥珀色点缀无信息，超轻极简排版安静退后。适合摄影师、电影人、视觉艺术家的作品展示。

> A dark photography gallery portfolio: near-black canvases let full-bleed images command absolute attention; warm amber accents highlight metadata and captions while ultra-light typography retreats into the background. For photographers, filmmakers, and visual artists whose work speaks louder than chrome.

暗色画廊风是"减法即策展"的设计实践——拿掉一切与作品争抢注意力的元素，只留下承载观看的框架。

核心理念：
- 暗场即画框：#0A0A0A 近黑背景不是"深色模式"，而是实体画廊的暗场空间——让每一张照片从黑暗中浮现，像展厅里被聚光灯照亮的作品
- 全出血即尊重：图片撑满容器边缘，不设 padding、不加阴影、不设边框——让图像自身成为边界，让细节无所遁形
- 琥珀色即现场感：#C4956A 温琥珀色只用于日期、标签、图注与展签——就像暗室里那盏小暖灯，只照亮信息的轮廓，不照亮信息本身
- 克制即信任：超轻字重（font-light）、hairline 细线分隔、大间距、大字号字距（tracking-wider）——设计越退让，观看越专注
- 无衬线即当代：正文必须无衬线（font-sans），杜绝一切装饰性字体与华丽字形——像画廊导览册一样安静、精准、不打扰

设计原则：
- 色彩即氛围：#0A0A0A 底色创造沉浸暗场，#1A1A1A 用于卡片与容器的微妙分层，#2A2A2A 用于分隔线与边框的分界——视觉层次靠灰度堆叠完成，不靠色相变化
- 排版即呼吸：标题用超大字号、极轻字重、紧密行距制造视觉冲击；元信息用超小号、大写、大字号字距保持克制——两种节奏互为观照
- 图片即叙事：传统"标题在上、正文在下"的卡片布局在此消解——图片本身就是标题。caption 仅补充上下文：时间、地点、媒介、尺寸
- 网格即节奏：等宽网格排列作品缩略图，行与行之间预留呼吸感；hover 仅做微弱的亮度变化——让观看者自主选择目光的落点
- 转场即沉浸：页面切换与 lightbox 打开应当平滑、不抢戏——至少 300ms ease-out，像电影 fade 一样自然

这就是暗色画廊风：不是"深色版极简"，而是"实体画廊体验的数字化"——把展厅的仪式感、暗场的沉浸感、展签的克制感，忠实翻译成像素。

## 色彩与物理 Token
- **Primary**: `#0A0A0A`
- **Secondary**: `#FFFFFF`
- **Accent**: `#C4956A` · `#FFFFFF` · `#2A2A2A` · `#1A1A1A`
- **typography**: `{"heading":"font-sans font-light tracking-tight text-white","body":"font-sans font-light text-white leading-relaxed","mono":"font-mono text-[#C4956A] text-sm","sizes":{"hero":"text-5xl md:text-7xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text...`
- **border**: `{"width":"border","color":"border-[#2A2A2A]","radius":"rounded-sm","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-none","lg":"shadow-none","none":"shadow-none","hover":"shadow-none","focus":"shadow-none","colored":{}}`
- **spacing**: `{"section":"py-16 md:py-24 lg:py-32","container":"px-6 md:px-8 lg:px-12","card":"p-0","gap":{"sm":"gap-2 md:gap-3","md":"gap-4 md:gap-6","lg":"gap-8 md:gap-12"}}`
- **colors**: `{"background":{"primary":"bg-[#0A0A0A]","secondary":"bg-[#1A1A1A]","accent":["bg-[#C4956A]","bg-white","bg-[#2A2A2A]","bg-[#1A1A1A]"]},"text":{"primary":"text-white","secondary":"text-[#666666]","muted":"text-[#4A4A4A]"},"button":{"primary":"bg-[#1A1A1A] text-...`

## 必须遵循（MUST / Do）
- 全出血图片：在容器上用 overflow-hidden、图片上用 object-cover w-full h-full，容器 padding-0
- 背景使用 bg-[#0A0A0A]，卡片与侧面板使用 bg-[#1A1A1A]，分隔线使用 border-[#2A2A2A]
- 元信息（日期、标签、地点、展签）使用 text-[#C4956A] text-[10px] uppercase tracking-[0.15em] font-light
- 正文使用 font-sans font-light text-white，大标题使用 text-4xl md:text-6xl lg:text-7xl font-light tracking-tight
- 卡片使用 border border-[#2A2A2A] rounded-sm，不加阴影不设投影
- 作品缩略图网格使用 grid grid-cols-2 md:grid-cols-3 gap-4 md:gap-6，hover:opacity-90 微亮度变化
- 页面导航使用 px-6 md:px-8 py-4 md:py-5 border-b border-[#2A2A2A]，链接使用 text-[11px] uppercase tracking-[0.15em] font-light
- 输入框使用 bg-[#0A0A0A] border-[#2A2A2A] focus:border-[#C4956A] focus:ring-1 focus:ring-[#C4956A]/30 rounded-sm

## 风格红线（NEVER / Don't）
- 禁止使用彩色阴影（shadow-lg shadow-2xl）与渐变背景（bg-gradient-*）——破坏暗场纯净度
- 禁止亮色背景（bg-white bg-gray-50 bg-gray-100）——打破暗场沉浸感
- 禁止彩色或明亮的分隔线：所有分隔线使用 border-[#2A2A2A] hairline 极细
- 禁止衬线字体（font-serif）与粗重字重（font-bold font-semibold）——保持当代无衬线与轻量化
- 禁止在图片周围添加 padding 或边框——图片必须全出血
