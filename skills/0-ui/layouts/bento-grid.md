# Bento Grid（便当盒布局）

- **Slug**: `bento-grid`
- **类型**: layout · **分类**: modern
- **关键词**: 网格、卡片、不规则、作品集、现代

## 布局与用途

适合产品功能和作品集。以统一网格和间距组织不同尺寸的卡片，重点内容跨行或跨列，窄屏按优先级重排。

## 响应式

示例 CSS 默认四列，宽度不超过 1024px 时两列，不超过 640px 时声明一列。若 `.bento-lg` 等卡片仍跨两列，浏览器会生成隐式列。要让窄屏真正单列，需同时取消跨列，放入大卡片后检查实际列数。

## 卡片分配

| 大小 | 用途 | 示例 |
| --- | --- | --- |
| 大 | 主要内容或特色功能 | `col-span-2 row-span-2`，可用渐变，通常 1–2 张 |
| 中 | 次要内容 | `col-span-2` 或 `row-span-2`，通常 2–3 张 |
| 小 | 图标、数字或标签 | 1×1，填余下空间 |

用 CSS Grid（`grid grid-cols-4`）和 `aspect-ratio` 控制比例。统一间隙（`gap-4` 或 `gap-6`）和圆角（`rounded-xl` 或 `rounded-2xl`），卡片内保留留白。

## 配色示例

- 浅背景用 `bg-zinc-50` 或 `bg-zinc-100`，局部可用 `bg-orange-50`、`bg-green-50`、`bg-blue-50`。主文字用 `text-zinc-900`，次要文字可选 `text-zinc-500`、`text-zinc-600`，实测对比度。
- 渐变示例为 `bg-gradient-to-br from-blue-500 to-purple-600`，深色区域可用 `text-white`。

## 交互示例

悬停卡片时上浮并微放大（`hover:-translate-y-1 hover:scale-[1.01]`）。阴影从 `shadow-sm` 过渡到 `shadow-xl` 或 `hover:shadow-[0_8px_30px_rgba(0,0,0,0.08)]`。图标可用 `group-hover` 联动变色或放大至 `scale-110`。按下时用 `active:scale-95` 或 `active:scale-98`。过渡用 200–300ms `ease-out`，输入框的聚焦环可用 `transition-all duration-200`。

## 完整 Design Tokens

```json
{
  "border": {
    "width": "border",
    "color": "border-zinc-100 dark:border-zinc-800",
    "radius": "rounded-2xl",
    "style": "border-solid"
  },
  "shadow": {
    "sm": "shadow-sm",
    "md": "shadow-md",
    "lg": "shadow-lg",
    "none": "shadow-none",
    "hover": "hover:shadow-md hover:-translate-y-0.5",
    "focus": "focus:shadow-md focus:ring-2 focus:ring-blue-500/20",
    "colored": {}
  },
  "interaction": {
    "transition": "transition-all duration-200",
    "active": "active:scale-95",
    "hoverTranslate": "hover:-translate-y-0.5"
  },
  "typography": {
    "heading": "font-semibold text-zinc-900 dark:text-zinc-100",
    "body": "text-zinc-600 dark:text-zinc-400",
    "mono": "font-mono",
    "sizes": {
      "hero": "text-4xl md:text-5xl lg:text-6xl",
      "h1": "text-3xl md:text-4xl",
      "h2": "text-2xl md:text-3xl",
      "h3": "text-xl md:text-2xl",
      "body": "text-sm md:text-base",
      "small": "text-xs"
    }
  },
  "spacing": {
    "section": "py-12 md:py-16 lg:py-20",
    "container": "px-4 md:px-6 lg:px-8",
    "card": "p-4 md:p-6",
    "gap": {
      "sm": "gap-3 md:gap-4",
      "md": "gap-4 md:gap-6",
      "lg": "gap-6 md:gap-8"
    }
  },
  "colors": {
    "background": {
      "primary": "bg-white dark:bg-zinc-900",
      "secondary": "bg-zinc-50 dark:bg-zinc-800",
      "accent": [
        "bg-gradient-to-br from-blue-500 to-purple-600",
        "bg-gradient-to-br from-orange-400 to-pink-500",
        "bg-gradient-to-br from-green-400 to-cyan-500"
      ]
    },
    "text": {
      "primary": "text-zinc-900 dark:text-zinc-100",
      "secondary": "text-zinc-600 dark:text-zinc-400",
      "muted": "text-zinc-400 dark:text-zinc-500"
    },
    "button": {
      "primary": "bg-zinc-900 text-white dark:bg-white dark:text-zinc-900",
      "secondary": "bg-zinc-100 text-zinc-900 dark:bg-zinc-800 dark:text-zinc-100"
    }
  },
  "forbidden": {
    "classes": [
      "rounded-none",
      "rounded-sm",
      "gap-1",
      "gap-2",
      "gap-10",
      "gap-12"
    ],
    "patterns": [
      "^rounded-none",
      "^rounded-sm"
    ],
    "reasons": {
      "rounded-none": "Bento Grid requires rounded corners (rounded-xl, rounded-2xl, or rounded-3xl)",
      "rounded-sm": "Bento Grid uses larger rounded corners for modern look",
      "gap-1": "Bento Grid uses consistent medium gaps (gap-4 or gap-6)"
    }
  },
  "required": {
    "button": [
      "rounded-xl",
      "font-medium",
      "transition-all"
    ],
    "card": [
      "rounded-2xl",
      "border",
      "border-zinc-100",
      "shadow-sm",
      "transition-all",
      "duration-300"
    ],
    "input": [
      "bg-zinc-50",
      "border",
      "border-zinc-200",
      "rounded-xl",
      "focus:outline-none",
      "focus:ring-2",
      "focus:ring-blue-500/20",
      "focus:border-blue-500",
      "transition-all"
    ]
  }
}
```

