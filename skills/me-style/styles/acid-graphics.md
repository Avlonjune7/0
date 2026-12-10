# Acid Graphics（酸性平面设计）

- **Slug**: `acid-graphics`
- **类型**: visual · **分类**: expressive
- **关键词**: 酸性、迷幻、荧光、扭曲、液态、锐舞

## 定位与设计哲学
高饱和度荧光色彩、扭曲字体、液态流动形态和迷幻视觉。源于锐舞文化和地下俱乐部美学，以强烈的视觉冲击力呈现反叛与实验精神。

> High-saturation fluorescent colors, distorted typography, liquid flowing forms, and psychedelic visuals. Rooted in rave culture and underground club aesthetics, presenting rebellion and experimentation through intense visual impact.

Acid Graphics 源于90年代锐舞文化和地下俱乐部场景，融合了赛博朋克、迷幻艺术和实验排版。

核心理念：
- 荧光色彩：使用高饱和度的荧光绿、酸性黄、电紫和赛博粉
- 暗色基底：深黑背景让荧光色彩更加刺眼和突出
- 扭曲变形：字体和形态的液态扭曲感，倾斜的卡片和元素
- 视觉噪声：扫描线叠加、Op-Art 棋盘格、3D 线框网格
- 多层叠加：文字和色彩的多层偏移堆叠，制造视觉干扰

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#39ff14`
- **Secondary**: `#0a0a0a`
- **Accent**: `#e6ff00` · `#a020f0` · `#ff6ec7` · `#00ffff`
- **typography**: `{"heading":"font-mono font-black uppercase tracking-widest","body":"font-mono","mono":"font-mono","sizes":{"hero":"text-5xl md:text-7xl lg:text-9xl","h1":"text-4xl md:text-6xl","h2":"text-3xl md:text-5xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base...`
- **border**: `{"width":"border-2","color":"border-[#39ff14]","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[2px_2px_0px_#a020f0]","md":"shadow-[4px_4px_0px_#a020f0]","lg":"shadow-[6px_6px_0px_#a020f0]","none":"shadow-none","hover":"hover:shadow-[8px_8px_0px_#a020f0]","focus":"focus:shadow-[3px_3px_0px_#ff6ec7]","colored":{"green":"shadow-[4px_4px_0px_...`
- **spacing**: `{"section":"py-12 md:py-20 lg:py-28","container":"px-4 md:px-8 lg:px-12","card":"p-5 md:p-8","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#0a0a0a]","secondary":"bg-[#111111]","accent":["bg-[#39ff14]","bg-[#e6ff00]","bg-[#a020f0]","bg-[#ff6ec7]","bg-[#00ffff]"]},"text":{"primary":"text-[#39ff14]","secondary":"text-[#a020f0]","muted":"text-[#39ff14]/40"},"button":{"pr...`

## 必须遵循（MUST / Do）
- 使用纯黑 #0a0a0a 作为主背景
- 使用荧光色系（绿 #39ff14、黄 #e6ff00、紫 #a020f0、粉 #ff6ec7）
- 使用等宽字体 font-mono
- 保持直角边缘（rounded-none）
- 使用硬边偏移阴影（shadow-[Npx_Npx_0px_color]）
- 文字全部大写 uppercase tracking-widest
- 添加扫描线叠加效果
- 使用 skew/rotate 创造扭曲感
- 使用极短或无过渡的生硬动画（duration-75 或 duration-0）
- 悬停时加入故障感反馈（如 hover:-skew-x-6、瞬时反差变化）

## 风格红线（NEVER / Don't）
- 禁止使用柔和的粉彩色或低饱和度色
- 禁止使用圆角（rounded-md 及以上）
- 禁止使用衬线字体
- 禁止使用白色或浅色背景
- 禁止使用渐变（所有颜色必须是纯平面荧光色）
- 禁止使用平滑抛光感动效（ease-in-out、缓慢微交互）
