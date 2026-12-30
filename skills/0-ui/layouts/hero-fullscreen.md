# Fullscreen Hero（全屏英雄区布局）

- **Slug**: `hero-fullscreen`
- **类型**: layout · **分类**: expressive
- **关键词**: 全屏、英雄区、大图、视频、品牌、震撼

## 布局与用途

适合品牌、活动或产品发布的首屏。图片或视频铺满视口，前景突出标题与主要操作，保留清晰的向下滚动提示。

## 从背景到操作

1. 首屏高度用 `min-h-screen`，仅内容适配固定视口时用 `h-screen`。背景图或视频绝对定位，以 `object-cover` 等比铺满。视频静音循环自动播放，提供海报图与暂停入口。
2. 复杂背景加遮罩，检查文字在最亮和最暗画面上的可读性。可选 `bg-black/50`、渐变 `from-black/80 via-transparent to-black/30`，或品牌色 `bg-brand/70 mix-blend-multiply`。
3. 前景用 `relative z-10` 居中限宽（如 `max-w-4xl`），依次放可选徽标、醒目主标题、副标题与主按钮。顶部放导航，底部放滚动提示，避免遮住正文。

## 响应式

宽屏按钮并排。窄屏缩小字号，按钮纵排，必要时以海报替代视频。核对主体裁切、文案换行和操作区留白。

## 深色背景交互示例

| 主按钮状态 | 样式 |
| --- | --- |
| 默认 | `shadow-[0_4px_14px_rgba(0,0,0,0.3)]` |
| 悬停 | `hover:-translate-y-1 hover:shadow-[0_8px_28px_rgba(0,0,0,0.5)]` |
| 按下 | `active:scale-[0.98] active:translate-y-0 active:shadow-[0_2px_8px_rgba(0,0,0,0.3)]` |
| 聚焦 | `focus:ring-2 focus:ring-white/80 focus:ring-offset-2 focus:ring-offset-black/50` |

特性卡可用 `group hover:-translate-y-2 hover:shadow-[0_16px_40px_rgba(0,0,0,0.5)]`。图标联动用 `group-hover:scale-110 transition-transform duration-300 ease-out`。标题和正文分别用 `group-hover:text-white/95`、`group-hover:text-white/85`。按钮与文字颜色过渡用 200ms `ease-out`。

## 完整 Design Tokens

```json
{
  "border": {
    "width": "border-2",
    "color": "border-white",
    "radius": "rounded-full",
    "style": "border-solid"
  },
  "shadow": {
    "sm": "shadow-none",
    "md": "shadow-none",
    "lg": "shadow-none",
    "none": "shadow-none",
    "hover": "shadow-none",
    "focus": "focus:ring-2 focus:ring-white/50",
    "colored": {}
  },
  "interaction": {
    "transition": "transition-all duration-300",
    "active": "active:scale-95",
    "hoverOpacity": "hover:opacity-90"
  },
  "typography": {
    "heading": "font-bold leading-tight",
    "body": "font-sans",
    "mono": "font-mono",
    "sizes": {
      "hero": "text-5xl md:text-7xl lg:text-8xl",
      "h1": "text-4xl md:text-6xl",
      "h2": "text-3xl md:text-5xl",
      "h3": "text-2xl md:text-3xl",
      "body": "text-lg md:text-xl lg:text-2xl",
      "small": "text-sm md:text-base"
    }
  },
  "spacing": {
    "section": "py-0",
    "container": "px-4 md:px-6 lg:px-8",
    "card": "p-8 md:p-10",
    "gap": {
      "sm": "gap-3 md:gap-4",
      "md": "gap-4 md:gap-6",
      "lg": "gap-6 md:gap-10"
    }
  },
  "colors": {
    "background": {
      "primary": "bg-black",
      "secondary": "bg-black/50",
      "accent": [
        "bg-[#ff6b6b]",
        "bg-[#4ecdc4]",
        "bg-[#ffe66d]",
        "bg-[#6c5ce7]"
      ]
    },
    "text": {
      "primary": "text-white",
      "secondary": "text-white/80",
      "muted": "text-white/60"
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
      "bg-zinc-50",
      "bg-gray-50",
      "text-zinc-900",
      "text-gray-900",
      "border-gray-200",
      "border-zinc-200"
    ],
    "patterns": [
      "^shadow-(?:sm|md|lg|xl|2xl)$",
      "^bg-(?:zinc|gray)-(?:50|100)",
      "^border-(?:zinc|gray)-"
    ],
    "reasons": {
      "shadow-lg": "Hero Fullscreen uses overlays and contrast instead of shadows",
      "bg-white": "Hero Fullscreen uses dark backgrounds with image/video overlays",
      "text-black": "Hero Fullscreen uses white text on dark overlaid backgrounds"
    }
  },
  "required": {
    "button": [
      "font-semibold",
      "rounded-full",
      "transition-all"
    ],
    "card": [
      "bg-white/10",
      "backdrop-blur-sm",
      "rounded-2xl",
      "border",
      "border-white/20"
    ],
    "input": [
      "bg-white/10",
      "backdrop-blur-sm",
      "border",
      "border-white/30",
      "rounded-full",
      "text-white",
      "focus:outline-none",
      "focus:ring-2",
      "focus:ring-white/50"
    ]
  }
}
```

