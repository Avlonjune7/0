# Fresh Market（鲜活市集）

- **Slug**: `fresh-market`
- **类型**: visual · **分类**: modern
- **关键词**: 生鲜、食品、有机、电商、暖色、自然

## 定位与设计哲学
面向食品生鲜与有机品牌的电商风格，暖色调圆润卡片搭配自然纹理，传递新鲜与信任。

> E-commerce style for food, grocery, and organic brands. Warm tones with rounded cards and natural textures convey freshness and trust.

Fresh Market 的灵感来源于农贸集市和有机食品店。

核心理念：
- 自然温暖：暖色调底色让人联想到阳光和丰收
- 圆润友好：大圆角和柔和阴影传递亲和力
- 新鲜感知：绿色代表新鲜，橙色代表活力，棕色代表大地
- 手工质感：微妙的纹理暗示天然与手工制作的品质

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#fef9f0`
- **Secondary**: `#2d5016`
- **Accent**: `#e8722a` · `#f5c542` · `#8b4513` · `#d4e4bc`
- **typography**: `{"heading":"font-bold","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-4xl md:text-5xl lg:text-6xl","h1":"text-3xl md:text-4xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"text-xs"}}`
- **border**: `{"width":"border","color":"border-[#d4e4bc]","radius":"rounded-2xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-sm","md":"shadow-md","lg":"shadow-lg","none":"shadow-none","hover":"shadow-md","focus":"ring-2 ring-[#2d5016]/20","colored":{}}`
- **spacing**: `{"section":"py-12 md:py-20","container":"px-4 md:px-8","card":"p-4 md:p-6","gap":{"sm":"gap-3","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#fef9f0]","secondary":"bg-white","accent":["bg-[#e8722a]","bg-[#f5c542]","bg-[#2d5016]"]},"text":{"primary":"text-[#2d5016]","secondary":"text-[#8b4513]","muted":"text-[#8b7355]"},"button":{"primary":"bg-[#e8722a] text-white","sec...`

## 必须遵循（MUST / Do）
- 使用暖奶油底色 bg-[#fef9f0]
- 主按钮使用南瓜橙 bg-[#e8722a] text-white rounded-full
- 产品卡片使用大圆角 rounded-2xl shadow-sm
- 类目标签使用圆药丸形 rounded-full bg-[#d4e4bc] text-[#2d5016]
- 标题适度圆润：font-bold text-[#2d5016]
- 使用绿色 text-[#2d5016] 传达新鲜和有机
- 价格标签使用背景色块 bg-[#f5c542] text-[#8b4513] rounded-lg px-2
- 图片使用 rounded-xl overflow-hidden 柔化边缘

## 风格红线（NEVER / Don't）
- 禁止使用冷色调背景（蓝灰等破坏暖色基调）
- 禁止使用直角 rounded-none（与友好感冲突）
- 禁止使用纯黑文字（用深棕 #8b4513 或深绿 #2d5016 替代）
- 禁止使用工业感字体（无衬线几何体等）
- 禁止使用霓虹色或荧光色
