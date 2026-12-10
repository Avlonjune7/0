# Material Design（材料设计）

- **Slug**: `material-design`
- **类型**: visual · **分类**: modern
- **关键词**: Material、Google、层次、动效、海拔、涟漪、卡片

## 定位与设计哲学
Google 推出的设计系统，基于纸张和墨水的隐喻，强调层次、动效、大胆色彩和响应式交互，是现代移动端设计的标准。

> Google's design system based on the metaphor of paper and ink, emphasizing hierarchy, motion, bold colors, and responsive interactions -- the standard for modern mobile design.

Material Design（材料设计）是 Google 在 2014 年推出的设计语言，将数字界面比作有物理属性的纸张和墨水。

核心理念：
- 材料隐喻：界面如同有厚度的纸张，可堆叠、移动
- 海拔系统：通过阴影表达层次关系
- 大胆色彩：鲜明的主色和强调色
- 有意义的动效：动画传达空间关系和反馈

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#6200ee`
- **Secondary**: `#03dac6`
- **Accent**: `#ff0266` · `#ffde03` · `#00c853` · `#c12700`
- **typography**: `{"heading":"font-sans font-medium tracking-tight","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-7xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":...`
- **border**: `{"width":"border","color":"border-[#e0e0e0]","radius":"rounded-md","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_1px_3px_rgba(0,0,0,0.12),0_1px_2px_rgba(0,0,0,0.14)]","md":"shadow-[0_3px_6px_rgba(0,0,0,0.15),0_2px_4px_rgba(0,0,0,0.12)]","lg":"shadow-[0_10px_20px_rgba(0,0,0,0.15),0_3px_6px_rgba(0,0,0,0.1)]","none":"shadow-none","hover":"hover:shadow-[0_14...`
- **spacing**: `{"section":"py-10 md:py-16 lg:py-24","container":"px-4 md:px-6 lg:px-8","card":"p-4 md:p-6","gap":{"sm":"gap-2 md:gap-3","md":"gap-3 md:gap-4","lg":"gap-4 md:gap-6"}}`
- **colors**: `{"background":{"primary":"bg-white","secondary":"bg-[#f5f5f5]","accent":["bg-[#6200ee]","bg-[#03dac6]","bg-[#018786]","bg-[#bb86fc]"]},"text":{"primary":"text-[#212121]","secondary":"text-[#757575]","muted":"text-[#9e9e9e]"},"button":{"primary":"bg-[#6200ee] t...`

## 必须遵循（MUST / Do）
- 使用海拔阴影系统表达层次
- 应用涟漪效果作为点击反馈
- 使用大胆鲜明的色彩
- 保持 8dp 的间距网格
- 使用 Roboto 字体
- 添加有意义的微动效
- 精确双层海拔阴影：hover 时从 dp2 升至 dp8，shadow-[0_1px_3px_rgba(0,0,0,0.12),0_1px_2px_rgba(0,0,0,0.24)] → shadow-[0_14px_28px_rgba(0,0,0,0.25),0_10px_10px_rgba(0,0,0,0.22)]（Elevation Physics）
- 使用 Material 标准缓动曲线 ease-[cubic-bezier(0.4,0,0.2,1)] duration-[250ms]（Deceleration Curve）
- 按钮 active:scale-[0.98]（Pseudo-Ripple，手指下压的涟漪前奏）
- 卡片 hover:-translate-y-1 配合海拔阴影升级（Z 轴物理抬升感）

## 风格红线（NEVER / Don't）
- 禁止使用不一致的阴影深度
- 禁止使用过于柔和的配色
- 禁止省略交互反馈
- 禁止打破 8dp 网格系统
- 禁止按钮缺少 active:scale-[0.98]（Material Pseudo-Ripple 是触感真实性的核心）
- 禁止使用非 Material 标准缓动曲线（必须使用 cubic-bezier(0.4,0,0.2,1)）
- 禁止卡片 hover 时阴影不变深（海拔变化是 Material 物理规则，不可省略）
