# Collage Art（拼贴艺术风）

- **Slug**: `collage-art`
- **类型**: visual · **分类**: expressive
- **关键词**: 拼贴、剪贴、混合材质、多层、杂志、撕纸、混搭

## 定位与设计哲学
杂志拼贴和混合材料美学，纸片剪切、多层叠加、撕纸边缘和混搭字体，营造充满创意和手工感的视觉冲击。

> Magazine collage and mixed-media aesthetics with paper cutouts, multi-layer stacking, torn paper edges, and mixed typography, creating a visually impactful handcrafted creative experience.

拼贴艺术风格源于达达主义和波普艺术的混合媒材传统，强调不同材料、字体和图像的碰撞与融合。

核心理念：
- 随机旋转：每个元素都有细微的 rotate transform（0.5-2deg），模拟手工粘贴的不精确感
- 和纸胶带装饰：使用 repeating-linear-gradient 条纹伪元素模拟半透明和纸胶带
- 混搭字体：同一页面交替使用 font-serif、font-sans、font-mono 营造杂志剪报感
- 撕纸边缘：polygon clip-path 创造不规则的锯齿状撕纸边缘
- 硬偏移阴影：shadow-[Npx_Npx_0px] 纯色偏移阴影创造纸片层叠的物理深度
- 纸张物理感：hover 时纸片被掀起（scale-105 + 旋转微调），active 时被按压在桌面（阴影骤减）

## 色彩与物理 Token
- **Primary**: `#2d2d2d`
- **Secondary**: `#f5f0e8`
- **Accent**: `#e74c3c` · `#3498db` · `#f39c12` · `#9b59b6`
- **typography**: `{"heading":"font-serif font-bold uppercase tracking-wider","body":"font-sans","mono":"font-mono text-xs uppercase tracking-[0.2em]","sizes":{"hero":"text-5xl md:text-7xl lg:text-8xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-4xl","h3":"text-xl md:text...`
- **border**: `{"width":"border-2","color":"border-[#2d2d2d]","radius":"rounded-none","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[3px_3px_0px_#2d2d2d]","md":"shadow-[5px_5px_0px_#2d2d2d]","lg":"shadow-[7px_7px_0px_#2d2d2d]","none":"shadow-none","hover":"hover:shadow-[7px_7px_0px_#2d2d2d]","focus":"focus:shadow-[3px_3px_0px_#2d2d2d]","colored":{"red":"shadow-[5px_5px_0px_#e...`
- **spacing**: `{"section":"py-12 md:py-20 lg:py-28","container":"px-4 md:px-8 lg:px-12","card":"p-5 md:p-8","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#f5f0e8]","secondary":"bg-[#ebe4d8]","accent":["bg-[#e74c3c]","bg-[#3498db]","bg-[#f39c12]","bg-[#9b59b6]"]},"text":{"primary":"text-[#2d2d2d]","secondary":"text-[#e74c3c]","muted":"text-[#2d2d2d]/50"},"button":{"primary":"bg-[#e7...`

## 必须遵循（MUST / Do）
- 使用混合字体（衬线 font-serif + 无衬线 font-sans + 等宽 font-mono 交替）
- 元素使用 Tailwind 任意值旋转 rotate-[Ndeg] 而非内联 style transform（避免与 hover 冲突）
- 使用硬偏移阴影 shadow-[Npx_Npx_0px_color] 营造层叠深度
- 添加 washi tape 装饰：repeating-linear-gradient 条纹色块
- 使用 polygon clip-path 创造撕纸边缘效果
- 保持陈旧纸张色 bg-[#f5f0e8] 作为底色
- 大胆使用对比色块（红/蓝/黄/紫）
- 使用实线和虚线边框模拟剪切痕迹
- hover 时纸片上浮 -translate-y-2 + 旋转变化 + 阴影扩张，active 时阴影骤减模拟按压
- 使用 group + group-hover:* 让胶带装饰响应卡片悬停，产生视差效果

## 风格红线（NEVER / Don't）
- 禁止使用平滑渐变（bg-gradient-to-*）
- 禁止使用柔和圆角（rounded-lg 以上）
- 禁止使用毛玻璃效果（backdrop-blur）
- 禁止使用统一整齐的对齐方式
- 禁止对有 hover/group-hover Tailwind 变换的元素使用 style={{ transform }} 内联属性（会导致 transform 冲突）
