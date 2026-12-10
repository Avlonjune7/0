# Diffraction Foil（镭射箔）

- **Slug**: `diffraction-foil`
- **类型**: visual · **分类**: expressive
- **关键词**: 镭射、烫印、衍射光栅、全息箔、收藏卡、防伪、WebGL、光谱、指针光源

## 定位与设计哲学
按衍射光栅实时算颜色的镭射烫印箔：指针是一盏灯，彩虹以灯为圆心扫过每个元素，银底、星芒、碎钻和幻彩都是不同的刻槽排布。

> Holographic hot-stamping foil whose color is computed from a diffraction grating. The pointer is a lamp; rainbow bands sweep around it across every element, and silver, star, glitter, and pearl are different groove layouts.

镭射箔的颜色不是画上去的，是算出来的。膜面上刻着间距 1500 纳米的细槽，光打上去按光栅方程分出波长：角度小时是银，角度变大，紫、蓝、绿、黄、红依次扫过，高级次再来一遍。

核心理念：
- 指针是一盏灯：灯离屏幕 300 像素高，所有镭射元素共用这一盏灯，彩虹以它为圆心一圈圈扫过整页
- 材质是刻槽的排布：直纹、交叉纹、同心圆（星芒）、随机小碎片（碎钻）、薄膜干涉（幻彩），喂给同一个光栅函数
- 银底是主角：彩虹只出现在角度对上的地方，大部分时间是金属的银，这才像真箔
- 一个 WebGL 上下文画整页：所有元素共用一个隐藏画布逐个渲染再拷贝，另有一套 CSS 平替跟着同一盏灯走
- 手感落在材质上：按下、勾选、拖动时只弯膜面的法线，颜色跳一下，元素本身不动

视觉语言：
- 近黑的印张底色，浅浅的裁切线，让箔面跳出来
- 油墨字只印在浅色箔上，不压在饱和的彩虹带上
- 减少动态效果时灯停在固定位置，画面静止

## 色彩与物理 Token
- **Primary**: `#0c0b10`
- **Secondary**: `#c9c8d4`
- **Accent**: `#ff5ab8` · `#ffd36b` · `#4fe0b4` · `#5aa8ff` · `#a98bff`
- **typography**: `{"heading":"font-sans font-extrabold tracking-tight","body":"font-sans text-base","mono":"font-mono","sizes":{"hero":"text-5xl md:text-7xl","h1":"text-4xl md:text-6xl","h2":"text-2xl md:text-4xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small"...`
- **border**: `{"width":"border","color":"border-white/10","radius":"rounded-xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_8px_18px_-12px_rgba(0,0,0,0.8)]","md":"shadow-[0_16px_32px_-18px_rgba(0,0,0,0.85)]","lg":"shadow-[0_24px_48px_-28px_rgba(0,0,0,0.9)]","none":"shadow-none","hover":"shadow-[0_20px_40px_-22px_rgba(0,0,0,0.9)]","focus":"shadow-[0_0_0_2px_rgba(201...`
- **spacing**: `{"section":"py-16 px-6 md:px-8","container":"px-4 md:px-8","card":"p-5","gap":{"sm":"gap-3","md":"gap-5","lg":"gap-8"}}`
- **colors**: `{"background":{"primary":"bg-[#0c0b10]","secondary":"bg-[#141319]","accent":["bg-[#1d1c24]","bg-[#26252e]"]},"text":{"primary":"text-[#ececf2]","secondary":"text-[#a9a8b6]","muted":"text-[#8a8996]"},"button":{"primary":"bg-[#e3e2ea] text-[#16151c]","secondary"...`

## 必须遵循（MUST / Do）
- 按光栅方程算颜色：λ = d × |dot(h, k)| / m，d = 1500nm，1、2、3 级按 1、0.5、0.3 叠加
- 把指针当成离屏幕 300px 的灯，所有镭射元素共用；指针静止 4 秒后灯自己慢慢绕圈
- 用 bg-[#0c0b10] 近黑印张承托箔面，正文用 text-[#ececf2]，次要文字用 text-[#a9a8b6]
- 整页只开一个 WebGL2 上下文，逐个元素渲染后用 drawImage 拷进各自的 2D 画布
- 提供 CSS 平替：1024×1 光谱条按灯的方向截取窗口，::before 旋转到刻槽方向，用 screen 叠在银底上
- 按下、勾选、拖动时只弯着色法线，用刚度 320、阻尼比 0.32 的弹簧弹回
- 油墨字只印在 foil-light 浅色箔上，焦点环用 focus-visible:outline-[#c9c8d4]
- 遵守减少动态效果：灯停在 72%、22%，不绕圈、不过冲

## 风格红线（NEVER / Don't）
- 禁止用一条固定的彩虹渐变再平移 background-position 冒充镭射
- 禁止给每个元素各开一个 WebGL 上下文
- 禁止让彩虹铺满整块：大部分面积应该是银
- 禁止把文字压在饱和的彩虹带上
- 禁止用 hue-rotate 动画循环换色
- 禁止每写一个 CSS 变量就读一次布局，先量完再统一写
