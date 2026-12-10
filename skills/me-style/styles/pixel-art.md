# Pixel Art（像素艺术风）

- **Slug**: `pixel-art`
- **类型**: visual · **分类**: retro
- **关键词**: 像素、8-bit、复古、游戏、怀旧、独立、retro

## 定位与设计哲学
复古 8-bit 像素游戏风格，无圆角、像素化边框、硬边阴影和鲜明的 8-bit 配色，适合游戏、复古应用和独立开发者项目。

> A retro 8-bit pixel game style with no border radii, pixelated borders, hard-edge shadows, and vivid 8-bit color palettes, ideal for games, retro apps, and indie developer projects.

Pixel Art 是一种源于早期电子游戏的复古设计风格，通过像素化的视觉元素、硬边阴影和鲜明的 8-bit 配色，唤起对经典游戏的怀旧情感。

核心理念：
- 像素感：所有元素都呈现像素化的锐利边缘
- 硬边阴影：使用纯色偏移阴影模拟像素效果
- 8-bit 配色：使用经典游戏机的调色板
- 怀旧情感：唤起对经典游戏的美好回忆

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#1a1c2c`
- **Secondary**: `#f4f4f4`
- **Accent**: `#ff004d` · `#00e436` · `#29adff` · `#ffec27`
- **typography**: `{"heading":"font-bold uppercase tracking-wider text-[#1a1c2c]","body":"text-[#1a1c2c]","mono":"font-mono text-[#1a1c2c]","sizes":{"hero":"text-3xl md:text-5xl","h1":"text-2xl md:text-4xl","h2":"text-xl md:text-2xl","h3":"text-lg md:text-xl","body":"text-base",...`
- **border**: `{"width":"border-4","color":"border-[#1a1c2c]","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[2px_2px_0_#1a1c2c]","md":"shadow-[4px_4px_0_#1a1c2c]","lg":"shadow-[6px_6px_0_#1a1c2c]","none":"shadow-none","hover":"hover:shadow-[2px_2px_0_#1a1c2c]","focus":"focus:shadow-[4px_4px_0_#1a1c2c]","colored":{"red":"shadow-[4px_4px_0_#ff004d]","gre...`
- **spacing**: `{"section":"py-12 md:py-20","container":"px-4 md:px-8","card":"p-4 md:p-6","gap":{"sm":"gap-4","md":"gap-6","lg":"gap-8"}}`
- **colors**: `{"background":{"primary":"bg-[#f4f4f4]","secondary":"bg-white","accent":["bg-[#ff004d]","bg-[#00e436]","bg-[#29adff]","bg-[#ffec27]"]},"text":{"primary":"text-[#1a1c2c]","secondary":"text-[#5f574f]","muted":"text-[#8b8680]"},"button":{"primary":"bg-[#ff004d] t...`

## 必须遵循（MUST / Do）
- 使用无圆角 rounded-none
- 使用粗边框 border-4
- 使用硬边阴影 shadow-[4px_4px_0_color]
- 使用 8-bit 调色板配色
- 使用像素字体或等宽字体
- 按钮按下时阴影消失并位移
- Absolute Zero: use `transition-none` throughout — pixel games run on a state machine, all visual state changes are instantaneous hard cuts
- Palette Swap: hover directly replaces the primary palette color with another 8-bit color (e.g., `hover:bg-[#29adff]` replacing red with blue), no gradients or opacity fades
- Pixel Perfect Drop: active state must be `active:translate-x-[4px] active:translate-y-[4px] active:shadow-none` — displacement amount MUST exactly equal the shadow offset size

## 风格红线（NEVER / Don't）
- 禁止使用任何圆角
- 禁止使用渐变
- 禁止使用柔和阴影
- 禁止使用过于复杂的颜色
- 禁止使用细边框
- 禁止使用任何 transition-* 除 transition-none（像素游戏是状态机，不是动画引擎）
- 禁止在 Palette Swap 中使用 opacity 过渡或中间状态（颜色切换必须是硬切）
