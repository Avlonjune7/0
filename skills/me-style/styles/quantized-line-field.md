# Quantized Line Field（量化线场）

- **Slug**: `quantized-line-field`
- **类型**: visual · **分类**: expressive
- **关键词**: 竖线、亮度场、量化、竹节线条、品牌卡片、扫描框、Canvas 2D

## 定位与设计哲学
把图形的明暗转换成四档竖线，用轻柔流动、弹簧位移和网格检测框，让品牌标志成为可探索的交互视觉。

> Translate a mark's luminance into four weights of vertical lines, with slow drift, spring displacement, and grid-aligned scan overlays.

把图形拆成光，再用四档竖线重新组合。细线铺满背景，粗线构成标志；噪声缓慢向下流动，指针让局部线段散开，再弹回原位。

把动感留给图形，文字和操作保持安静。浅灰、钴蓝、近黑三张卡片共享网格与比例，分别用黑、浅蓝、红色线条表达身份。衬线大标题和清晰的无衬线正文，配合等宽坐标注释，让编辑感与计算感共存。

检测框来自亮度窗口的排序，只是视觉交互。完整提示词包含实际路径、采样网格、线宽阈值和验收条件，使访客可以生成自己的单文件版本。

## 色彩与物理 Token
- **Primary**: `#202220`
- **Secondary**: `#fafaf8`
- **Accent**: `#2152e7` · `#c2dcff` · `#ec353e` · `#267dff`
- **typography**: `{"heading":"font-semibold tracking-tight","body":"font-sans","sizes":{"hero":"text-5xl md:text-7xl","h1":"text-4xl md:text-6xl","h2":"text-3xl md:text-4xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small":"text-xs md:text-sm"}}`
- **border**: `{"width":"border","color":"border-[#d9dbd5]","radius":"rounded-md","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-sm","md":"shadow-md","lg":"shadow-lg","none":"shadow-none","hover":"hover:shadow-sm","focus":"focus:ring-2 focus:ring-[#267dff]/30"}`
- **spacing**: `{"section":"py-12 md:py-24","container":"px-4 md:px-8","card":"p-5 md:p-6","gap":{"sm":"gap-2 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-8"}}`
- **colors**: `{"background":{"primary":"bg-[#fafaf8]","secondary":"bg-[#202220]","accent":["bg-[#2152e7]","bg-[#c2dcff]","bg-[#ec353e]","bg-[#267dff]"]},"text":{"primary":"text-[#202220]","secondary":"text-[#267dff]","muted":"text-[#6b7068]"},"button":{"primary":"bg-[#20222...`

## 必须遵循（MUST / Do）
- 以 bg-[#fafaf8] 纸面和 bg-[#eeeeeb]、bg-[#2152e7]、bg-[#111212] 卡片承载线场
- 主标题使用 font-serif，界面文字使用 font-sans，坐标使用 font-mono
- 卡片使用 rounded-[17px]、清晰留白和统一比例
- 初始化时每个路径只采样一次，保存 60×60 亮度表
- 用 60 列、30 段和四档线宽重建标志，保留分节感
- 从当前带噪声和形变的线场重新检测亮区，蓝框稳定跟随并更新网格坐标
- 指针脉冲驱动弹簧，静止后回到原位，遵守减少动态效果偏好
- 交付含完整路径的提示词，并提供离线 HTML 参考

## 风格红线（NEVER / Don't）
- 禁止用 Logo 图片或 SVG 元素替代展示中的竖线标志
- 禁止每帧读取像素或在尺寸变化时重新采样路径
- 禁止用 blur、backdrop-blur 或 shadow-lg 掩盖线条结构
- 禁止将扫描框描述为真实 AI 识别结果
- 禁止给每段线条使用连续线宽，必须保留四档分节
- 禁止省略键盘聚焦、触控和暂停动效的行为
