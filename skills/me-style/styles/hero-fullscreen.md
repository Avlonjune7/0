# Fullscreen Hero（全屏英雄区布局）

- **Slug**: `hero-fullscreen`
- **类型**: layout · **分类**: expressive
- **关键词**: 全屏、英雄区、大图、视频、品牌、震撼

## 定位与设计哲学
以全屏大图或视频为背景的英雄区布局，通过震撼的视觉效果抓住注意力，适合品牌展示、产品发布、活动宣传。

> A hero section layout with fullscreen images or video backgrounds that captures attention through stunning visuals, ideal for brand showcases, product launches, and event promotions.

Fullscreen Hero（全屏英雄区布局）是一种以视觉冲击力为核心的布局方式，用全屏图片或视频创造沉浸式第一印象。

核心理念：
- 第一印象：用震撼视觉立即抓住访客
- 品牌表达：通过图像传达品牌调性
- 聚焦核心：突出最重要的信息和行动
- 情感连接：通过视觉建立情感共鸣

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#ffffff`
- **Secondary**: `#000000`
- **Accent**: `#ff6b6b` · `#4ecdc4` · `#ffe66d` · `#6c5ce7`
- **typography**: `{"heading":"font-bold leading-tight","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-5xl md:text-7xl lg:text-8xl","h1":"text-4xl md:text-6xl","h2":"text-3xl md:text-5xl","h3":"text-2xl md:text-3xl","body":"text-lg md:text-xl lg:text-2xl","small":"t...`
- **border**: `{"width":"border-2","color":"border-white","radius":"rounded-full","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-none","lg":"shadow-none","none":"shadow-none","hover":"shadow-none","focus":"focus:ring-2 focus:ring-white/50","colored":{}}`
- **spacing**: `{"section":"py-0","container":"px-4 md:px-6 lg:px-8","card":"p-8 md:p-10","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-black","secondary":"bg-black/50","accent":["bg-[#ff6b6b]","bg-[#4ecdc4]","bg-[#ffe66d]","bg-[#6c5ce7]"]},"text":{"primary":"text-white","secondary":"text-white/80","muted":"text-white/60"},"button":{"primary":"bg-white text-black",...`

## 必须遵循（MUST / Do）
- 使用 h-screen 或 min-h-screen 确保全屏
- 图片使用 object-cover 保持比例填充
- 添加渐变或半透明遮罩保证文字可读
- 内容绝对定位或 flex 居中
- 提供滚动提示引导用户往下看
- 视频背景静音自动播放
- 提供降级方案（图片替代视频）
- 主 CTA 按钮 hover:-translate-y-1 + hover:shadow-[0_8px_28px_rgba(0,0,0,0.5)]（重力浮起感）
- 特性卡片使用 group 类 + hover:-translate-y-2 + hover:shadow-[0_16px_40px_rgba(0,0,0,0.5)]
- 图标容器 group-hover:scale-110 微交互
- 所有按钮 active:scale-[0.98] active:translate-y-0 + focus:ring-2 focus:ring-white/80 focus:ring-offset-2

## 风格红线（NEVER / Don't）
- 禁止文字直接放在复杂背景上无遮罩
- 禁止使用低质量或拉伸的图片
- 禁止忽略移动端的适配
- 禁止内容占据全部空间无留白
- 禁止视频有声音自动播放
- 禁止按钮缺少 active:scale-[0.98]（全屏背景下按钮无触觉确认感极差）
- 禁止卡片无 group 类（图标 group-hover:scale-110 微交互依赖 group）
