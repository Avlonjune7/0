# Medieval Manuscript（中世纪手抄本）

- **Slug**: `medieval-manuscript`
- **类型**: visual · **分类**: retro
- **关键词**: 中世纪、手抄本、泥金、花体、羊皮纸、哥特字体、装饰

## 定位与设计哲学
中世纪泥金手抄本风格，花体首字母、羊皮纸质感、金色与深红装饰性边框。哥特式黑体字与插画元素相结合。

> Medieval illuminated manuscript style with ornate drop-cap initials, parchment textures, gold and deep-red decorative borders. Gothic blackletter combined with illustrative elements.

中世纪泥金手抄本（Illuminated Manuscript）是西方书籍艺术的巅峰形态，诞生于修道院的缮写室中。每一页都是信仰与美学的结合——金箔装饰的首字母、精细的藤蔓纹样、深红与深绿的矿物颜料，以及羊皮纸特有的温暖质感。

在数字设计中，手抄本风格通过以下方式重现那个时代的庄重与精致：羊皮纸色 #f0e6d0 作为基底，模拟动物皮革的温暖色调；深红 #8b1a1a 用于标题和装饰，象征矿物颜料中的朱砂；金色 #c9a74e 用于边框、分隔线和重要装饰，呼应泥金工艺。

核心理念：
- 泥金装饰：金色 border 和 divider 模拟金箔贴附效果，关键元素使用金色高亮
- 花体首字母：标题首字放大（text-6xl 以上），使用衬线字体模拟哥特黑体字效果
- 羊皮纸质感：bg-[#f0e6d0] 底色配合微妙的 radial-gradient 模拟羊皮纸的色差
- 装饰性边框：双线边框 border-double、角落装饰和藤蔓纹样暗示

手抄本风格适合历史博物馆网站、古典文学项目、中世纪主题游戏界面、红酒和手工艺品品牌等需要营造古典庄重氛围的场景。

字体选择至关重要：衬线字体（font-serif）贯穿始终，标题使用粗体大写以模拟哥特式黑体字的视觉重量，正文使用常规字重保证可读性。

## 色彩与物理 Token
- **Primary**: `#8b1a1a`
- **Secondary**: `#f0e6d0`
- **Accent**: `#c9a74e` · `#2d4a2d` · `#3d2b1f` · `#6bc15e`
- **typography**: `{"heading":"font-serif font-bold uppercase tracking-wider","body":"font-serif leading-relaxed","mono":"font-serif text-xs italic tracking-wider","sizes":{"hero":"text-6xl md:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:tex...`
- **border**: `{"width":"border-4","color":"border-[#c9a74e]","radius":"rounded-sm","style":"border-double"}`
- **shadow**: `{"sm":"shadow-[1px_1px_0px_#3d2b1f]","md":"shadow-[2px_2px_0px_#3d2b1f]","lg":"shadow-[3px_3px_0px_#3d2b1f]","none":"shadow-none","hover":"hover:shadow-[1px_1px_0px_#3d2b1f]","focus":"focus:shadow-[0_0_8px_rgba(201,167,78,0.2)]","colored":{}}`
- **spacing**: `{"section":"py-14 md:py-24 lg:py-32","container":"px-6 md:px-12 lg:px-16","card":"p-6 md:p-8","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#f0e6d0]","secondary":"bg-[#8b1a1a]","accent":["bg-[#c9a74e]","bg-[#2d4a2d]","bg-[#3d2b1f]"]},"text":{"primary":"text-[#3d2b1f]","secondary":"text-[#8b1a1a]","muted":"text-[#3d2b1f]/60"},"button":{"primary":"bg-[#8b1a1a] text-[#f0...`

## 必须遵循（MUST / Do）
- 使用羊皮纸色 bg-[#f0e6d0] 作为主背景底色
- 使用金色 border-[#c9a74e] 和 text-[#c9a74e] 作为装饰和高亮
- 使用深红 text-[#8b1a1a] 作为标题和重要文字颜色
- 使用 border-double border-4 或 border-[3px] 模拟手抄本双线边框
- 标题首字使用 text-5xl 以上的放大效果（Drop Cap）
- 全页使用衬线字体 font-serif 保持古典一致性
- 使用深棕 #3d2b1f 作为正文文字色和辅助边框色
- 添加角落装饰暗示：伪元素或小图标模拟藤蔓纹样
- 按钮 :active 向右下偏移：active:translate-x-[3px] active:translate-y-[3px] active:shadow-[1px_1px_0px_#3d2b1f]（Wax Seal Impact，火漆印章按压感）
- 金色边框 hover 时缓慢提亮：hover:border-[#dfbf66] transition-all duration-700 ease-in-out（Gold Leaf Shimmer，烛光映照金箔）
- 卡片使用 group 类，角落装饰 group-hover:opacity-100，首字母 group-hover:drop-shadow-[0_0_8px_rgba(201,167,78,0.6)] 金箔浮现
- 按钮悬停：hover:shadow-[5px_5px_0px_#3d2b1f]（阴影加重，压印加深预告）

## 风格红线（NEVER / Don't）
- 禁止使用无衬线字体 font-sans 作为主字体
- 禁止使用现代渐变（bg-gradient-to-r 等现代配色渐变）
- 禁止使用霓虹色、荧光色或高饱和度现代色彩
- 禁止使用毛玻璃效果（backdrop-blur）
- 禁止使用纯黑 bg-black 或纯白 bg-white 背景
- 禁止使用圆角 rounded-xl 以上的现代圆角
- 禁止使用科技感或未来感的设计元素
- 禁止按钮使用 hover:-translate-y-*（羊皮纸是平铺的，无悬浮感）
- 禁止按钮缺少 active:translate-x-[3px] active:translate-y-[3px]（Wax Seal Impact 是核心交互特征）
- 禁止动画 duration < 300ms（手抄本的庄重感需要缓慢、从容的过渡）
