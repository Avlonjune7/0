# Developer Terminal（终端风）

- **Slug**: `developer-terminal`
- **类型**: visual · **分类**: modern
- **关键词**: 终端、命令行、CLI、开发者、等宽字体、terminal

## 定位与设计哲学
把网站做成一场终端会话：荧光绿 mono 文字、prompt 前缀、命令与输出的成对结构、tmux 状态栏，用工具的真实感表达开发者身份。

> Turn a website into a terminal session: phosphor-green mono text, prompt prefixes, paired command-and-output blocks, and a tmux status bar. Tool authenticity as developer identity.

Developer Terminal 不是在模仿终端的样子，而是在借用终端的语言。对开发者来说，终端是每天生活的地方——最诚实、最高效、零装饰的工具。把个人网站做成一场终端会话，等于宣告：我的身份不需要营销页面来证明，工具本身就是我的名片。

核心理念：
- 内容即输出：每一段内容都是某条命令的执行结果。访客不是在"浏览页面"，而是在"读取会话"——标题是 prompt，正文是 stdout，错误提示是 stderr
- 工具的真实感：真实的终端没有渐变、没有阴影、没有摄影图。它只有等宽字符、光标和颜色语义。这种克制不是贫乏，而是专业性本身
- 颜色即语法高亮：荧光绿是主体输出，青色是路径与链接，品红是关键字与错误，琥珀是字符串与警告，蓝灰是注释。颜色不做装饰，只做语义
- 会话感：闪烁的光标暗示"会话仍在进行"，tmux 状态栏暗示"系统仍在运行"。页面不是静态文档，而是一个活着的进程

这种风格适用于开发者个人主页、技术博客、CLI 工具官网、API 文档、黑客马拉松页面，以及任何想向技术受众传递"我们说同一种语言"的产品。

终端美学的悖论在于：它看起来最"不设计"，却要求最严格的设计纪律——一旦出现一个 sans-serif 字符或一块渐变，整个幻觉就崩塌了。

## 色彩与物理 Token
- **Primary**: `#4AF626`
- **Secondary**: `#0A0E12`
- **Accent**: `#8BE9FD` · `#FF79C6` · `#FFB86C` · `#6272A4`
- **typography**: `{"heading":"font-mono font-bold tracking-tight","body":"font-mono","mono":"font-mono","sizes":{"hero":"text-2xl md:text-4xl","h1":"text-xl md:text-2xl","h2":"text-lg md:text-xl","h3":"text-base md:text-lg","body":"text-sm","small":"text-xs"}}`
- **border**: `{"width":"border","color":"border-[#1F2937]","radius":"rounded-sm","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-none","lg":"shadow-none","none":"shadow-none","hover":"hover:shadow-none","focus":"ring-1 ring-[#4AF626]/60","colored":{}}`
- **spacing**: `{"section":"py-8 md:py-12","container":"px-4 md:px-6","card":"p-4","gap":{"sm":"gap-2","md":"gap-3","lg":"gap-5"}}`
- **colors**: `{"background":{"primary":"bg-[#0A0E12]","secondary":"bg-[#0D141B]","accent":["bg-[#4AF626]","bg-[#8BE9FD]","bg-[#FF79C6]","bg-[#FFB86C]"]},"text":{"primary":"text-[#4AF626]","secondary":"text-[#8BE9FD]","muted":"text-[#6272A4]"},"button":{"primary":"bg-[#4AF62...`

## 必须遵循（MUST / Do）
- 全站使用等宽字体 font-mono，无一例外
- 近黑背景 bg-[#0A0E12] 搭配荧光绿主文字 text-[#4AF626]
- 章节标题用 prompt 前缀开头：visitor@stylekit:~$ 命令名
- 标题或输入位使用闪烁光标块 w-2 h-4 bg-[#4AF626]
- 内容组织为命令 + 输出的成对结构，注释行用 # 开头并使用 text-[#6272A4]
- 列表使用 ls -la 式对齐输出，数据表使用 ps aux 式表头
- 状态用 exit code 徽标表达：[0] OK 绿色 / [1] ERR 品红
- 面板使用 border border-[#1F2937] rounded-sm，底部放 tmux 式状态栏
- 分隔使用 ASCII 线（──────）而非装饰性 divider

## 风格红线（NEVER / Don't）
- 禁止任何 sans-serif 或衬线字体（font-sans、font-serif）
- 禁止白色或浅色背景（bg-white、bg-gray-50）
- 禁止渐变（bg-gradient-*）与玻璃拟态（backdrop-blur）
- 禁止摄影图像与插画装饰（终端里只有字符）
- 禁止超过 4 种终端强调色（青/品红/琥珀/蓝灰之外不再加色）
- 禁止厚阴影 shadow-md 及以上（终端是平面的）
