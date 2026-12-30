# Card Stack（卡片堆叠布局）

- **Slug**: `card-stack`
- **类型**: layout · **分类**: expressive
- **关键词**: 卡片、堆叠、立体、层叠、轮播、3D

## 布局与用途

适合轮播、步骤展示或卡组选择。保持容器高度稳定，用偏移、缩放和层叠顺序突出当前卡片，露出后续卡片的边缘。

## 堆叠与切换

容器用 `relative group` 和 Flexbox 居中，给绝对定位的卡片留足高度。通常展示 3–5 张，下方 CSS 仅显示前三张。提供切换提示，支持点击或拖拽，触屏保留简单的单次操作。隐藏卡片不能截获点击或键盘焦点。

| 层次 | 初始排列 | 悬停时的变化 |
| --- | --- | --- |
| 前 | `z-30 scale-100 opacity-100` | 上移 24px，放大到 1.05 倍并加 `shadow-2xl` |
| 中 | `z-20 scale-95 translate-y-4 rotate-2 opacity-80` | 转至 6°，左移 20px，下移量改为 32px，透明度升至 0.9 |
| 后 | `z-10 scale-90 translate-y-8 -rotate-3 opacity-60` | 转至 −6°，右移 20px，下移量改为 48px，透明度升至 0.8 |

可用 `group-hover` 让后两张向两侧散开，离开后平滑归位。过渡示例为 `transition-all duration-[400ms] ease-out`。核对切换时容器高度稳定、前后层次可辨。

## 完整 Design Tokens

```json
{
  "border": {
    "width": "border",
    "color": "border-zinc-200",
    "radius": "rounded-2xl",
    "style": "border-solid"
  },
  "shadow": {
    "sm": "shadow-md",
    "md": "shadow-xl",
    "lg": "shadow-2xl",
    "none": "shadow-none",
    "hover": "hover:shadow-2xl",
    "focus": "focus:shadow-xl",
    "colored": {}
  },
  "interaction": {
    "transition": "transition-all duration-300 ease-[cubic-bezier(0.4,0,0.2,1)]",
    "active": "active:scale-95",
    "hoverScale": "hover:scale-105"
  },
  "typography": {
    "heading": "font-bold tracking-tight",
    "body": "font-sans",
    "mono": "font-mono",
    "sizes": {
      "hero": "text-3xl md:text-4xl lg:text-5xl",
      "h1": "text-2xl md:text-3xl",
      "h2": "text-xl md:text-2xl",
      "h3": "text-lg md:text-xl",
      "body": "text-sm md:text-base",
      "small": "text-xs md:text-sm"
    }
  },
  "spacing": {
    "section": "py-16 md:py-20 lg:py-24",
    "container": "px-4 md:px-8",
    "card": "p-6 md:p-8",
    "gap": {
      "sm": "gap-2 md:gap-3",
      "md": "gap-4 md:gap-6",
      "lg": "gap-6 md:gap-8"
    }
  },
  "colors": {
    "background": {
      "primary": "bg-gradient-to-br from-slate-900 to-slate-800",
      "secondary": "bg-white",
      "accent": [
        "bg-[#6c5ce7]",
        "bg-[#00cec9]",
        "bg-[#fd79a8]",
        "bg-[#ffeaa7]"
      ]
    },
    "text": {
      "primary": "text-zinc-900",
      "secondary": "text-zinc-600",
      "muted": "text-zinc-400"
    },
    "button": {
      "primary": "bg-zinc-900 text-white",
      "secondary": "bg-white/10 text-white"
    }
  },
  "forbidden": {
    "classes": [
      "rounded-none",
      "shadow-none",
      "border-4",
      "border-8"
    ],
    "patterns": [
      "^rounded-none$",
      "^border-[48]"
    ],
    "reasons": {
      "rounded-none": "Card Stack uses generous rounding (rounded-2xl) for soft stacked cards",
      "shadow-none": "Card Stack requires shadows to convey depth and layering",
      "border-4": "Card Stack uses subtle or no borders, relying on shadows for definition"
    }
  },
  "required": {
    "button": [
      "rounded-full",
      "hover:shadow-xl",
      "transition-all"
    ],
    "card": [
      "rounded-2xl",
      "transition-all",
      "duration-300",
      "bg-white"
    ],
    "input": [
      "bg-white/80",
      "backdrop-blur-sm",
      "border",
      "border-zinc-200",
      "rounded-xl",
      "focus:outline-none",
      "focus:ring-2",
      "focus:ring-purple-500/30",
      "transition-all"
    ]
  }
}
```

## 完整全局 CSS

