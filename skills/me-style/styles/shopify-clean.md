# Shopify Clean（清爽电商）

- **Slug**: `shopify-clean`
- **类型**: visual · **分类**: modern
- **关键词**: 电商、独立站、产品展示、购物车、DTC、Shopify

## 定位与设计哲学
面向独立电商站的干净现代风格，以产品为核心，清晰的价格层级和流畅的购物转化路径。

> A clean, modern aesthetic built for independent storefronts. Product-first layouts with clear pricing hierarchy and smooth conversion paths.

Shopify Clean 是一种以转化为导向的电商设计语言。

核心理念：
- 产品优先：所有设计决策围绕产品展示和购买转化
- 信任感建设：通过一致的间距、清晰的层级和专业排版建立可信度
- 摩擦最小化：按钮明确、流程简短、信息层次清晰
- 留白即呼吸：给产品图片足够空间，不拥挤不杂乱

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#ffffff`
- **Secondary**: `#f7f7f8`
- **Accent**: `#008060` · `#1a1a1a` · `#e3e3e3` · `#ffd700`
- **typography**: `{"heading":"font-semibold tracking-tight","body":"font-normal","mono":"font-mono","sizes":{"hero":"text-4xl md:text-5xl lg:text-6xl","h1":"text-3xl md:text-4xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"text-...`
- **border**: `{"width":"border","color":"border-[#e3e3e3]","radius":"rounded-lg","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-sm","md":"shadow-md","lg":"shadow-lg","none":"shadow-none","hover":"shadow-md","focus":"ring-2 ring-[#008060]/20","colored":{}}`
- **spacing**: `{"section":"py-12 md:py-16 lg:py-20","container":"px-4 md:px-6 lg:px-8","card":"p-4","gap":{"sm":"gap-4","md":"gap-6","lg":"gap-8"}}`
- **colors**: `{"background":{"primary":"bg-white","secondary":"bg-[#f7f7f8]","accent":["bg-[#008060]","bg-[#1a1a1a]"]},"text":{"primary":"text-[#1a1a1a]","secondary":"text-[#6b7280]","muted":"text-[#9ca3af]"},"button":{"primary":"bg-[#008060] text-white hover:bg-[#006e52]",...`

## 必须遵循（MUST / Do）
- 使用纯白背景 bg-white 或极浅灰 bg-[#f7f7f8] 作为底色
- 主按钮使用品牌绿 bg-[#008060] text-white rounded-lg
- 产品卡片使用 border border-[#e3e3e3] hover:shadow-md 过渡
- 价格使用 text-lg font-semibold text-[#1a1a1a] 加粗突出
- 划线价使用 line-through text-muted text-sm
- 图片容器统一 aspect-square 或 aspect-[3/4] 保持网格整齐
- 信任标识（免运费、退换保障）使用小图标 + text-xs 组合
- CTA 按钮始终 full-width 在移动端

## 风格红线（NEVER / Don't）
- 禁止使用深色背景作为主色调（影响产品图真实色彩还原）
- 禁止在产品列表页使用大面积装饰性元素
- 禁止价格信息使用低对比度颜色
- 禁止 CTA 按钮使用低饱和度颜色
- 禁止产品图片使用滤镜或色彩叠加
