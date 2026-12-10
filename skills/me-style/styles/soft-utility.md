# Soft Utility（柔和工具风）

- **Slug**: `soft-utility`
- **类型**: visual · **分类**: modern
- **关键词**: 工具应用、手机应用、效率、状态色、柔和层级、高频使用

## 定位与设计哲学
面向高频使用的手机工具 App，使用浅色背景、清晰状态色和柔和层级，在效率与亲和力之间取得平衡。

> A soft utility style for frequently used mobile tools, balancing efficiency and warmth with calm surfaces, clear state colors, and friendly hierarchy.

Soft Utility 面向每天都会打开的工具型 App。它保留柔和色彩和圆润触感，但让状态、输入、筛选和确认拥有比装饰更高的权重。

核心原则：
- 先让用户完成任务，再表达风格
- 颜色承担状态，不用颜色替代文字
- 控件有明确的默认、聚焦、完成和错误状态
- 主要动作固定在拇指容易到达的位置
- 信息密度适中，避免空洞的装饰

## 色彩与物理 Token
- **Primary**: `#2d5b63`
- **Secondary**: `#f4f8f6`
- **Accent**: `#a9d8cc` · `#f3c98b` · `#e6b7b0` · `#b8c9ed`
- **typography**: `{"heading":"font-semibold tracking-tight","body":"font-sans","sizes":{"hero":"text-4xl md:text-6xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-3xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"text-xs md:text-sm"}}`
- **border**: `{"width":"border","color":"border-[#2d5b63]","radius":"rounded-lg","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-sm","md":"shadow-md","lg":"shadow-lg","none":"shadow-none","hover":"hover:shadow-md","focus":"focus:shadow-md"}`
- **spacing**: `{"section":"py-10 md:py-20","container":"px-4 md:px-8","card":"p-5 md:p-6","gap":{"sm":"gap-2 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-8"}}`
- **colors**: `{"background":{"primary":"bg-[#f4f8f6]","secondary":"bg-[#2d5b63]","accent":["bg-[#a9d8cc]","bg-[#f3c98b]","bg-[#e6b7b0]","bg-[#b8c9ed]"]},"text":{"primary":"text-[#2d5b63]","secondary":"text-[#a9d8cc]","muted":"text-zinc-500"},"button":{"primary":"bg-[#2d5b63...`

## 必须遵循（MUST / Do）
- 使用深青色作为主行动色，保证按钮和正文可读
- 用薄荷、杏色、蓝色区分状态和模块，而不是装饰性铺色
- 在移动端采用底部操作栏和清晰的返回路径
- 所有输入控件提供 focus、error、success 和 disabled 状态
- 使用 rounded-xl 到 rounded-2xl，保持密度而不过度可爱
- 为常用操作提供一键完成和可撤销反馈

## 风格红线（NEVER / Don't）
- 不要用低对比度文字承载关键任务信息
- 不要为了柔和而移除边界、分隔和状态反馈
- 不要把工具型页面做成纯展示卡片墙
- 不要使用过度弹跳或影响效率的动画
- 不要让主操作在不同页面随意改变位置
