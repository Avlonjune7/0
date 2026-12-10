# Shoujo Manga（少女漫画风）

- **Slug**: `shoujo-manga`
- **类型**: visual · **分类**: expressive
- **关键词**: 少女漫画、樱花、闪光、花瓣、爱心、浪漫、柔美

## 定位与设计哲学
少女漫画特有的浪漫美学，网点纹理背景、花朵框线装饰、缎带横幅标题、多角星闪光效果、蕾丝边框和爱心元素，以粉色主色调呈现梦幻柔美的视觉体验。

> The distinctive romantic aesthetics of shoujo manga, featuring screentone texture backgrounds, flower frame decorations, ribbon banner titles, multi-point sparkle effects, lace borders, and heart elements, presented in a pink-dominant palette for a dreamy, soft visual experience.

Shoujo Manga 风格源于日本少女漫画的经典视觉语言，以浪漫、梦幻、柔美为核心。

核心理念：
- 网点纹理：screentone dot pattern 作为面板和区域背景的标志性装饰
- 花朵框线：五瓣花作为面板边角装饰，营造画框感
- 缎带横幅：ribbon banner 作为章节标题和分割线
- 多角闪光：4/6/8-point sparkle star 星光效果，用金色呈现梦幻感
- 蕾丝边框：scalloped lace border 作为卡片顶部/底部装饰
- 漫画分格：asymmetric manga panel grid 模拟漫画页面排版
- 樱花飘落：cherry blossom petal 作为散点装饰元素

## 色彩与物理 Token
- **Primary**: `#ffb7c5`
- **Secondary**: `#fff5f7`
- **Accent**: `#c4b5fd` · `#fde68a` · `#fecdd3` · `#f8a9d7`
- **typography**: `{"heading":"font-sans font-bold","body":"font-sans leading-relaxed","mono":"font-mono","sizes":{"hero":"text-5xl md:text-7xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-4xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"...`
- **border**: `{"width":"border-2","color":"border-[#ffb7c5]/20","radius":"rounded-2xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_2px_10px_#ffb7c520]","md":"shadow-[0_4px_15px_#ffb7c530]","lg":"shadow-[0_4px_20px_#ffb7c540]","none":"shadow-none","hover":"hover:shadow-[0_8px_30px_#ffb7c540]","focus":"focus:shadow-[0_0_12px_#ffb7c540]","colored":{"pink":"shadow-[0_4px_15px...`
- **spacing**: `{"section":"py-12 md:py-20 lg:py-28","container":"px-4 md:px-8 lg:px-12","card":"p-5 md:p-8","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#fff5f7]","secondary":"bg-white","accent":["bg-[#ffb7c5]","bg-[#c4b5fd]","bg-[#fde68a]","bg-[#fecdd3]"]},"text":{"primary":"text-[#4a5568]","secondary":"text-[#ffb7c5]","muted":"text-[#4a5568]/40"},"button":{"primary":"bg-[#ffb7c5...`

## 必须遵循（MUST / Do）
- 使用粉色系作为主色调（樱花粉 #ffb7c5）
- 添加网点纹理背景 screentone（radial-gradient 实现圆点图案）
- 使用花朵图标 Flower2 作为面板边角装饰
- 使用缎带横幅（ribbon banner with clip-path tails）作为章节标题
- 添加多角星闪光效果（金色 #fde68a 圆点带 glow shadow）
- 使用蕾丝 scallop 边框（radial-gradient 实现波浪边缘）
- 使用圆角设计（rounded-full 按钮, rounded-2xl 卡片, rounded-3xl 面板）
- 保持浅色背景（珍珠白 #fff5f7, 白色 #ffffff）
- 使用漫画分格的不对称网格排版（grid-cols-12 span 混合）
- 交互采用柔和膨胀和粉色大光晕，模拟少女漫画心跳感（Dokidoki Bounce）
- 网点纹理在 hover 时可微幅提亮或轻微位移，增强翻页感
- active 状态使用柔软回弹和低冲击反馈，保持梦幻基调

## 风格红线（NEVER / Don't）
- 禁止使用深色或暗色调背景
- 禁止使用野蛮主义风格的粗边框
- 禁止使用等宽字体 font-mono
- 禁止使用强烈的硬阴影或 RGB 分离阴影
- 禁止使用纯黑背景或深灰背景
- 禁止使用短促生硬的 100ms 动画和机械下沉反馈
- 禁止用高对比硬光代替柔焦粉彩阴影
