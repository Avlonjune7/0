# Creative Studio（创意工作室风）

- **Slug**: `studio-bold`
- **类型**: visual · **分类**: modern
- **关键词**: 工作室、创意、作品集、代理、品牌、项目展示、大胆、现代

## 定位与设计哲学
一种大胆、自信的作品集风格，适合设计工作室、创意机构与自由职业者。超大标题、色彩碰撞、丰富悬停态、客户徽标墙与团队网格——专业但不刻板，充满个性。

> A bold, confident portfolio style for design studios, agencies, and freelancers. Oversized typography, bold color blocking, rich hover states, client logo walls, and team grids — professional but never corporate, with personality built in.

创意工作室风是"设计师为自己做的网站"：把 agency 网站的所有表达欲都放出来，但用克制兜底。

核心理念：
- 大胆即态度：超大字号、全宽色块、满出血图片——不做平静的中性背景，每一屏都在说"这就是我们的品味"
- 悬挂式导航：nav 吸顶但不死贴，hover 时珊瑚色划线或块状标记，让导览本身变成界面表情
- 项目卡片即海报：每张 project card 都是一张小海报——标题占 30% 高度，悬停时上滑、放大、色偏移，告诉浏览者"点我会发生好事"
- 色彩块即分区：不用传统卡片框线，用珊瑚色或浅沙色色块来切功能区域，header 全黑、project 区浅沙、footer 更暗，视觉节奏由背景色驱动
- 证明即信任：客户徽标墙、团队头像网格、引用语块——在不会打断浏览流的节奏中植入社会证明

设计原则：
- 层级靠尺寸和重量，不靠颜色：标题可以大到 text-7xl，副标题用 text-xl font-normal，体量差就是层级差
- 悬停态必须值得等：transition-duration-300、scale-105、shadow-2xl、border 变色，四个同时发生才会让浏览者觉得"这个站点活着"
- 单色背景色块是版式骨架：深色区用 #1A1A1A + #0D0D0D 退到底层，浅色区用 #F5F5F0 做呼吸层，珊瑚色只出现在需要视线着陆的地方
- 留白是奢侈品：section 间距 py-24 起步，让每个色块有充分的呼吸感再换到下一个
- 字体只用无衬线：Inter 或同类，字重用 400-700-900 三个档，不做多层字重混搭

## 色彩与物理 Token
- **Primary**: `#1A1A1A`
- **Secondary**: `#FFFFFF`
- **Accent**: `#FF6B6B` · `#F5F5F0` · `#333333` · `#0D0D0D`
- **typography**: `{"heading":"font-bold tracking-tight text-[#1A1A1A]","body":"font-sans font-light leading-relaxed","mono":"font-mono text-sm text-white/50","sizes":{"hero":"text-6xl md:text-7xl lg:text-8xl","h1":"text-4xl md:text-5xl lg:text-6xl","h2":"text-3xl md:text-4xl","...`
- **border**: `{"width":"border-2","color":"border-white/20","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-sm","md":"shadow-md","lg":"shadow-2xl","none":"shadow-none","hover":"hover:shadow-2xl","focus":"focus:shadow-md","colored":{}}`
- **spacing**: `{"section":"py-20 md:py-28 lg:py-32","container":"px-6 md:px-12 lg:px-16","card":"p-6 md:p-8","gap":{"sm":"gap-4 md:gap-6","md":"gap-6 md:gap-8","lg":"gap-8 md:gap-12"}}`
- **colors**: `{"background":{"primary":"bg-[#1A1A1A]","secondary":"bg-[#F5F5F0]","accent":["bg-[#FF6B6B]","bg-[#333333]","bg-[#0D0D0D]","bg-[#E55A5A]"]},"text":{"primary":"text-[#1A1A1A]","secondary":"text-[#333333]","muted":"text-white/40"},"button":{"primary":"bg-[#FF6B6B...`

## 必须遵循（MUST / Do）
- 深色背景区 bg-[#1A1A1A] 搭配 text-white，浅色区 bg-[#F5F5F0] 搭配 text-[#1A1A1A]
- 超大 hero 标题 text-6xl md:text-7xl lg:text-8xl font-bold leading-[0.95] tracking-tight text-white，其中部分文字用 text-[#FF6B6B] 高亮
- project card 使用 bg-[#F5F5F0] rounded-none overflow-hidden group，悬停时 group-hover:scale-[1.02] group-hover:shadow-2xl transition-all duration-300
- CTA 按钮使用 bg-[#FF6B6B] text-white font-bold px-8 py-4 text-lg hover:bg-[#E55A5A] hover:shadow-xl hover:-translate-y-0.5 transition-all duration-300
- 客户徽标行：flex flex-wrap justify-center gap-12 py-12 opacity-60 grayscale hover:grayscale-0 transition-all duration-300
- 分割用有色块：两个 section 之间不依赖 border，而是 bg 切换——深色区起、浅色区落、再深色区收尾
- 导航吸顶：fixed top-0 w-full z-50 bg-[#1A1A1A]/95 backdrop-blur-sm border-b border-white/10，hover 项用 text-[#FF6B6B]
- 引用语块 testimonial：max-w-4xl mx-auto text-center italic text-2xl md:text-3xl leading-relaxed text-[#1A1A1A] px-12 py-16

## 风格红线（NEVER / Don't）
- 禁止用小号或标准字号做 hero 标题（< text-5xl）：创意工作室的 hero 必须自带冲击力
- 禁止圆角 rounded-lg 及以上（除非头像）：project card 应当直角干净，圆角会软化自信感
- 禁止衬线字体：所有文本必须无衬线，正文用 font-light 或 font-normal，标题用 font-bold 或 font-black
- 禁止细边框分割：section 切换靠 bg 色块而非 border，色块的切换本身就是分隔符
- 禁止纯白色背景 bg-white：深色区用 #1A1A1A，浅色区用 #F5F5F0，白色只出现在文字上
