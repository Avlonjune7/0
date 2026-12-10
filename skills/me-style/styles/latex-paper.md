# LaTeX Paper（论文排版风）

- **Slug**: `latex-paper`
- **类型**: visual · **分类**: minimal
- **关键词**: 学术、论文、LaTeX、排版、定理环境、编号公式、booktabs、参考文献

## 定位与设计哲学
把 LaTeX 学术论文的排版语言搬到网页：Computer Modern 字感、居中标题与 Abstract、层级编号小节、定理环境、编号公式、booktabs 表格与悬挂缩进参考文献。适合研究主页、课程讲义与学术型作品集。

> The typographic language of LaTeX academic papers, brought to the web: Computer Modern feel, centered title and abstract, hierarchically numbered sections, theorem environments, numbered equations, booktabs tables, and hanging-indent references. Built for research homepages, lecture notes, and scholarly portfolios.

LaTeX Paper（论文排版风）把学术论文的排版系统当作一种视觉语言：一切都有编号，一切都可引用。秩序感本身就是学术可信度的外观。

核心理念：
- 编号即导航：小节 1 / 1.1 / 1.2、公式 (1) (2)、Theorem 1、Figure 1、Table 1、参考文献 [1]——每个元素都有唯一坐标，读者可以精确指认任何位置
- 仪式感即可信度：居中标题、作者行、日期、Abstract 窄块，这套百年不变的开场白让内容自动获得"经过同行评审"的气质
- 结构先于装饰：没有阴影、没有圆角、没有彩色按钮，唯一的强调手段是编号、斜体、粗细横线和 hyperref 蓝
- 黑白为主，蓝为引用：墨黑 #111111 承载正文，纸白 #FFFFFF 是版面，hyperref 蓝 #0B5394 只用于链接与交叉引用——蓝色出现的地方就是可以点的地方

设计原则：
- 全文衬线：模拟 Computer Modern 的字感，标题正文皆 serif，代码用等宽
- 定理环境承载重点：Theorem / Definition / Remark 用浅底或左线框出，斜体正文，替代一切"卡片"
- booktabs 三线表：上下粗横线 + 表头下细线，绝无竖线，绝无斑马纹
- 悬挂缩进参考文献：[1] 标号突出于左侧，第二行起对齐正文
- 页面即纸张：窄栏（65ch 左右）、充足行距、页码感页脚，读起来像一份可打印的 PDF

## 色彩与物理 Token
- **Primary**: `#111111`
- **Secondary**: `#FFFFFF`
- **Accent**: `#0B5394` · `#F5F5F0` · `#6B6B66` · `#D4D4D0`
- **typography**: `{"heading":"font-serif tracking-tight","body":"font-serif","mono":"font-mono","sizes":{"hero":"text-3xl md:text-4xl","h1":"text-2xl md:text-3xl","h2":"text-xl md:text-2xl","h3":"text-lg md:text-xl","body":"text-[15px] md:text-base","small":"text-sm"}}`
- **border**: `{"width":"border","color":"border-[#D4D4D0]","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-none","lg":"shadow-none","none":"shadow-none","hover":"shadow-none","focus":"focus:border-[#111111]","colored":{}}`
- **spacing**: `{"section":"py-10 md:py-14","container":"px-6 md:px-8","card":"px-6 py-5","gap":{"sm":"gap-2","md":"gap-4","lg":"gap-8"}}`
- **colors**: `{"background":{"primary":"bg-[#FFFFFF]","secondary":"bg-[#F5F5F0]","accent":["bg-[#111111]","bg-[#F5F5F0]"]},"text":{"primary":"text-[#111111]","secondary":"text-[#6B6B66]","muted":"text-[#6B6B66]"},"button":{"primary":"bg-[#111111] text-[#FFFFFF] hover:bg-[#F...`

## 必须遵循（MUST / Do）
- 全文使用衬线字体 font-serif，标题加 tracking-tight 模拟 Computer Modern 字感
- 文档头部居中：标题 text-3xl md:text-4xl、作者行 text-sm、日期 italic，依次垂直排列
- Abstract 使用两侧缩进窄块 max-w-xl mx-auto px-8，顶部居中小标题 font-bold text-sm
- 小节标题使用层级编号：1 / 1.1 / 1.2，编号与标题之间留双空格感 gap-3
- 定理环境使用浅底 bg-[#F5F5F0] 或左线 border-l-2 border-[#111111]，标签粗体 + 正文斜体
- 公式独立成行居中，右侧放 (n) 编号：flex justify-between 或 relative + absolute right-0
- 表格使用 booktabs 三线表：border-t-2 border-b-2 border-[#111111] 粗线 + 表头下 border-b 细线
- 链接与交叉引用统一 hyperref 蓝 text-[#0B5394]，hover 加下划线
- 参考文献使用悬挂缩进：pl-8 -indent-8 或 grid grid-cols-[2rem_1fr]，[n] 标号在左
- 正文栏宽控制在 max-w-2xl 或 max-w-3xl，行距 leading-relaxed

## 风格红线（NEVER / Don't）
- 禁止表格出现竖线或斑马纹底色——booktabs 只允许横线
- 禁止彩色大按钮和渐变——操作元素只能是墨黑实底、细边框或 hyperref 蓝链接
- 禁止正文使用无衬线字体——sans 破坏论文字感，代码请用等宽
- 禁止圆角——一律 rounded-none，纸上没有圆角
- 禁止阴影 shadow-*——纸张是平的，层次靠横线与留白
- 禁止装饰性图形、emoji、插画——图形只能以带编号图注的 Figure 形式出现
