# Graffiti Street（涂鸦街头）

- **Slug**: `graffiti-street`
- **类型**: visual · **分类**: expressive
- **关键词**: 涂鸦、街头、喷漆、撞色、都市、反叛、标签

## 定位与设计哲学
街头涂鸦艺术风格，喷漆质感、大胆的撞色、手写体标签、砖墙背景。都市文化与反叛精神的视觉表达。

> Street graffiti art style with spray-paint textures, bold clashing colors, hand-lettered tags, and brick-wall backgrounds. A visual expression of urban culture and rebellious spirit.

涂鸦街头（Graffiti Street）风格源自20世纪60年代纽约地铁和费城街头的涂鸦文化，是嘻哈文化四大元素之一。从早期的简单"tag"签名到后来的"wildstyle"和"piece"（masterpiece），涂鸦始终是城市青年自我表达和反叛精神的象征。

在数字设计中，涂鸦风格通过以下方式重现街头的原始能量：深灰/近黑 #1c1c1e 模拟沥青路面和砖墙底色；喷漆红 #ff2d55 和霓虹青 #00e5ff 是标志性的高饱和度撞色；粗犷的大写字母和倾斜文字模拟喷漆书写的随性。

核心理念：
- 喷漆质感：text-shadow 和 drop-shadow 模拟喷漆扩散的毛边效果
- 大胆撞色：红、青、黄、紫、橙五色高饱和度对撞，拒绝和谐，追求冲击
- 手写标签：倾斜文字 -rotate-[N deg]、大写粗体、不规则间距模拟手喷标签
- 砖墙背景：深灰底色配合微妙的网格纹理暗示砖墙或混凝土墙面

涂鸦风格适合音乐厂牌网站、街头服饰品牌、滑板文化社区、独立音乐人主页等需要表达都市反叛精神和青年文化认同的场景。

关键原则：涂鸦从不对齐，从不温和，从不请求许可。每一个元素都应该有"直接喷上去"的即兴感和力量感。

## 色彩与物理 Token
- **Primary**: `#ff2d55`
- **Secondary**: `#1c1c1e`
- **Accent**: `#00e5ff` · `#ffea00` · `#b620e0` · `#ff6d00`
- **typography**: `{"heading":"font-black uppercase tracking-wider","body":"font-bold","mono":"font-mono font-bold uppercase tracking-widest","sizes":{"hero":"text-7xl md:text-9xl","h1":"text-5xl md:text-7xl","h2":"text-3xl md:text-5xl","h3":"text-2xl md:text-3xl","body":"text-s...`
- **border**: `{"width":"border-4","color":"border-[#ff2d55]","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[3px_3px_0px_#00e5ff]","md":"shadow-[4px_4px_0px_#00e5ff]","lg":"shadow-[6px_6px_0px_#00e5ff]","none":"shadow-none","hover":"hover:shadow-[2px_2px_0px_#00e5ff]","focus":"focus:shadow-[0_0_12px_rgba(0,229,255,0.3)]","colored":{"red":"shadow-[4px_4...`
- **spacing**: `{"section":"py-12 md:py-20 lg:py-28","container":"px-4 md:px-8 lg:px-12","card":"p-6 md:p-8","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-8"}}`
- **colors**: `{"background":{"primary":"bg-[#1c1c1e]","secondary":"bg-[#ff2d55]","accent":["bg-[#00e5ff]","bg-[#ffea00]","bg-[#b620e0]","bg-[#ff6d00]"]},"text":{"primary":"text-white","secondary":"text-[#00e5ff]","muted":"text-white/60"},"button":{"primary":"bg-[#ff2d55] te...`

## 必须遵循（MUST / Do）
- 使用深灰/近黑 bg-[#1c1c1e] 作为主背景模拟砖墙/沥青
- 使用高饱和度撞色：text-[#ff2d55], text-[#00e5ff], text-[#ffea00], text-[#b620e0]
- 文字使用 font-black uppercase 并添加随机旋转 -rotate-[N deg]
- 使用 text-shadow 或 drop-shadow 模拟喷漆扩散效果
- 按钮和标签使用粗边框 border-4 和硬偏移阴影 shadow-[Npx_Npx_0px]
- 元素添加 skew-x 或 skew-y 变换增加街头动态感
- 使用不同颜色的下划线 underline decoration 模拟喷漆划线
- 混用超大字号（text-7xl+）和超小字号（text-xs）形成对比

## 风格红线（NEVER / Don't）
- 禁止使用柔和的粉彩色（pastel colors）
- 禁止使用纤细字体（font-light, font-thin）
- 禁止使用对称整齐的网格布局
- 禁止使用圆润可爱的元素（rounded-full on cards）
- 禁止使用毛玻璃效果（backdrop-blur）
- 禁止使用温暖舒适的配色方案
