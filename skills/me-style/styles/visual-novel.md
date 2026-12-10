# Visual Novel（视觉小说风）

- **Slug**: `visual-novel`
- **类型**: visual · **分类**: modern
- **关键词**: 视觉小说、对话框、立绘、选项、游戏UI、交互故事

## 定位与设计哲学
借鉴ADV视觉小说游戏UI的设计风格，半透明对话框面板、角色铭牌徽章、装饰性边角框线、分支选项按钮和存档界面，打造沉浸式交互故事体验。

> A design style inspired by ADV visual novel game UI, featuring semi-transparent dialogue panels, character nameplate badges, ornate corner decorations, branching choice buttons, and save screen interfaces for an immersive interactive storytelling experience.

Visual Novel 风格源于日本ADV（Adventure）视觉小说游戏的UI设计，强调叙事沉浸感和角色互动。

核心理念：
- ADV对话框系统：底部固定半透明暗色面板，承载角色对话文字
- 角色铭牌徽章：对话框上方的彩色小标签，标识说话角色
- 装饰性边角框线：对话面板四角的L形装饰线条，营造精致画框感
- 分支选项按钮：居中排列的毛玻璃按钮，代表故事分支
- 场景氛围渲染：通过天空渐变、剪影、柔光营造时间和情感氛围
- 存档界面设计：带装饰边角的暗色面板，包含输入框和操作按钮

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#4a5568`
- **Secondary**: `#f7fafc`
- **Accent**: `#6366f1` · `#ec4899` · `#10b981` · `#d948bb`
- **typography**: `{"heading":"font-serif font-medium","body":"font-sans leading-relaxed","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-7xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small...`
- **border**: `{"width":"border","color":"border-[#4a5568]/10","radius":"rounded-lg","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-sm","md":"shadow-md","lg":"shadow-lg","none":"shadow-none","hover":"hover:shadow-lg","focus":"focus:shadow-[0_0_12px_#6366f120]","colored":{"indigo":"shadow-[0_0_15px_#6366f115]","pink":"shadow-[0_0_15px_#ec489915]","emerald":"shadow-[0_0_15px_#1...`
- **spacing**: `{"section":"py-12 md:py-20 lg:py-28","container":"px-4 md:px-8 lg:px-12","card":"p-5 md:p-8","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#f7fafc]","secondary":"bg-white/70","accent":["bg-[#6366f1]","bg-[#ec4899]","bg-[#10b981]"]},"text":{"primary":"text-[#4a5568]","secondary":"text-[#6366f1]","muted":"text-[#4a5568]/50"},"button":{"primary":"bg-[#6366f1] text-white...`

## 必须遵循（MUST / Do）
- 使用半透明暗色面板 bg-[#1a202c]/85 作为对话框
- 使用半透明亮色面板 bg-white/70 作为信息卡片
- 所有面板添加毛玻璃效果 backdrop-blur-md
- 使用衬线字体 font-serif 用于叙事/对话文本
- 使用无衬线字体 font-sans 用于UI标签和按钮
- 添加角色铭牌徽章（彩色小标签 inline-block px-3 py-0.5 bg-[color] rounded-sm）
- 对话面板添加L形装饰边角（border-l/t/r/b 组合）
- 使用圆角 rounded-lg 保持柔和界面感

## 风格红线（NEVER / Don't）
- 禁止使用粗重的野蛮主义边框（border-4+）
- 禁止使用霓虹灯 RGB 分离阴影效果
- 禁止使用像素艺术风格或等宽字体用于主内容
- 禁止使用纯黑背景 bg-black
- 禁止使用全大写加宽字距的终端风格文字