```css
/* Card Stack Global Styles */

/* Stack container */
.card-stack {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  perspective: 1000px;
}

/* Base card in stack */
.card-stack-item {
  position: absolute;
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
}

/* Stack positions */
.card-stack-item:nth-child(1) {
  z-index: 30;
  transform: translateY(0) scale(1);
  opacity: 1;
}

.card-stack-item:nth-child(2) {
  z-index: 20;
  transform: translateY(16px) scale(0.95) rotate(2deg);
  opacity: 0.8;
}

.card-stack-item:nth-child(3) {
  z-index: 10;
  transform: translateY(32px) scale(0.9) rotate(-3deg);
  opacity: 0.6;
}

.card-stack-item:nth-child(n+4) {
  z-index: 0;
  transform: translateY(48px) scale(0.85);
  opacity: 0;
  pointer-events: none;
}

/* Fan out on hover — deck shuffle effect */
.card-stack:hover .card-stack-item:nth-child(1) {
  transform: translateY(-24px) scale(1.05);
  box-shadow: 0 30px 60px rgba(0, 0, 0, 0.2);
}

.card-stack:hover .card-stack-item:nth-child(2) {
  transform: translateY(32px) scale(0.95) rotate(6deg) translateX(-20px);
  opacity: 0.9;
}

.card-stack:hover .card-stack-item:nth-child(3) {
  transform: translateY(48px) scale(0.9) rotate(-6deg) translateX(20px);
  opacity: 0.8;
}

/* Tinder-style swipe */
.card-stack-swipe .card-stack-item.swiping-left {
  transform: translateX(-100%) rotate(-10deg);
  opacity: 0;
}

.card-stack-swipe .card-stack-item.swiping-right {
  transform: translateX(100%) rotate(10deg);
  opacity: 0;
}
/* Card Stack Design Tokens */
:root {
  --card-stack-primary: #1a1a2e;
  --card-stack-secondary: #f0f0f5;
  --card-stack-accent: #6c5ce7;
  --card-stack-glow: rgba(26, 26, 46, 0.3);
}

@keyframes card-stack-fade-in {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes card-stack-pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}

.card-stack-card {
  position: relative;
  overflow: hidden;
}

.card-stack-card::before {
  content: "";
  position: absolute;
  inset: 0;
  opacity: 0;
  transition: opacity 0.3s ease;
  background: linear-gradient(135deg, rgba(26, 26, 46, 0.05), transparent);
  pointer-events: none;
}

.card-stack-card:hover::before {
  opacity: 1;
}

.card-stack-gradient {
  background: linear-gradient(135deg, #1a1a2e, #6c5ce7);
}

.card-stack-gradient-text {
  background: linear-gradient(135deg, #1a1a2e, #6c5ce7);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.card-stack-frosted {
  backdrop-filter: blur(12px) saturate(180%);
  -webkit-backdrop-filter: blur(12px) saturate(180%);
  background: rgba(26, 26, 46, 0.08);
}

.card-stack-accent-corner {
  clip-path: polygon(0 0, 100% 0, 100% calc(100% - 2rem), calc(100% - 2rem) 100%, 0 100%);
}

.card-stack-animate-in {
  animation: card-stack-fade-in 0.5s ease-out both;
}
```

## 无障碍规范（Accessibility）

```json
{
  "overall": 86,
  "contrast": {
    "score": 86,
    "ratio": 11.68,
    "meetsAA": false,
    "meetsAAA": false,
    "pairs": [
      {
        "fg": "#18181b",
        "bg": "#ffffff",
        "ratio": 17.72,
        "aa": true,
        "aaa": true,
        "context": "Text on secondary background"
      },
      {
        "fg": "#ffffff",
        "bg": "#18181b",
        "ratio": 17.72,
        "aa": true,
        "aaa": true,
        "context": "Button primary"
      },
      {
        "fg": "#18181b",
        "bg": "#6c5ce7",
        "ratio": 3.65,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 1"
      },
      {
        "fg": "#18181b",
        "bg": "#00cec9",
        "ratio": 9,
        "aa": true,
        "aaa": true,
        "context": "Text on accent 2"
      },
      {
        "fg": "#18181b",
        "bg": "#fd79a8",
        "ratio": 7.15,
        "aa": true,
        "aaa": true,
        "context": "Text on accent 3"
      },
      {
        "fg": "#18181b",
        "bg": "#ffeaa7",
        "ratio": 14.83,
        "aa": true,
        "aaa": true,
        "context": "Text on accent 4"
      }
    ]
  },
  "readability": {
    "score": 85,
    "fontSize": "text-sm md:text-base",
    "fontWeight": "font-bold tracking-tight",
    "lineHeight": "not-evaluated"
  },
  "grade": "B"
}
```
