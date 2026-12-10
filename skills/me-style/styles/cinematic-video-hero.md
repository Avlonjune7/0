# Cinematic Video Hero（电影视频首屏）

- **Slug**: `cinematic-video-hero`
- **类型**: visual · **分类**: expressive
- **关键词**: 电影感、视频背景、首屏、循环、海报帧、预告片

## 定位与设计哲学
以短循环视频开场的电影级首屏。海报帧先出作 LCP，视频进视口才静音自动播、无缝循环；文字压在可读性遮罩上，暗场调色与缓慢运动营造预告片般的沉浸开场。

> A cinematic opener led by a short looping video. A poster frame paints first as the LCP; the muted video autoplays and loops only in view; dark grading builds a trailer-like immersive entrance.

电影视频首屏的信条：开场是一部预告片，不是一张幻灯片。视频给静态页面注入时间感——光在流动、雾在飘、色在呼吸——但它必须先让位于性能：海报帧秒开，视频悄悄补上。

核心理念：
- 海报优先：poster 帧是 LCP，必须瞬间可见（AVIF/WebP，小而精）。视频是渐进增强，不是首屏依赖
- 视频是氛围不是内容：背景视频承载情绪与运动感，关键信息永远在文字层，不在视频里（视频可能不播）
- 静音自动循环：muted + autoplay + loop + playsInline，无声才能自动播；短循环（6-10s）无缝衔接，绝不突兀跳帧
- 可读性遮罩：文字压视频必铺渐变暗罩，保证 4.5:1；视频再动也不能吃掉文字
- 暗场电影调色：近黑底 + 低饱和冷暖对撞 + 一支暖金强调（#E4C063），像调色过的胶片
- 缓慢运动：镜头感的慢，不是花哨的快。运动服务氛围，快了就晕

设计原则：
- 性能红线：video preload="none"、进视口才 load/play（IntersectionObserver）、poster 属性兜底；显式宽高比防 CLS；hero 之外不放自动播视频
- 流量与降级：honor prefers-reduced-motion（不自动播、显 poster 静帧）、honor Save-Data（不加载视频）、移动端可只显 poster
- 格式：优先 webm(VP9/AV1) + mp4(H.264) 双 source；始终配 poster
- 无障碍：视频纯装饰要 aria-hidden；有信息的配 <track> 字幕；给用户暂停入口

## 色彩与物理 Token
- **Primary**: `#05060A`
- **Secondary**: `#F3EFE8`
- **Accent**: `#E4C063` · `#141821` · `#9AA6B8`
- **typography**: `{"heading":"font-semibold text-white tracking-tight","body":"text-white/80 leading-relaxed","mono":"font-mono text-[#E4C063] uppercase tracking-widest","sizes":{"hero":"text-5xl md:text-7xl","h1":"text-4xl md:text-6xl","h2":"text-3xl md:text-4xl","h3":"text-xl...`
- **border**: `{"width":"border","color":"border-white/20","radius":"rounded-xl","style":"border-solid"}`
- **shadow**: `{"sm":"shadow-[0_2px_8px_rgba(0,0,0,0.4)]","md":"shadow-[0_10px_30px_rgba(0,0,0,0.5)]","lg":"shadow-[0_28px_70px_rgba(0,0,0,0.6)]","none":"shadow-none","hover":"hover:shadow-[0_16px_44px_rgba(0,0,0,0.55)]","focus":"focus-visible:ring-2 focus-visible:ring-[#E4C...`
- **spacing**: `{"section":"py-24 md:py-32","container":"px-6 md:px-8","card":"p-5","gap":{"sm":"gap-4","md":"gap-8","lg":"gap-12"}}`
- **colors**: `{"background":{"primary":"bg-[#05060A]","secondary":"bg-[#141821]","accent":["bg-[#E4C063]"]},"text":{"primary":"text-white","secondary":"text-white/80","muted":"text-white/60"},"button":{"primary":"bg-[#E4C063] text-[#05060A]","secondary":"bg-white/10 backdro...`

## 必须遵循（MUST / Do）
- 海报帧作 LCP：poster 属性 + AVIF/WebP，小而清晰，秒开
- 视频 muted + autoplay + loop + playsInline，无声无缝短循环（6-10s）
- video preload="none"，用 IntersectionObserver 进视口才 load()/play()
- 文字压视频必铺渐变可读性遮罩，保证 4.5:1 对比
- 暗场电影调色：近黑 #05060A 底 + 一支暖金 #E4C063 强调
- 显式 aspect-ratio 或固定容器高度防 CLS
- 双格式 source：webm(VP9) + mp4(H.264)，始终配 poster
- 缓慢镜头感运动，关键信息全在文字层不在视频里
- prefers-reduced-motion / Save-Data 下不自动播、显 poster 静帧

## 风格红线（NEVER / Don't）
- 禁止视频作 LCP 依赖 / 省略 poster（首屏白屏、LCP 爆炸）
- 禁止 preload="auto" 或自动加载大视频（流量与性能灾难）
- 禁止把关键信息放进视频（视频可能不播 / 被降级）
- 禁止有声自动播（浏览器会拦，且打扰用户）
- 禁止文字直接压视频不加遮罩
- 禁止快速/跳变运动或不无缝的循环
- 禁止忽略 prefers-reduced-motion 与移动端降级
