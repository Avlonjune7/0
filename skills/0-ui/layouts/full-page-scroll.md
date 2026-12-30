# Full Page Scroll（全屏滚动布局）

- **Slug**: `full-page-scroll`
- **类型**: layout · **分类**: expressive
- **关键词**: 全屏、滚动、沉浸式、场景、品牌、故事

## 布局与用途

适合按场景讲述品牌故事或展示产品。每屏一个主题，滚动切换整屏，保留当前位置和前后导航。内容超出视口时仍需可读。

## 分屏与导航

1. 容器用 `h-screen overflow-y-auto`，垂直吸附到每屏起点（`scroll-snap-type: y mandatory`、`snap-start`）。平滑滚动可用 `scroll-behavior: smooth`。内容放不下时先保证可滚动读完，避免长时间锁定滚动。
2. 分区使用 `min-h-screen flex items-center justify-center`。按主题切换背景或编号（01、02 等）。只裁切装饰背景，避免 `overflow-hidden` 截断正文。
3. 首屏底部用 `absolute bottom-8 left-1/2 -translate-x-1/2` 放向下提示，可加 `animate-bounce`。右侧垂直居中放快速导航，标识当前屏。为圆点提供可访问名称、键盘焦点与足够大的点击区。

## 动效示例

- 分区用 `group`，各层上移量随景深变化。眉标、标题、正文分别用 `delay-0`、`delay-75`、`delay-150`，配 `transition-transform duration-700 ease-out`。标题可加 `group-hover:scale-105`。
- 绝对定位的径向渐变层用 `group-hover:scale-110 transition-transform duration-1000 ease-out`。减少动态效果时关闭视差、弹跳和平滑滚动。
- 胶囊导航变体用 `transition-all duration-300`。普通圆点 `w-3 h-3 rounded-full bg-white/30 hover:bg-white/80 hover:h-6`，当前项 `w-3 h-10 rounded-full bg-white`。

## 完整 Design Tokens

```json
{
  "border": {
    "width": "border-0",
    "color": "border-white/20",
    "radius": "rounded-full",
    "style": "border-solid"
  },
  "shadow": {
    "sm": "shadow-none",
    "md": "shadow-none",
    "lg": "shadow-none",
    "none": "shadow-none",
    "hover": "shadow-none",
    "focus": "shadow-none",
    "colored": {}
  },
  "interaction": {
    "transition": "transition-all duration-300",
    "active": "active:scale-95",
    "hoverOpacity": "hover:opacity-90"
  },
  "typography": {
    "heading": "font-bold tracking-tight",
    "body": "font-sans",
    "mono": "font-mono",
    "sizes": {
      "hero": "text-5xl md:text-7xl lg:text-8xl",
      "h1": "text-4xl md:text-6xl",
      "h2": "text-3xl md:text-5xl lg:text-7xl",
      "h3": "text-2xl md:text-3xl",
      "body": "text-lg md:text-xl lg:text-2xl",
      "small": "text-sm md:text-base"
    }
  },
  "spacing": {
    "section": "py-0",
    "container": "px-6 md:px-8 lg:px-12",
    "card": "p-8 md:p-12",
    "gap": {
      "sm": "gap-2 md:gap-4",
      "md": "gap-4 md:gap-6",
      "lg": "gap-6 md:gap-8"
    }
  },
  "colors": {
    "background": {
      "primary": "bg-black",
      "secondary": "bg-zinc-900",
      "accent": [
        "bg-gradient-to-br from-indigo-600 to-purple-700",
        "bg-gradient-to-br from-cyan-600 to-blue-600",
        "bg-gradient-to-br from-purple-600 to-pink-600",
        "bg-gradient-to-br from-emerald-600 to-teal-600"
      ]
    },
    "text": {
      "primary": "text-white",
      "secondary": "text-white/80",
      "muted": "text-white/50"
    },
    "button": {
      "primary": "bg-white text-black",
      "secondary": "bg-transparent text-white border-2 border-white"
    }
  },
  "forbidden": {
    "classes": [
      "shadow-sm",
      "shadow-md",
      "shadow-lg",
      "shadow-xl",
      "border-gray-200",
      "border-gray-300",
      "text-zinc-900"
    ],
    "patterns": [
      "^shadow-(?!none)",
      "^border-gray-"
    ],
    "reasons": {
      "shadow-lg": "Full Page Scroll uses bold color backgrounds instead of shadows for depth",
      "border-gray-200": "Full Page Scroll uses white/transparent borders for dark backgrounds",
      "text-black": "Full Page Scroll uses white text on dark/gradient backgrounds"
    }
  },
  "required": {
    "button": [
      "font-semibold",
      "transition-colors"
    ],
    "card": [
      "min-h-screen",
      "snap-start",
      "flex",
      "items-center",
      "justify-center"
    ],
    "input": [
      "bg-transparent",
      "border-b",
      "border-white/30",
      "text-white",
      "focus:outline-none",
      "focus:border-white",
      "transition-colors"
    ]
  }
}
```

