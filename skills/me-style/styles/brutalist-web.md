# Brutalist Web（网页粗野主义）

- **Slug**: `brutalist-web`
- **类型**: visual · **分类**: minimal
- **关键词**: 粗野主义、原始、低保真、系统字体、90年代、反设计、内容优先

## 定位与设计哲学
回归90年代早期互联网的原始HTML美学，系统字体、蓝色下划线链接、纯白背景、无装饰，内容优先于形式。

> A return to the raw HTML aesthetics of the early 90s internet, with system fonts, blue underlined links, pure white backgrounds, and zero decoration -- content over form.

Brutalist Web embraces the raw aesthetics of the early 1990s internet. Content is king; decoration is irrelevant.

Core principles:
- Content over decoration - every element serves an informational purpose
- System fonts and monospace stacks - no custom web fonts needed
- Unstyled HTML feel - as if CSS barely exists
- Intentional lo-fi appearance - the roughness is the design
- Blue underlined links, purple visited links - classic browser defaults
- Times New Roman or Georgia for headings, system sans-serif or monospace for body
- Pure white backgrounds with black text - maximum readability
- Thin 1px borders only - no thick borders, no decorative frames
- Minimal or zero padding - content touches edges
- No visual hierarchy tricks - the document structure IS the hierarchy

## 色彩与物理 Token
- **Primary**: `#000000`
- **Secondary**: `#ffffff`
- **Accent**: `#0000ff` · `#ff0000` · `#008000` · `#d60099`
- **typography**: `{"heading":"font-serif font-bold","body":"font-mono text-sm","mono":"font-mono","sizes":{"hero":"text-3xl md:text-5xl","h1":"text-2xl md:text-4xl","h2":"text-xl md:text-2xl","h3":"text-lg md:text-xl","body":"text-sm md:text-base","small":"text-xs md:text-sm"}}`
- **border**: `{"width":"border","color":"border-black","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-none","lg":"shadow-none","none":"shadow-none","hover":"shadow-none","focus":"shadow-none","colored":{}}`
- **spacing**: `{"section":"py-6 md:py-8","container":"px-4","card":"p-4","gap":{"sm":"gap-2","md":"gap-3","lg":"gap-4"}}`
- **colors**: `{"background":{"primary":"bg-white","secondary":"bg-white","accent":["bg-white"]},"text":{"primary":"text-black","secondary":"text-black","muted":"text-black"},"button":{"primary":"bg-white text-black","secondary":"bg-white text-black","danger":"bg-white text-...`

## 必须遵循（MUST / Do）
- Use pure white (#ffffff) backgrounds for all sections
- Use system font stacks: font-mono or system-ui, sans-serif for body text
- Use Times New Roman or Georgia (font-serif) for headings
- Use blue (#0000ff) underlined links as the primary interactive element
- Use thin 1px solid borders for structural separation
- Use no border-radius anywhere (border-radius: 0 or rounded-none)
- Keep layout linear and document-like - single column preferred
- Use minimal spacing - tight margins and padding
- Let HTML structure define visual hierarchy (h1 > h2 > h3 > p)
- Use plain black (#000000) text on white background
- 按钮使用 transition-none 确保零延迟状态切换
- 输入框聚焦时用 focus:bg-[#ffffcc] 黄色高亮，模拟90年代浏览器选中感

## 风格红线（NEVER / Don't）
- Don't use rounded corners of any kind
- Don't use box shadows or text shadows
- Don't use gradients or background images
- Don't use CSS animations or transitions of any kind (transition-none is the rule)
- Don't use hover effects beyond underline or color changes
- Don't use custom web fonts or icon fonts
- Don't use background colors other than white
- Don't use large padding or excessive whitespace
- Don't use card-based layouts with visual embellishment
- Don't use focus:ring — use focus:outline-dotted instead