## 完整全局 CSS

```css
/* Fullscreen Hero Global Styles */

/* Base hero container */
.hero-fullscreen {
  position: relative;
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

/* Background image/video */
.hero-bg {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

/* Video background */
.hero-video {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

/* Overlay variations */
.hero-overlay {
  position: absolute;
  inset: 0;
}

.hero-overlay-dark {
  background: rgba(0, 0, 0, 0.5);
}

.hero-overlay-gradient {
  background: linear-gradient(
    to bottom,
    rgba(0, 0, 0, 0.3) 0%,
    transparent 50%,
    rgba(0, 0, 0, 0.7) 100%
  );
}

.hero-overlay-color {
  background: rgba(99, 102, 241, 0.7);
  mix-blend-mode: multiply;
}

/* Content container */
.hero-content {
  position: relative;
  z-index: 10;
  text-align: center;
  padding: 1rem;
  max-width: 64rem;
}

/* Scroll indicator animation */
@keyframes hero-bounce {
  0%, 100% {
    transform: translateY(0) translateX(-50%);
  }
  50% {
    transform: translateY(10px) translateX(-50%);
  }
}

.hero-scroll-indicator {
  position: absolute;
  bottom: 2rem;
  left: 50%;
  transform: translateX(-50%);
  animation: hero-bounce 2s infinite;
}

/* Parallax effect */
.hero-parallax {
  transform: translateZ(0);
  will-change: transform;
}

/* Ken Burns effect for images */
@keyframes kenburns {
  0% {
    transform: scale(1);
  }
  100% {
    transform: scale(1.1);
  }
}

.hero-kenburns .hero-bg {
  animation: kenburns 20s ease-out forwards;
}

.hero-fullscreen-filter { filter: brightness(1.05) contrast(1.02); }

.hero-fullscreen-focus { outline: 2px solid var(--hero-fullscreen-primary, currentColor); outline-offset: 2px; }

/* Additional techniques */
:root { --hero-fullscreen-radius: 0.75rem; --hero-fullscreen-transition: 0.3s ease; }

.hero-fullscreen-divider::after { content: ""; display: block; width: 3rem; height: 2px; margin-top: 0.5rem; background: var(--hero-fullscreen-primary, currentColor); }

.hero-fullscreen-slant { clip-path: polygon(0 0, 100% 0, 100% calc(100% - 3rem), 0 100%); }

.hero-fullscreen-glass { backdrop-filter: blur(8px) saturate(150%); -webkit-backdrop-filter: blur(8px) saturate(150%); }
```

## 无障碍规范（Accessibility）

```json
{
  "overall": 62,
  "contrast": {
    "score": 53,
    "ratio": 8.8,
    "meetsAA": false,
    "meetsAAA": false,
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
        "fg": "#000000",
        "bg": "#ffffff",
        "ratio": 21,
        "aa": true,
        "aaa": true,
        "context": "Button primary"
      },
      {
        "fg": "#ffffff",
        "bg": "#ff6b6b",
        "ratio": 2.78,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 1"
      },
      {
        "fg": "#ffffff",
        "bg": "#4ecdc4",
        "ratio": 1.93,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 2"
      },
      {
        "fg": "#ffffff",
        "bg": "#ffe66d",
        "ratio": 1.25,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 3"
      },
      {
        "fg": "#ffffff",
        "bg": "#6c5ce7",
        "ratio": 4.86,
        "aa": true,
        "aaa": false,
        "context": "Text on accent 4"
      }
    ]
  },
  "readability": {
    "score": 83,
    "fontSize": "text-lg md:text-xl lg:text-2xl",
    "fontWeight": "font-bold leading-tight",
    "lineHeight": "not-evaluated"
  },
  "grade": "C"
}
```
