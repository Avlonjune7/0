# Blueprint（工程蓝图）

- **Slug**: `blueprint`
- **类型**: visual · **分类**: minimal
- **关键词**: 蓝图、工程、技术、图纸、网格、标注、坐标

## 定位与设计哲学
工程蓝图与技术图纸风格，蓝底白线、网格坐标、标注线和尺寸标记。适合建筑、工程、科技和教育领域。

> Engineering blueprint and technical drawing style with white lines on blue, grid coordinates, annotation lines, and dimension markers. Ideal for architecture, engineering, tech, and education.

Blueprint（工程蓝图）的设计灵感来自传统的氰版蓝图印刷工艺和现代工程制图。蓝色底色上的白色线条是其最具标志性的视觉特征，网格系统、标注线和尺寸标记赋予界面精确、专业、可信赖的气质。

核心理念：
- 蓝底白线：经典蓝图配色，深蓝背景上的白色线条和文字
- 网格系统：背景网格暗示精确的坐标系统和度量单位
- 标注语言：使用标注线、尺寸标记和坐标标记作为装饰与导航元素
- 技术字体：等宽字体强化工程制图的精确感

蓝图风格天然传递出"精心规划"和"专业可靠"的信息。它适合任何需要展现技术深度和工程思维的场景。UI 元素应该看起来像是在图纸上绘制的——按钮如同图例按钮，卡片如同图纸上的局部放大框，输入框如同标注栏。

适合场景：建筑设计事务所、工程咨询公司、科技产品发布页、教育机构、技术文档网站。

## 色彩与物理 Token
- **Primary**: `#ffffff`
- **Secondary**: `#1e3a5f`
- **Accent**: `#4a90d9` · `#ff6b35` · `#a0c4e8` · `#b071e4`
- **typography**: `{"heading":"font-mono tracking-wider uppercase","body":"font-mono","mono":"font-mono","sizes":{"hero":"text-3xl md:text-5xl lg:text-7xl","h1":"text-2xl md:text-4xl","h2":"text-xl md:text-3xl","h3":"text-lg md:text-xl","body":"text-sm md:text-base","small":"tex...`
- **border**: `{"width":"border","color":"border-white/30","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-none","lg":"shadow-[0_2px_10px_rgba(0,0,0,0.3)]","none":"shadow-none","hover":"hover:bg-white/5","focus":"focus:border-[#4a90d9]","colored":{"orange":"shadow-[0_0_0_1px_rgba(255,107,53,0.4)]","blue":"shadow-[0_0_0_1px_rgba(74,1...`
- **spacing**: `{"section":"py-16 md:py-24","container":"px-4 md:px-8","card":"p-6","gap":{"sm":"gap-4","md":"gap-6","lg":"gap-8"}}`
- **colors**: `{"background":{"primary":"bg-[#1e3a5f]","secondary":"bg-[#1e3a5f]/60","accent":["bg-white","bg-[#4a90d9]","bg-[#ff6b35]"]},"text":{"primary":"text-white","secondary":"text-[#a0c4e8]","muted":"text-white/40"},"button":{"primary":"bg-transparent text-white borde...`

## 必须遵循（MUST / Do）
- 背景使用蓝图蓝 bg-[#1e3a5f] 搭配网格线背景效果
- 文字和线条使用白色 text-white 或浅蓝色 text-[#a0c4e8]
- 使用等宽字体 font-mono 增强技术制图感
- 边框使用白色/浅蓝色细线 border border-white/30
- 标注元素使用橙色 text-[#ff6b35] 作为高亮标记
- 卡片使用半透明背景 bg-[#1e3a5f]/60 backdrop-blur-sm
- 添加网格背景 bg-[linear-gradient(rgba(255,255,255,0.05)_1px,transparent_1px),linear-gradient(90deg,rgba(255,255,255,0.05)_1px,transparent_1px)]
- 使用虚线元素 border-dashed 模拟辅助线

## 风格红线（NEVER / Don't）
- 禁止使用暖色调背景
- 禁止使用圆润、柔和的设计元素
- 禁止使用渐变色填充（线条和填充应为纯色）
- 禁止使用发光效果或霓虹阴影
- 禁止使用衬线字体或手写体
- 禁止使用大面积的彩色色块
- 禁止使用圆角过大的元素 rounded-2xl rounded-3xl
