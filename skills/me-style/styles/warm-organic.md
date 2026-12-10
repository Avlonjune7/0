# Warm Organic（暖感有机风）

- **Slug**: `warm-organic`
- **类型**: visual · **分类**: minimal
- **关键词**: 有机、温暖、自然、大地色、陶土、作品集、手工、建筑师

## 定位与设计哲学
温暖的自然主义作品集风格：陶土与黏土色系、天然质感、柔和阴影与有机曲线。为建筑师、室内设计师、产品设计师、陶瓷艺术家与景观设计师而设计。设计本身像手工制作——仿佛印在了纹理纸上。

> A warm, naturalist portfolio style for architects, interior designers, product designers, ceramic artists, and landscape architects. Think warm-toned minimalism: terracotta and clay colors, natural textures, soft shadows, organic curves, and a palpable sense of craft. The design itself feels handmade — like it was printed on textured paper.

暖感有机风是"大地色系的呼吸感"：把陶土、黏土、沙粒与橄榄枝的颜色织进数字界面，让网页像一件手捏的陶器一样温暖而有触感。

核心理念：
- 大地即是色盘：#F5F0EB 的未漂纸色不是空缺，而是黏土的底色；#C86A4A 的陶土色不是装饰，是火烧过的痕迹；#7A8B5E 的橄榄绿不是点缀，是窗外那棵树的颜色
- 有机即真实：曲线不应被强制拉直，边界不应被完美切割。圆角是水流打磨过的鹅卵石，不是气泡——rounded-lg 但不 rounded-2xl，有温度但不刻意
- 质感即内容：软阴影（claymorphism-lite）让卡片像轻压在纸面上，自然的米色分层暗示纸张的叠放与材质的厚度
- 手工感即信任：不打磨到绝对光滑，保留一点"未完成"的呼吸。设计师并不隐藏手迹，就像陶艺家不会磨掉指纹

设计原则：
- 温润的明暗对比：深褐 #2D2A24 与暖白 #F5F0EB 之间不追求极端对比，而是阳光透过亚麻窗帘后的柔和反差
- 圆角克制：只做 rounded-lg，但 corners 的曲率足够让所有锐利边缘消失，像被水冲刷过的卵石
- 阴影带温度：box-shadow 不用冷灰 #000，用暖褐 #2D2A24 半透明，让影子落在大地上而不是水泥上
- 纹理是底色：纯色块保留一点肌理暗示（通过 background pattern 或噪点），不让数字表面过于冰冷
- 绿色代表生长：橄榄绿 #7A8B5E 作为自然隐喻出现在植物插图、生态数据或二级强调中，衬在陶土旁就像一株盆栽立在陶罐边

## 色彩与物理 Token
- **Primary**: `#2D2A24`
- **Secondary**: `#F5F0EB`
- **Accent**: `#C86A4A` · `#7A8B5E` · `#D4BFA5` · `#E8DED1`
- **typography**: `{"heading":"font-serif font-medium text-[#2D2A24] tracking-tight","body":"font-sans text-[#2D2A24] leading-relaxed","mono":"font-mono text-[#2D2A24]/60 text-sm","sizes":{"hero":"text-3xl md:text-5xl lg:text-6xl","h1":"text-3xl md:text-4xl lg:text-5xl","h2":"te...`
- **border**: `{"width":"border","color":"border-[#D4BFA5]","radius":"rounded-lg","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_2px_8px_-2px_rgba(45,42,36,0.08)]","md":"shadow-[0_4px_20px_-4px_rgba(45,42,36,0.10)]","lg":"shadow-[0_8px_30px_-6px_rgba(45,42,36,0.12)]","none":"shadow-none","hover":"hover:shadow-[0_8px_30px_-6px_rgba(45,42,36,0.15)]","focus":"focus:shadow-...`
- **spacing**: `{"section":"py-16 md:py-24","container":"px-4 md:px-8 lg:px-12","card":"p-5 md:p-6","gap":{"sm":"gap-3","md":"gap-6","lg":"gap-8 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#F5F0EB]","secondary":"bg-[#E8DED1]","accent":["bg-[#C86A4A]","bg-[#7A8B5E]","bg-[#D4BFA5]","bg-[#F5F0EB]"]},"text":{"primary":"text-[#2D2A24]","secondary":"text-[#2D2A24]/65","muted":"text-[#2D2A24]/40"},"button":{"primary":"bg-[...`

## 必须遵循（MUST / Do）
- 背景使用 bg-[#F5F0EB] 暖白底色，卡片和面板用 bg-[#E8DED1] 或 bg-white/60 半透明白叠加
- 圆角统一为 rounded-lg，粗看是圆角但曲率自然，像水流打磨过的鹅卵石
- 卡片阴影用 warm shadow：shadow-[0_4px_20px_-4px_rgba(45,42,36,0.12)] 暖褐半透，不用冷灰
- 正文使用 font-sans text-[#2D2A24] leading-relaxed，标题用 font-serif font-medium 或 font-sans font-light tracking-wide
- 强调色用 text-[#C86A4A] 陶土红做链接与 CTA，bg-[#C86A4A] 做按钮；橄榄绿 text-[#7A8B5E] 做二级标签与自然元素
- 分割线用 warm hairline：border-t border-[#D4BFA5] opacity-60，像纸张叠放留下的自然阴影
- 输入框用 bg-[#E8DED1]/40 暖灰底、border-[#D4BFA5] 边线、focus 时切换陶土色 border-[#C86A4A] ring-1 ring-[#C86A4A]/20
- 装饰分隔元素用圆形或有机形状：w-12 h-12 rounded-full bg-[#D4BFA5]/30 配合极细橄榄绿点

## 风格红线（NEVER / Don't）
- 禁止使用冷灰色 #999 / #6B7280 作为文字或背景中性色——所有中性色必须偏暖
- 禁止高饱和霓虹色或冷调蓝——#C86A4A 陶土红和 #7A8B5E 橄榄绿是唯二的强调色
- 禁止玻璃拟态（backdrop-blur + 半透明白）——有机质感来自暖色分层与软阴影，不是毛玻璃
- 禁止正文使用纯黑 #000000，#2D2A24 深褐是正文颜色的上限
