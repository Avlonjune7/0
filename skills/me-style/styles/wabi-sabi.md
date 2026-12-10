# Wabi-Sabi（侘寂风）

- **Slug**: `wabi-sabi`
- **类型**: visual · **分类**: minimal
- **关键词**: 侘寂、日式、禅、不完美、留白、Ma、纸张、自然、东方

## 定位与设计哲学
日本侘寂美学的数字化呈现，崇尚不完美之美、自然衰老之雅和极致留白之禅，以墨色、茶色和纸张质感传递东方诗意。

> A digital expression of Japanese Wabi-Sabi aesthetics, celebrating the beauty of imperfection, the elegance of natural aging, and the zen of extreme whitespace, conveyed through ink tones, tea hues, and paper textures.

侘寂（Wabi-Sabi）是日本传统美学中最深层的哲学概念。

核心理念：
- 不完美之美：裂纹、磨损、不规则都是岁月赋予的美
- 间（Ma）：留白不是空无，是有意义的空间
- 自然衰变：万物生长、衰老、消逝的过程本身就是美
- 朴素之深：在极致的简约中发现深邃
- 一期一会：此刻即是唯一，不可再现

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#3a3a3a`
- **Secondary**: `#f2ede4`
- **Accent**: `#8a9a7b` · `#b5a78c` · `#8b6f4e` · `#799d91`
- **typography**: `{"heading":"font-serif font-light tracking-wide","body":"font-serif font-light","mono":"font-mono font-light","sizes":{"hero":"text-3xl md:text-5xl lg:text-6xl","h1":"text-2xl md:text-4xl","h2":"text-xl md:text-2xl","h3":"text-lg md:text-xl","body":"text-sm md...`
- **border**: `{"width":"border","color":"border-[#d4cdc5]/30","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-sm","lg":"shadow-md","none":"shadow-none","hover":"hover:shadow-sm","focus":"focus:ring-1 focus:ring-[#8a9a7b]/20","colored":{}}`
- **spacing**: `{"section":"py-24 md:py-32 lg:py-40","container":"px-8 md:px-16 lg:px-24","card":"p-8 md:p-10","gap":{"sm":"gap-6","md":"gap-10","lg":"gap-16"}}`
- **colors**: `{"background":{"primary":"bg-[#f7f3ec]","secondary":"bg-[#f2ede4]","accent":["bg-[#8a9a7b]/10","bg-[#b5a78c]/10","bg-[#8b6f4e]/10"]},"text":{"primary":"text-[#3a3a3a]","secondary":"text-[#8a8278]","muted":"text-[#b5a78c]"},"button":{"primary":"bg-transparent b...`

## 必须遵循（MUST / Do）
- 使用温暖的纸张色背景 bg-[#f7f3ec] bg-[#f2ede4]
- 墨色为主要文字色 text-[#3a3a3a]
- 极大的留白和间距 py-32 px-8
- 使用衬线字体 font-serif
- 极细的分隔线 border-[#d4cdc5]/30
- 缓慢的渐入动画 transition-opacity duration-1000

## 风格红线（NEVER / Don't）
- 禁止使用鲜艳色彩和高饱和度
- 禁止使用厚重阴影和粗边框
- 禁止密集排列元素
- 禁止使用装饰性动画和弹跳效果