## 完整全局 CSS

```css
/* Full Page Scroll Global Styles */

/* Main container with snap scroll */
.fullpage-container {
  height: 100vh;
  overflow-y: auto;
  scroll-snap-type: y mandatory;
  scroll-behavior: smooth;
}

/* Each section */
.fullpage-section {
  min-height: 100vh;
  scroll-snap-align: start;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* Scroll indicator animation */
@keyframes bounce {
  0%, 100% {
    transform: translateY(0) translateX(-50%);
  }
  50% {
    transform: translateY(10px) translateX(-50%);
  }
}

.scroll-indicator {
  position: absolute;
  bottom: 2rem;
  left: 50%;
  transform: translateX(-50%);
  animation: bounce 2s infinite;
}

/* Navigation dots */
.fullpage-nav {
  position: fixed;
  right: 2rem;
  top: 50%;
  transform: translateY(-50%);
  z-index: 50;
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.fullpage-nav-dot {
  width: 0.75rem;
  height: 0.75rem;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.3);
  transition: background 0.3s, transform 0.3s;
}

.fullpage-nav-dot:hover,
.fullpage-nav-dot.active {
  background: rgba(255, 255, 255, 1);
  transform: scale(1.2);
}

/* Section entrance animations */
.fullpage-section [data-animate] {
  opacity: 0;
  transform: translateY(30px);
  transition: opacity 0.6s ease, transform 0.6s ease;
}

.fullpage-section.in-view [data-animate] {
  opacity: 1;
  transform: translateY(0);
}

/* Stagger children animations */
.fullpage-section.in-view [data-animate]:nth-child(1) { transition-delay: 0.1s; }
.fullpage-section.in-view [data-animate]:nth-child(2) { transition-delay: 0.2s; }
.fullpage-section.in-view [data-animate]:nth-child(3) { transition-delay: 0.3s; }
.fullpage-section.in-view [data-animate]:nth-child(4) { transition-delay: 0.4s; }
/* Full Page Scroll Design Tokens */
:root {
  --full-page-scroll-primary: #000000;
  --full-page-scroll-secondary: #ffffff;
  --full-page-scroll-accent: #6366f1;
  --full-page-scroll-glow: rgba(0, 0, 0, 0.3);
}

.full-page-scroll-card {
  position: relative;
  overflow: hidden;
}

.full-page-scroll-card::before {
  content: "";
  position: absolute;
  inset: 0;
  opacity: 0;
  transition: opacity 0.3s ease;
  background: linear-gradient(135deg, rgba(0, 0, 0, 0.05), transparent);
  pointer-events: none;
}

.full-page-scroll-card:hover::before {
  opacity: 1;
}

.full-page-scroll-gradient {
  background: linear-gradient(135deg, #000000, #6366f1);
}

.full-page-scroll-gradient-text {
  background: linear-gradient(135deg, #000000, #6366f1);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.full-page-scroll-frosted {
  backdrop-filter: blur(12px) saturate(180%);
  -webkit-backdrop-filter: blur(12px) saturate(180%);
  background: rgba(0, 0, 0, 0.08);
}

.full-page-scroll-accent-corner {
  clip-path: polygon(0 0, 100% 0, 100% calc(100% - 2rem), calc(100% - 2rem) 100%, 0 100%);
}

.full-page-scroll-animate-in {
  animation: full-page-scroll-fade-in 0.5s ease-out both;
}
```

## 无障碍规范（Accessibility）

```json
{
  "overall": 95,
  "contrast": {
    "score": 100,
    "ratio": 19.91,
    "meetsAA": true,
    "meetsAAA": true,
    "pairs": [
      {
        "fg": "#ffffff",
        "bg": "#000000",
        "ratio": 21,
        "aa": true,
        "aaa": true,
        "context": "Text on background"
      },
      {
        "fg": "#ffffff",
        "bg": "#18181b",
        "ratio": 17.72,
        "aa": true,
        "aaa": true,
        "context": "Text on secondary background"
      },
      {
        "fg": "#000000",
        "bg": "#ffffff",
        "ratio": 21,
        "aa": true,
        "aaa": true,
        "context": "Button primary"
      }
    ]
  },
  "readability": {
    "score": 83,
    "fontSize": "text-lg md:text-xl lg:text-2xl",
    "fontWeight": "font-bold tracking-tight",
    "lineHeight": "not-evaluated"
  },
  "grade": "A"
}
```