## 完整全局 CSS

```css
/* Bento Grid 全局样式 */

/* 基础 Grid 容器 */
.bento-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 1rem;
}

@media (max-width: 1024px) {
  .bento-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 640px) {
  .bento-grid {
    grid-template-columns: 1fr;
  }
}

/* 卡片尺寸变体 */
.bento-lg {
  grid-column: span 2;
  grid-row: span 2;
}

.bento-wide {
  grid-column: span 2;
}

.bento-tall {
  grid-row: span 2;
}

/* Widget 卡片悬停 */
.bento-card {
  transition: transform 0.3s ease-out, box-shadow 0.3s ease-out;
  cursor: pointer;
}

.bento-card:hover {
  transform: translateY(-4px) scale(1.01);
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.08);
}

.bento-card:active {
  transform: scale(0.98);
}

/* 卡片内图标联动 */
.bento-card:hover .bento-icon {
  transform: scale(1.1);
}

.bento-icon {
  transition: transform 0.3s ease-out, background-color 0.3s ease-out, color 0.3s ease-out;
}
/* Bento Grid Design Tokens */
:root {
  --bento-grid-primary: #18181b;
  --bento-grid-secondary: #fafafa;
  --bento-grid-accent: #3b82f6;
  --bento-grid-glow: rgba(24, 24, 27, 0.3);
}

@keyframes bento-grid-fade-in {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes bento-grid-pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}

.bento-grid-card {
  position: relative;
  overflow: hidden;
}

.bento-grid-card::before {
  content: "";
  position: absolute;
  inset: 0;
  opacity: 0;
  transition: opacity 0.3s ease;
  background: linear-gradient(135deg, rgba(24, 24, 27, 0.05), transparent);
  pointer-events: none;
}

.bento-grid-card:hover::before {
  opacity: 1;
}

.bento-grid-gradient {
  background: linear-gradient(135deg, #18181b, #3b82f6);
}

.bento-grid-gradient-text {
  background: linear-gradient(135deg, #18181b, #3b82f6);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.bento-grid-frosted {
  backdrop-filter: blur(12px) saturate(180%);
  -webkit-backdrop-filter: blur(12px) saturate(180%);
  background: rgba(24, 24, 27, 0.08);
}

.bento-grid-accent-corner {
  clip-path: polygon(0 0, 100% 0, 100% calc(100% - 2rem), calc(100% - 2rem) 100%, 0 100%);
}

.bento-grid-animate-in {
  animation: bento-grid-fade-in 0.5s ease-out both;
}
```

## 无障碍规范（Accessibility）

```json
{
  "overall": 95,
  "contrast": {
    "score": 100,
    "ratio": 17.72,
    "meetsAA": true,
    "meetsAAA": true,
    "pairs": [
      {
        "fg": "#ffffff",
        "bg": "#18181b",
        "ratio": 17.72,
        "aa": true,
        "aaa": true,
        "context": "Button primary"
      }
    ]
  },
  "readability": {
    "score": 82,
    "fontSize": "text-sm md:text-base",
    "fontWeight": "font-semibold text-zinc-900 dark:text-zinc-100",
    "lineHeight": "not-evaluated"
  },
  "grade": "A"
}
```
