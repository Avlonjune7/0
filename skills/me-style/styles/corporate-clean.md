# Corporate Clean（企业简洁风）

- **Slug**: `corporate-clean`
- **类型**: visual · **分类**: minimal
- **关键词**: 企业、专业、简洁、B2B、SaaS、后台、Dashboard

## 定位与设计哲学
专业简洁的企业风格，强调可读性、一致性和信任感。适合B2B SaaS、企业官网、后台管理系统。

> Professional and clean enterprise style emphasizing readability, consistency and trustworthiness. Ideal for B2B SaaS, corporate websites, and admin dashboards.

Corporate Clean 设计风格源于现代企业软件的设计语言，强调专业性、可信度和高效的信息传达。

核心理念：
- 专业可信：通过一致的视觉语言建立信任
- 信息层次：清晰的标题、正文、辅助信息层级
- 功能优先：设计服务于功能，不牺牲可用性
- 响应迅速：流畅的交互和即时的视觉反馈

设计原则：
- 视觉一致性：所有组件必须遵循统一的视觉语言，从色彩到字体到间距保持谐调
- 层次分明：通过颜色深浅、字号大小、留白空间建立清晰的信息层级
- 交互反馈：每个可交互元素都必须有明确的 hover、active、focus 状态反馈
- 响应式适配：设计必须在移动端、平板、桌面端上保持一致的体验
- 无障碍性：确保色彩对比度符合 WCAG 2.1 AA 标准，所有交互元素可键盘访问

## 色彩与物理 Token
- **Primary**: `#1e40af`
- **Secondary**: `#f8fafc`
- **Accent**: `#3b82f6` · `#64748b` · `#10b981` · `#c559f0`
- **typography**: `{"heading":"font-semibold tracking-tight","body":"font-normal","mono":"font-mono","sizes":{"hero":"text-4xl md:text-5xl lg:text-6xl","h1":"text-3xl md:text-4xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"text-...`
- **border**: `{"width":"border","color":"border-gray-200","radius":"rounded-lg","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-sm","md":"shadow","lg":"shadow-md","none":"shadow-none","hover":"shadow-md","focus":"ring-2 ring-blue-500","colored":{}}`
- **spacing**: `{"section":"py-12 md:py-16 lg:py-20","container":"px-4 md:px-6 lg:px-8","card":"p-6","gap":{"sm":"gap-4","md":"gap-6","lg":"gap-8"}}`
- **colors**: `{"background":{"primary":"bg-white","secondary":"bg-slate-50","accent":["bg-blue-600","bg-blue-500"]},"text":{"primary":"text-gray-900","secondary":"text-gray-700","muted":"text-gray-500"},"button":{"primary":"bg-blue-600 text-white hover:bg-blue-700","seconda...`

## 必须遵循（MUST / Do）
- 使用 rounded-lg 或 rounded-xl 作为主要圆角
- 按钮使用 shadow-sm 增加层次感
- 主色使用蓝色系 (blue-600, blue-700) 传达专业感
- 背景使用 bg-slate-50 或 bg-gray-50 的浅色调
- 卡片使用 bg-white shadow-sm border border-gray-200
- 按钮 hover 时轻微上浮 hover:-translate-y-0.5 + 阴影微升 hover:shadow
- 按钮 active 时轻微缩小 active:scale-[0.98] 传达"已按下"的触觉确认
- 焦点状态使用 focus:ring-2 focus:ring-blue-500 focus:ring-offset-2（ring-offset 是 WCAG 合规关键）
- 卡片 hover 时 hover:-translate-y-0.5 hover:shadow-md 给出悬浮感
- 图标容器 hover 时 hover:bg-blue-500 hover:scale-110 + 图标色 group-hover:text-white 产生微交互
- 表格行使用 hover:bg-gray-50 的悬停高亮

## 风格红线（NEVER / Don't）
- 禁止使用过于鲜艳的颜色组合
- 禁止使用 rounded-none 的尖锐边角
- 禁止使用渐变按钮（保持扁平设计）
- 禁止在正文中使用花哨字体
- 禁止元素间距过于紧凑
- 禁止使用超过 duration-200 的动画（企业 UI 要利落，不要飘逸）
- 禁止 focus:ring 缺少 focus:ring-offset-2（ring-offset 让焦点环与元素分离，符合 WCAG）
- 禁止按钮缺少 active:scale-[0.98]（没有按压反馈，按钮像装饰品）
