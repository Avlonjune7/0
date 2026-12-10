# Maximalism（极繁主义）

- **Slug**: `maximalism`
- **类型**: visual · **分类**: expressive
- **关键词**: 极繁、华丽、层叠、混搭、饱和、装饰、丰富

## 定位与设计哲学
极繁主义设计——更多就是更多。层叠图案、混搭字体、饱和色彩、装饰性边框。与极简主义形成鲜明对比，拥抱丰富、华丽和视觉冲击。

> Maximalist design -- more is more. Layered patterns, mixed fonts, saturated colors, and decorative borders. A stark contrast to minimalism, embracing richness, opulence, and visual impact.

极繁主义（Maximalism）是对极简主义的直接反叛。它相信"更多就是更多"，拒绝留白的克制，拥抱层叠、装饰和视觉丰富性。从巴洛克宫殿到波西米亚室内设计，极繁主义一直是人类表达欲望的自然产物。

在数字设计中，极繁主义表现为大胆的撞色组合、多种字体的混搭使用、层叠的装饰性边框和图案背景。每一寸屏幕空间都被赋予视觉意义，每个元素都争夺注意力，却又在整体构图中达到一种混乱的和谐。

核心理念：
- 层叠丰富：多层视觉元素堆叠，背景图案、装饰性边框、阴影、渐变叠加使用
- 饱和撞色：热粉、明黄、电蓝、亮紫、翠绿大胆组合，拒绝灰度中性色
- 混搭字体：同一页面中混用衬线、无衬线、手写体，每个区域有独立的字体个性
- 装饰至上：边框使用双线、虚线、波浪线等多种样式，按钮和卡片添加额外装饰层

极繁主义适合时尚品牌、艺术展览、音乐节官网和创意作品集等需要强烈视觉表达的场景。它不适合追求效率和简洁的工具类产品。

设计极繁主义作品的关键在于——虽然一切都很"满"，但并非毫无逻辑。颜色之间需要有对比关系，字体之间需要有层级关系，装饰元素需要有节奏韵律。极繁，但不混乱。

## 色彩与物理 Token
- **Primary**: `#d4145a`
- **Secondary**: `#1a0a2e`
- **Accent**: `#ffbe0b` · `#3a86ff` · `#8338ec` · `#06d6a0`
- **typography**: `{"heading":"font-serif font-black uppercase tracking-widest","body":"font-sans","mono":"font-mono text-xs uppercase tracking-[0.3em]","sizes":{"hero":"text-6xl md:text-8xl lg:text-9xl","h1":"text-4xl md:text-6xl","h2":"text-3xl md:text-4xl","h3":"text-2xl md:t...`
- **border**: `{"width":"border-4","color":"border-[#d4145a]","radius":"rounded-sm","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[3px_3px_0px_#ffbe0b]","md":"shadow-[4px_4px_0px_#ffbe0b,8px_8px_0px_#3a86ff]","lg":"shadow-[6px_6px_0px_#ffbe0b,12px_12px_0px_#3a86ff]","none":"shadow-none","hover":"hover:shadow-[2px_2px_0px_#ffbe0b,4px_4px_0px_#3a86ff]","focus":"focus:shadow-[...`
- **spacing**: `{"section":"py-14 md:py-20 lg:py-28","container":"px-4 md:px-8 lg:px-12","card":"p-6 md:p-8","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#1a0a2e]","secondary":"bg-[#d4145a]","accent":["bg-[#ffbe0b]","bg-[#3a86ff]","bg-[#8338ec]","bg-[#06d6a0]"]},"text":{"primary":"text-white","secondary":"text-[#ffbe0b]","muted":"text-[#8338ec]/70"},"button":{"primary":"bg-gradient...`

## 必须遵循（MUST / Do）
- 使用饱和撞色组合：bg-[#d4145a], bg-[#ffbe0b], bg-[#3a86ff], bg-[#8338ec], bg-[#06d6a0]
- 混搭字体：标题 font-serif font-black，正文 font-sans，标签 font-mono
- 使用双边框或装饰性边框：border-4 border-double, border-[3px] border-dashed
- 添加多层阴影：shadow-[4px_4px_0px_#ffbe0b,8px_8px_0px_#3a86ff]
- 使用渐变背景叠加：bg-gradient-to-br from-[#d4145a] via-[#8338ec] to-[#3a86ff]
- 大胆使用 uppercase tracking-widest 和超大字号 text-6xl 以上
- 卡片和容器添加装饰性伪元素和图案背景
- 使用 rotate 和 skew 变换增加动态感

## 风格红线（NEVER / Don't）
- 禁止使用灰度中性色（gray-300, gray-400, gray-500）作为主色
- 禁止使用过多留白（gap-16 以上的间距）
- 禁止使用单一字体贯穿全页
- 禁止使用 1px 细边框（border 或 border-[1px]）
- 禁止使用低饱和度配色（opacity-30 以下的主色）
- 禁止使用极简的无装饰设计
- 禁止使用纯白 bg-white 作为大面积背景
