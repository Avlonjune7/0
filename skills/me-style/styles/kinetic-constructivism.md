# Kinetic Constructivism（动力学构成主义）

- **Slug**: `kinetic-constructivism`
- **类型**: visual · **分类**: expressive
- **关键词**: 构成主义、会动的构成主义、动态几何、机械运动、MG动画

## 定位与设计哲学
会动的构成主义。米白纸面上，红、蓝、黄的实色几何——圆、三角、方与粗对角线——不是被摆上去的，而是沿着轴线做机械运动：圆盘公转、三角钟摆、方块按节拍行进。运动学自 El Lissitzky 与 Rodchenko 的海报，节奏来自机械本身。

> Constructivism set in motion. On bone-white paper, solid geometric primitives in red, blue and yellow are engineered to move: discs orbit, triangles swing, squares march.

动力学构成主义的信条：几何不是静止的装饰，而是一台机器。构成主义把画面当作工程——对角线是力的方向，圆是转动的轴，三角是楔入的动作。当这些图元真的动起来，海报就变成了机器：每一个圆盘都在公转，每一根对角线都在推进。

核心理念：
- 图元即零件：只用最基本的几何（圆、三角、方、粗线、弧），像机械零件一样组合，拒绝插画和照片
- 运动即结构：动效不是缀饰，而是构成关系的外化——圆做公转与自转，三角做钟摆，方块做节拍行进，对角块做扫入
- 三色一墨一纸：构成红 #E0231B、群青蓝 #1C4A87、金黄 #F4B301，落在暖墨 #17130E 与米白纸 #EFE9DC 上，绝无第四种颜色
- 对角线是主轴：重要构图沿 -30° / -45° 对角线组织，制造张力与方向感，正交只用于稳定的骨架
- 硬边零圆角：所有边缘是刀切的直线，实色平涂，没有渐变、没有阴影、没有发光
- 机械缓动：入场用 expo-out（快启慢落），循环用匀速或 steps() 的齿轮感，回弹用克制的 back，绝不弹跳卖萌

设计原则：
- 性能红线：只动 transform / opacity，几何运动全部用 transform（translate / rotate / scale），绝不触发重排
- 无障碍红线：prefers-reduced-motion 下所有循环停在构成终态，画面依然是一张完整的构成主义海报，信息零丢失
- 节奏红线：一个视口内只让一组图元做主导运动，其余保持静态骨架，避免"满屏乱动"的廉价感
- 版式：超粗无衬线大写标题 + 等宽数字标签，字块本身也是构成的一部分，可沿对角线旋转排布

## 色彩与物理 Token
- **Primary**: `#EFE9DC`
- **Secondary**: `#17130E`
- **Accent**: `#E0231B` · `#1C4A87` · `#F4B301`
- **typography**: `{"heading":"font-extrabold uppercase text-[#17130E] tracking-tight leading-[0.9]","body":"text-[#17130E]/80","mono":"font-mono uppercase tracking-[0.25em] text-[#17130E]/60 tabular-nums","sizes":{"hero":"text-[clamp(3rem,11vw,9rem)]","h1":"text-5xl md:text-7xl...`
- **border**: `{"width":"border-2","color":"border-[#17130E]","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-none","md":"shadow-none","lg":"shadow-none","none":"shadow-none","hover":"hover:shadow-none","focus":"focus:shadow-[0_0_0_3px_#E0231B]","colored":{}}`
- **spacing**: `{"section":"py-20 md:py-28","container":"px-6 md:px-10","card":"p-6","gap":{"sm":"gap-3","md":"gap-6","lg":"gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#EFE9DC]","secondary":"bg-[#17130E]","accent":["bg-[#E0231B]","bg-[#1C4A87]","bg-[#F4B301]"]},"text":{"primary":"text-[#17130E]","secondary":"text-[#17130E]/70","muted":"text-[#17130E]/50"},"button":{"primary":"bg-[#E0231B] text-[...`

## 必须遵循（MUST / Do）
- 背景用米白纸 #EFE9DC，主体用暖墨 #17130E，制造纸面印刷的质感
- 只用三种强调色：构成红 #E0231B、群青蓝 #1C4A87、金黄 #F4B301，绝不引入第四色
- 只用基本几何图元：圆、三角、方、粗对角线、弧，实色平涂、硬边零圆角
- 重要构图沿 -30° / -45° 对角线组织，用旋转的字块和色带制造方向张力
- 让图元真的机械运动：圆做公转/自转、三角做钟摆、方块做节拍行进、对角块做扫入
- 入场用 expo-out（cubic-bezier(0.16,1,0.3,1)，0.6-0.9s），循环旋转用 linear 或 steps() 制造齿轮感
- 标题用超粗无衬线大写（Archivo/Anton 一类，wght 800-900）+ 等宽数字标签
- 所有动画都写 prefers-reduced-motion 降级，停在完整的构成终态

## 风格红线（NEVER / Don't）
- 禁止圆角（rounded-*）、阴影（shadow-md 以上）、渐变（bg-gradient-*）、发光与模糊——构成主义是刀切的硬边实色
- 禁止第四种颜色，禁止低饱和 pastel，禁止把三原色调浑
- 禁止用插画、照片、3D 拟物抢几何的戏——图元本身就是主角
- 禁止弹跳卖萌的卡通缓动与超过 1.2s 的拖沓循环
- 禁止一屏同时让所有图元乱动（保留静态骨架，一次只有一组主导运动）
- 禁止动画 top/left/width/height（重排卡顿）——几何运动只用 transform
- 禁止忽略 prefers-reduced-motion
