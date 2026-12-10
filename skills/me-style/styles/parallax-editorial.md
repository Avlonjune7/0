# Parallax Editorial（视差杂志）

- **Slug**: `parallax-editorial`
- **类型**: layout · **分类**: expressive
- **关键词**: 视差、杂志、编辑排版、景深、滚动、首字下沉

## 定位与设计哲学
有物理纵深的杂志排版。暖纸底色上，前景文字与背景层以不同速率滚动，制造真实的层叠景深；sticky 图文交错、章节编号、首字下沉，把长内容读成一场有节奏的翻页。

> Editorial layout with physical depth. On warm paper, foreground and background scroll at different rates to build parallax; sticky interlock, chapter numbers and drop caps pace long-form like a magazine.

视差杂志的信条：滚动是翻页，深度是版面的第四维。当前景与背景以不同速率移动，平面的网页第一次有了纸张的厚度——读者不是划过屏幕，而是穿过一叠正在错位滑动的版面。

核心理念：
- 深度即层次：背景层慢、前景层快，速差本身就是视觉层级。近的先走、远的滞后，眼睛自然读出主次
- 排版先于视差：视差是舞台不是主角。字体、栏宽、行高必须先立得住——衬线大标题、舒适的正文测度（65-75 字符/行）、清晰的章节结构
- sticky 交错：图像 sticky 钉住，文字在其上继续滚动；或反之。图文咬合像杂志的对开跨页
- 编辑信号：章节编号、首字下沉（drop cap）、悬挂标点、栏间竖线——这些是杂志的语法，不是装饰
- 克制的强调：砖红 #B3401F 只用于首字下沉、章节号、关键引文和链接，正文永远是近黑墨
- 节奏留白：大段留白是呼吸口。视差段落之间必须有安静的纯文字段落，否则晕

设计原则：
- 性能红线：视差只用 transform: translate3d（合成器层），rAF 节流，绝不在 scroll 事件里改 top/margin
- 无障碍红线：prefers-reduced-motion 下所有视差层归零速差、变成普通静态版面，阅读顺序不变
- 景深纪律：一屏最多 3 个视差速率层级，超过就浑浊
- 响应式：移动端大幅削弱或关闭视差（性能 + 眩晕），保留排版与 sticky 结构

## 色彩与物理 Token
- **Primary**: `#1A1712`
- **Secondary**: `#F5F0E6`
- **Accent**: `#B3401F` · `#2E2A22` · `#C9BBA0`
- **typography**: `{"heading":"font-serif text-[#1A1712]","body":"text-[#1A1712]/75 leading-relaxed","mono":"font-mono text-[#1A1712]/55","sizes":{"hero":"text-6xl md:text-8xl","h1":"text-4xl md:text-6xl","h2":"text-3xl md:text-4xl","h3":"text-2xl md:text-3xl","body":"text-base ...`
- **border**: `{"width":"border","color":"border-[#1A1712]/20","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-none","lg":"shadow-[0_24px_60px_rgba(26,23,18,0.12)]","none":"shadow-none","hover":"hover:shadow-[0_30px_70px_rgba(26,23,18,0.16)]","focus":"focus:shadow-none","colored":{}}`
- **spacing**: `{"section":"py-20 md:py-32","container":"px-6 md:px-8","card":"pt-5","gap":{"sm":"gap-4","md":"gap-8","lg":"gap-12"}}`
- **colors**: `{"background":{"primary":"bg-[#F5F0E6]","secondary":"bg-[#EBE3D3]","accent":["bg-[#1A1712]"]},"text":{"primary":"text-[#1A1712]","secondary":"text-[#1A1712]/75","muted":"text-[#1A1712]/50"},"button":{"primary":"bg-[#1A1712] text-[#F5F0E6]","secondary":"bg-tran...`

## 必须遵循（MUST / Do）
- 暖纸底色 #F5F0E6，正文近黑墨 #1A1712，营造印刷纸感
- 衬线展示字体做大标题（如 Fraunces / Playfair），无衬线或同族做正文
- 视差层用 transform: translate3d(0, scrollProgress * rate, 0)，背景 rate 小、前景 rate 大
- sticky 图文交错：position: sticky 钉住图像层，文字在侧栏继续滚动
- 章节以大号衬线编号 + 顶部细横线分隔，建立杂志式结构
- 首字下沉 drop cap：段落首字母 float、放大 3-4 行高、砖红 #B3401F
- 正文测度控制在 65-75 字符/行，行高 1.6-1.75
- 砖红 #B3401F 只用于首字、章节号、引文、链接；其余保持墨黑
- 所有视差用 rAF 节流，写 prefers-reduced-motion 归零降级

## 风格红线（NEVER / Don't）
- 禁止在 scroll 事件里直接改 top / margin / height（触发重排卡顿）——视差只用 transform
- 禁止一屏超过 3 个视差速率层级（景深浑浊）
- 禁止让视差压过可读性：正文永远不做视差主体，测度不超 75 字符
- 禁止移动端保留强视差（性能差 + 眩晕），应削弱或关闭
- 禁止多个强调色，禁止把砖红铺成大面积底色
- 禁止省略 prefers-reduced-motion 降级
- 禁止用冷色/纯白背景（失去暖纸质感）
