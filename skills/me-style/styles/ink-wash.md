# Ink Wash（水墨画风）

- **Slug**: `ink-wash`
- **类型**: visual · **分类**: minimal
- **关键词**: 水墨、国画、留白、意境、东方、书法、文化、气韵

## 定位与设计哲学
源自中国传统水墨画的设计风格，以墨色浓淡干湿变化营造空灵意境，大量留白表达'气韵生动'，适合文化品牌、茶道、书法和东方美学项目。

> A design style rooted in traditional Chinese ink wash painting, creating ethereal moods through variations in ink density and moisture, with generous whitespace expressing 'vivid spirit resonance'. Ideal for cultural brands, tea ceremony, calligraphy, and Eastern aesthetics projects.

水墨画风（Ink Wash）源自中国传统绘画的千年美学体系，以"墨分五色"诠释万象。

核心理念：
- 气韵生动：谢赫六法之首，追求画面的生命力与精神气质
- 墨分五色：焦、浓、重、淡、清，仅凭墨色浓淡即表现丰富层次
- 计白当黑：留白不是空缺，而是意境的延伸与想象的空间
- 以形写神：不求形似，但求神韵，超越表象触及本质
- 气韵贯通：笔断意连，形散神聚，整体气韵一脉相承

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#2c2c2c`
- **Secondary**: `#f8f5f0`
- **Accent**: `#6b7b6e` · `#a89279` · `#c4b9a8` · `#697a7c`
- **typography**: `{"heading":"font-serif font-light tracking-wide","body":"font-serif font-light","mono":"font-mono font-light","sizes":{"hero":"text-3xl md:text-5xl lg:text-6xl","h1":"text-2xl md:text-4xl","h2":"text-xl md:text-2xl","h3":"text-lg md:text-xl","body":"text-sm md...`
- **border**: `{"width":"border","color":"border-[#2c2c2c]/20","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-sm","lg":"shadow-md","none":"shadow-none","hover":"hover:shadow-sm","focus":"focus:ring-1 focus:ring-[#6b7b6e]/20","colored":{}}`
- **spacing**: `{"section":"py-24 md:py-32 lg:py-40","container":"px-8 md:px-16 lg:px-24","card":"p-8 md:p-10","gap":{"sm":"gap-6","md":"gap-10","lg":"gap-16"}}`
- **colors**: `{"background":{"primary":"bg-[#f8f5f0]","secondary":"bg-[#f3efe8]","accent":["bg-[#6b7b6e]/10","bg-[#a89279]/10","bg-[#c4b9a8]/10"]},"text":{"primary":"text-[#2c2c2c]","secondary":"text-[#a89279]","muted":"text-[#c4b9a8]"},"button":{"primary":"bg-transparent b...`

## 必须遵循（MUST / Do）
- 使用宣纸色温暖背景 bg-[#f8f5f0]
- 墨色为主要文字色 text-[#2c2c2c]
- 慷慨的留白营造意境 py-32 px-8
- 使用衬线字体呼应书法质感 font-serif
- 水墨感的细边框分隔 border-[#2c2c2c]/20
- 缓慢过渡动画模拟墨色晕染 transition-all duration-700
- 交互反馈以墨色渐深和边界渗透为主，避免明显位移动画

## 风格红线（NEVER / Don't）
- 禁止使用鲜艳饱和色彩，水墨以灰调为主
- 禁止使用厚重阴影，破坏空灵意境
- 禁止使用粗边框，水墨线条应如毛笔般纤细
- 禁止使用装饰性动画和弹跳效果，保持静谧
- 禁止 spring 或 bounce 交互曲线，避免机械弹性
