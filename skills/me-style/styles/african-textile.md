# African Textile（非洲纺织）

- **Slug**: `african-textile`
- **类型**: visual · **分类**: expressive
- **关键词**: 非洲、Kente、编织、扎染、纺织、大地、手工

## 定位与设计哲学
西非Kente布和Adire扎染为灵感的设计风格，大胆的几何编织图案、大地色与鲜明色彩的碰撞、手工质感。

> Design style inspired by West African Kente cloth and Adire tie-dye, featuring bold geometric weave patterns, earth tones clashing with vivid colors, and handcrafted textures.

African Textile（非洲纺织）以西非的Kente编织布和Adire靛蓝扎染为灵感源泉，将数百年的纺织工艺传统转化为充满生命力的数字设计语言。

核心理念：
- 大胆几何：Kente布的经纬编织产生强烈的几何条纹与色块，每种图案都承载着特定的文化含义和社会地位象征
- 大地色调：深木色、赤陶橙、沙金色构成温暖而厚重的色彩基底，呼应非洲大陆的红土与草原
- 手工质感：粗糙的织物纹理、不完美的手工边缘，赋予界面独特的人文温度
- 色彩碰撞：大地暖调与森林绿的鲜明对比，模拟Kente布中亮色条纹穿插于深色背景的视觉冲击

Kente布在阿坎族文化中被称为"国王之布"（nwentoma），其编织技法已被联合国教科文组织列为非物质文化遗产。每一种颜色和图案组合都代表不同的格言、历史事件或哲学理念。

适用场景包括文化品牌、手工艺品电商、教育平台以及任何希望传达力量、传统与大地联结感的项目。

## 色彩与物理 Token
- **Primary**: `#c4501f`
- **Secondary**: `#2c1810`
- **Accent**: `#f0c75e` · `#1a5632` · `#e8d5b5` · `#80e671`
- **typography**: `{"heading":"font-bold uppercase tracking-widest text-[#2c1810]","body":"font-sans tracking-wide","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-7xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-4xl","h3":"text-xl md:text-2xl","body":"te...`
- **border**: `{"width":"border-2","color":"border-[#2c1810]","radius":"rounded-lg","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[2px_2px_0px_#2c1810]","md":"shadow-[4px_4px_0px_#2c1810]","lg":"shadow-[6px_6px_0px_#2c1810]","none":"shadow-none","hover":"hover:shadow-[6px_6px_0px_#2c1810]","focus":"focus:shadow-[0_0_0_3px_rgba(196,80,31,0.2)]","colored":{"gold":"shadow-[4px...`
- **spacing**: `{"section":"py-12 md:py-20 lg:py-28","container":"px-4 md:px-8 lg:px-12","card":"p-6 md:p-8","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#2c1810]","secondary":"bg-[#e8d5b5]","accent":["bg-[#c4501f]","bg-[#f0c75e]","bg-[#1a5632]"]},"text":{"primary":"text-[#2c1810]","secondary":"text-[#e8d5b5]","muted":"text-[#2c1810]/60"},"button":{"primary":"bg-[#c4501f] text-[#e8...`

## 必须遵循（MUST / Do）
- 使用Kente橙 bg-[#c4501f] 和金色 bg-[#f0c75e] 做强调元素
- 使用深木色 bg-[#2c1810] 做主背景传达厚重感
- 使用沙色 bg-[#e8d5b5] 做辅助背景和卡片底色
- 使用森林绿 text-[#1a5632] 做文本和装饰色
- 采用几何条纹、色块等装饰模拟编织图案
- 使用粗边框 border-2 或 border-4 传达织物的结构感
- 组件使用小圆角 rounded-lg 保持手工但不粗糙
- 标题使用 font-bold uppercase tracking-widest 传达庄重感
- 交互节奏保持沉稳，优先使用 duration-300
- 点击态加入按压阻尼（active:scale-[0.98] + active:brightness-90）
- 悬停时允许局部织纹块轻微错位，模拟织物拉扯

## 风格红线（NEVER / Don't）
- 禁止使用霓虹色或高饱和荧光色 text-[#00ffff]
- 禁止使用柔和粉彩色调 bg-pink-100, bg-purple-100
- 禁止使用纯白背景 bg-white
- 禁止使用玻璃拟态或模糊效果 backdrop-blur
- 禁止省略几何装饰元素
- 禁止使用轻飘快速交互（duration-75 + 大幅位移）
