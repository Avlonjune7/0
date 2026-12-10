# Indian Festive（印度节庆）

- **Slug**: `indian-festive`
- **类型**: visual · **分类**: expressive
- **关键词**: 印度、排灯节、色彩节、曼荼罗、金色、宝石色、节庆

## 定位与设计哲学
印度排灯节与色彩节的绚丽美学，丰富的金色装饰、宝石色调、曼荼罗纹饰。适合庆典、活动、生活方式品牌。

> The dazzling aesthetics of Indian Diwali and Holi festivals, with rich gold ornamentation, jewel-tone palettes, and mandala motifs. Ideal for celebrations, events, and lifestyle brands.

Indian Festive（印度节庆）汲取排灯节（Diwali）和色彩节（Holi）的绚烂视觉语言，将南亚次大陆数千年的色彩传统转化为现代数字界面。

核心理念：
- 绚丽奔放：大胆使用高饱和的宝石色调——朱红、藏红花橙、皇家紫、孔雀绿——表达节日的热烈与生命力
- 金色装饰：金色线条、边框和光晕是印度工艺美术的灵魂，代表神圣与繁荣
- 曼荼罗纹饰：对称的几何花纹既是冥想的载体，也是视觉层次的构建方式
- 光明与希望：排灯节是"灯的节日"，温暖的光芒渗透在每一处交互细节中

设计表现上，印度节庆风格不吝于色彩的叠加与碰撞。与西方极简主义的克制不同，它拥抱丰富、层叠和装饰性，将每一个界面元素都视为一次视觉庆典。

适用场景包括庆典活动页面、生活方式品牌、文化教育平台以及任何需要传达热情、多元与丰饶感的数字产品。

## 色彩与物理 Token
- **Primary**: `#e63946`
- **Secondary**: `#fff8e7`
- **Accent**: `#ff9f1c` · `#7b2d8e` · `#2a9d8f` · `#d4af37`
- **typography**: `{"heading":"font-bold tracking-wide text-[#7b2d8e]","body":"font-sans","mono":"font-mono","sizes":{"hero":"text-4xl md:text-6xl lg:text-7xl","h1":"text-3xl md:text-5xl","h2":"text-2xl md:text-4xl","h3":"text-xl md:text-2xl","body":"text-sm md:text-base","small...`
- **border**: `{"width":"border-2","color":"border-[#d4af37]/50","radius":"rounded-xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_2px_8px_rgba(212,175,55,0.15)]","md":"shadow-[0_4px_16px_rgba(212,175,55,0.2)]","lg":"shadow-[0_8px_28px_rgba(212,175,55,0.3)]","none":"shadow-none","hover":"hover:shadow-[0_0_28px_rgba(212,175,55,0.5)]","focus":"focus:shadow-[0_0_16px_rgba(21...`
- **spacing**: `{"section":"py-12 md:py-20 lg:py-28","container":"px-4 md:px-8 lg:px-12","card":"p-6 md:p-8","gap":{"sm":"gap-3 md:gap-4","md":"gap-4 md:gap-6","lg":"gap-6 md:gap-10"}}`
- **colors**: `{"background":{"primary":"bg-[#fff8e7]","secondary":"bg-[#fff8e7]/80","accent":["bg-[#e63946]","bg-[#ff9f1c]","bg-[#7b2d8e]","bg-[#2a9d8f]","bg-[#d4af37]"]},"text":{"primary":"text-[#7b2d8e]","secondary":"text-[#e63946]","muted":"text-[#7b2d8e]/60"},"button":{...`

## 必须遵循（MUST / Do）
- 使用朱红 bg-[#e63946] 和藏红花橙 bg-[#ff9f1c] 作为主要强调色
- 大量使用金色 text-[#d4af37] 和 border-[#d4af37] 做装饰线和光晕
- 采用温暖的象牙白 bg-[#fff8e7] 为基底背景
- 使用皇家紫 text-[#7b2d8e] 和孔雀绿 text-[#2a9d8f] 做辅助色
- 组件使用中等圆角 rounded-xl 传达柔和的节庆氛围
- 添加金色 box-shadow 光晕效果 shadow-[0_0_20px_rgba(212,175,55,0.3)]
- 使用渐变背景 bg-gradient-to-r 增强色彩表现力
- 标题使用粗体和较宽字距 font-bold tracking-wide
- 按钮 hover 时金色光晕爆破：hover:shadow-[0_0_35px_rgba(212,175,55,0.8)]
- 按钮 hover:-translate-y-1 hover:scale-[1.03]（节日活跃的向上欢腾感）
- 按钮 active:scale-95 active:translate-y-0 active:shadow-[0_0_16px_rgba(212,175,55,0.4)]
- 卡片使用 group 类，颜色横线从 w-12 扩展至 group-hover:w-full（duration-500，礼带展开）
- focus:ring-2 focus:ring-[#d4af37] focus:ring-offset-2 focus:ring-offset-[#fff8e7]

## 风格红线（NEVER / Don't）
- 禁止使用冰冷的蓝灰色调 bg-gray-100, bg-slate-50
- 禁止使用纯黑背景 bg-black, bg-[#000]
- 禁止使用直角无圆角造型 rounded-none
- 禁止使用低饱和度或灰暗色彩
- 禁止使用过于科技感的霓虹蓝绿 text-[#00ffff]
- 禁止省略金色装饰元素
- 禁止使用单色方案，应当多色叠加
- 禁止按钮缺少 active:scale-95（节日按钮必须有欢腾的弹跳感）
- 禁止 focus:ring 缺少 focus:ring-offset-[#fff8e7]（象牙白背景上焦点环需与元素分离）
