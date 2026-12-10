# Risograph（Risograph 印刷风）

- **Slug**: `risograph`
- **类型**: visual · **分类**: expressive
- **关键词**: Risograph、孔版印刷、专色、叠印、半色调、网点

## 定位与设计哲学
Risograph 印刷机的独特美学，2-3色套印效果、半调网点、套印错位和有限色彩，呈现独特的印刷质感和手工批量感。

> The distinctive aesthetics of Risograph printing -- 2-3 color overprint effects, halftone dots, registration misalignment, and limited palette, presenting a unique print texture and handmade batch feel.

Risograph 是一种源于日本的快速印刷技术，因其独特的视觉效果而被艺术家和设计师广泛采用。

核心理念：
- 有限色彩：通常只使用2-3种墨色叠加
- 套印错位：颜色层之间故意的微妙偏移
- 半调网点：可见的网点纹理和颗粒感
- 印刷美学：拥抱印刷的不完美和独特性

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#ff6b9d`
- **Secondary**: `#2563eb`
- **Accent**: `#ff8a00` · `#22c55e` · `#48c200` · `#a38bff`
- **typography**: `{"heading":"font-mono font-bold uppercase tracking-wider","body":"font-mono","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-4xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base",...`
- **border**: `{"width":"border-2","color":"border-[#1a1a1a]","radius":"rounded-sm","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[2px_2px_0px_#ff6b9d]","md":"shadow-[3px_3px_0px_#ff6b9d]","lg":"shadow-[4px_4px_0px_#ff6b9d]","none":"shadow-none","hover":"hover:shadow-[6px_6px_0px_#ff6b9d]","focus":"focus:shadow-[2px_2px_0px_#ff6b9d]","colored":{"pink":"shadow-[4px_4px_0px_#...`
- **spacing**: `{"section":"py-12 md:py-20 lg:py-28","container":"px-4 md:px-8 lg:px-12","card":"p-5 md:p-8","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#fffbf0]","secondary":"bg-[#f5f0e6]","accent":["bg-[#ff6b9d]","bg-[#2563eb]","bg-[#ff8a00]","bg-[#22c55e]"]},"text":{"primary":"text-[#1a1a1a]","secondary":"text-[#2563eb]","muted":"text-[#1a1a1a]/60"},"button":{"primary":"bg-[#ff...`

## 必须遵循（MUST / Do）
- 限制使用2-3种主色调
- 添加套印错位效果（offset shadow）
- 使用粗体等宽或无衬线字体
- 保持扁平色块无渐变
- 添加颗粒/网点纹理感
- 使用米白/奶白色纸张背景
- Misregistration Offset: hover must use dual-direction shadows simulating two Riso ink plates out of register: `hover:shadow-[6px_6px_0_#2563eb,-4px_-4px_0_#ff8a00]` — one shadow goes bottom-right (blue plate), the other top-left (orange plate)
- Instant Print: all transitions use `duration-100 ease-linear` — mechanical printing press speed, not organic motion
- Overprint Illusion: active state switches background to the secondary ink color `active:bg-[#2563eb]`, simulating two Riso ink layers fully overlapping at the press point
- Registration Shift: green corner element uses `translate-x-2 -translate-y-2` at rest and `group-hover:translate-x-0 group-hover:translate-y-0` on hover — the registration mark locks into place as the press completes its cycle

## 风格红线（NEVER / Don't）
- 禁止使用复杂的渐变效果
- 禁止使用太多颜色（最多3-4种）
- 禁止使用写实阴影或光照效果
- 禁止使用圆滑的圆角设计
- 禁止使用单方向阴影（Riso 总是两个墨版，阴影必须双向）
- 禁止使用 `ease-in-out` 或 `ease`（印刷机是机械的，必须 `ease-linear`）
- 禁止在阴影中使用 blur（所有偏移必须是零模糊的硬边）
- 禁止用 opacity 过渡实现 hover 颜色变化（必须是印刷机瞬间切换）
