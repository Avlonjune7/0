# Scandinavian Minimalism（北欧极简风）

- **Slug**: `scandinavian`
- **类型**: visual · **分类**: minimal
- **关键词**: 北欧、斯堪的纳维亚、Hygge、木质、自然、温暖、留白、舒适

## 定位与设计哲学
源自北欧的温暖极简设计，强调自然材质、舒适留白、木质色调和Hygge生活美学，营造宁静温馨的视觉体验。

> Warm minimalist design rooted in Scandinavian tradition, emphasizing natural materials, generous whitespace, wood tones, and Hygge living aesthetics for a serene, cozy visual experience.

北欧极简风（Scandinavian Minimalism）源自丹麦、瑞典、挪威、芬兰等北欧国家的设计传统。

核心理念：
- 少即是多：每个元素都有存在的理由
- 自然连接：使用木材、亚麻等自然材质的色调
- Hygge 精神：营造温馨、舒适、幸福的氛围
- 功能之美：实用性与美感的完美平衡
- 光的崇拜：大量留白模拟北欧的自然光线

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#3d3d3d`
- **Secondary**: `#f5f0eb`
- **Accent**: `#5a7a6b` · `#7ba0b8` · `#c9a88c` · `#607683`
- **typography**: `{"heading":"font-light tracking-wide","body":"font-light","mono":"font-mono font-light","sizes":{"hero":"text-3xl md:text-5xl lg:text-7xl","h1":"text-2xl md:text-4xl","h2":"text-xl md:text-3xl","h3":"text-lg md:text-xl","body":"text-sm md:text-base","small":"t...`
- **border**: `{"width":"border","color":"border-[#d4cdc5]/40","radius":"rounded-sm","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-sm","md":"shadow-md","lg":"shadow-lg","none":"shadow-none","hover":"hover:shadow-md","focus":"focus:ring-2 focus:ring-[#5a7a6b]/30","colored":{"green":"shadow-[0_4px_14px_rgba(90,122,107,0.15)]","blue":"shadow-[0_4px_14px_rgba(123,160,184,0.15)]"...`
- **spacing**: `{"section":"py-20 md:py-28 lg:py-36","container":"px-6 md:px-12 lg:px-20","card":"p-6 md:p-8","gap":{"sm":"gap-4","md":"gap-8","lg":"gap-12"}}`
- **colors**: `{"background":{"primary":"bg-[#f5f0eb]","secondary":"bg-white/60","accent":["bg-[#5a7a6b]/10","bg-[#7ba0b8]/10","bg-[#c9a88c]/10"]},"text":{"primary":"text-[#3d3d3d]","secondary":"text-[#a89279]","muted":"text-[#d4cdc5]"},"button":{"primary":"bg-[#3d3d3d] text...`

## 必须遵循（MUST / Do）
- 使用温暖的灰白色背景 bg-[#f5f0eb]
- 选择自然木质色系 text-[#a89279]
- 大量留白创造呼吸感 py-28 px-6
- 使用细腻的字重 font-extralight font-light
- 极简的边框和分隔 border-[#d4cdc5]/40
- 平滑缓慢的过渡动画 transition-colors duration-500
- 交互以亮度和色温微调为主，模拟羊毛和木材的温润触感
- 悬停提示优先使用边框或背景的细微变化，避免强阴影和明显位移
- 次级文本在 hover 时缓慢提亮，强化排版呼吸感

## 风格红线（NEVER / Don't）
- 禁止使用高饱和度的鲜艳色彩
- 禁止使用粗重的边框和阴影
- 禁止密集排列元素，保持充分留白
- 禁止使用装饰性字体或过大字号
- 禁止弹跳、回弹或快速 scale 动效
- 禁止使用强烈按压反馈（active 仅允许细微明暗变化）
