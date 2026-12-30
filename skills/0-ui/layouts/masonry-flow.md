# Masonry Flow（瀑布流布局）

- **Slug**: `masonry-flow`
- **类型**: layout · **分类**: modern
- **关键词**: 瀑布流、Pinterest、不等高、图片墙、作品集、gallery

## 布局与用途

适合不同比例的图片、作品和连续加载的信息流。卡片等宽，高度由内容决定，列间距一致，避免卡片跨列断开。

## 响应式

示例 CSS 默认一列。宽度达到 640px、1024px、1280px 时依次增加到两列、三列、四列，对应 `columns-1 sm:columns-2 lg:columns-3 xl:columns-4`。紧凑变体可用 `columns-2 md:columns-3 lg:columns-4`，先检查窄屏图片与文字是否仍可辨认。

## 排布与图片加载

- 优先用 CSS 多列布局。卡片占满列宽，使用 `break-inside-avoid mb-4 rounded-xl overflow-hidden`，列间距用 `gap-4` 或 `gap-6`。使用 `grid-rows-[masonry]` 前核对目标浏览器支持。
- 用 `aspect-ratio` 或高度约束预留图片空间，加载时显示占位，按需使用 `loading="lazy"` 和 `object-cover`。检查连续加载时是否跳动。

## 交互示例

- 卡片用 `group` 联动。图片在裁切区域内放大（`group-hover:scale-105 duration-700 ease-out`）。卡片最多微抬升一级，用 `hover:-translate-y-1 hover:shadow-[0_15px_30px_rgba(0,0,0,0.08)]` 代替深色硬边框。
- 操作区可用 `translate-y-4 opacity-0 group-hover:translate-y-0 group-hover:opacity-100 transition-all duration-300` 渐显，不改变卡片尺寸。键盘和触屏也需能发现并使用操作。筛选按钮反馈用 `duration-200`。

## 完整 Design Tokens

```json
{
  "border": {
    "width": "border-0",
    "color": "border-zinc-200",
    "radius": "rounded-xl",
    "style": "border-solid"
  },
  "shadow": {
    "sm": "shadow-sm",
    "md": "shadow-md",
    "lg": "shadow-lg",
    "none": "shadow-none",
    "hover": "hover:shadow-lg",
    "focus": "focus:shadow-md",
    "colored": {}
  },
  "interaction": {
    "transition": "transition-all duration-300",
    "active": "active:scale-95",
    "hoverScale": "hover:scale-[1.02]",
    "hoverTranslate": "hover:-translate-y-1"
  },
  "typography": {
    "heading": "font-semibold tracking-tight",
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
    "section": "py-8 md:py-12 lg:py-16",
    "container": "px-4 md:px-6 lg:px-8",
    "card": "p-4 md:p-5",
    "gap": {
      "sm": "gap-3 md:gap-4",
      "md": "gap-4 md:gap-6",
      "lg": "gap-6 md:gap-8"
    }
  },
  "colors": {
    "background": {
      "primary": "bg-zinc-50",
      "secondary": "bg-white",
      "accent": [
        "bg-[#e94560]",
        "bg-[#16c79a]",
        "bg-[#ffd460]",
        "bg-[#7579e7]"
      ]
    },
    "text": {
      "primary": "text-zinc-900",
      "secondary": "text-zinc-600",
      "muted": "text-zinc-400"
    },
    "button": {
      "primary": "bg-zinc-900 text-white",
      "secondary": "bg-zinc-100 text-zinc-700"
    }
  },
  "forbidden": {
    "classes": [
      "rounded-none",
      "border-2",
      "border-4",
      "border-8",
      "shadow-[",
      "font-black"
    ],
    "patterns": [
      "^border-[248]",
      "^shadow-\\["
    ],
    "reasons": {
      "rounded-none": "Masonry Flow uses rounded corners (rounded-xl) for soft card aesthetics",
      "border-4": "Masonry Flow uses borderless or very subtle borders",
      "font-black": "Masonry Flow uses semibold weight, not black"
    }
  },
  "required": {
    "button": [
      "rounded-lg",
      "font-medium",
      "transition-colors"
    ],
    "card": [
      "break-inside-avoid",
      "rounded-xl",
      "overflow-hidden",
      "bg-white"
    ],
    "input": [
      "rounded-full",
      "bg-zinc-100",
      "border-0",
      "focus:outline-none",
      "focus:ring-2",
      "focus:ring-zinc-900/10",
      "transition-all"
    ]
  }
}
```

## 完整全局 CSS

```css
/* Masonry Flow Global Styles */

/* CSS Columns based masonry */
.masonry-grid {
  columns: 1;
  column-gap: 1rem;
}

@media (min-width: 640px) {
  .masonry-grid {
    columns: 2;
  }
}

@media (min-width: 1024px) {
  .masonry-grid {
    columns: 3;
  }
}

@media (min-width: 1280px) {
  .masonry-grid {
    columns: 4;
  }
}

/* Prevent card breaking */
.masonry-item {
  break-inside: avoid;
  margin-bottom: 1rem;
}

/* Card hover effects */
.masonry-item {
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.masonry-item:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 24px rgba(0, 0, 0, 0.1);
}

/* Image loading placeholder */
.masonry-item img {
  background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
}

@keyframes shimmer {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}

/* Loaded state */
.masonry-item img.loaded {
  background: none;
  animation: none;
}
/* Masonry Flow Design Tokens */
:root {
  --masonry-flow-primary: #1a1a2e;
  --masonry-flow-secondary: #f5f5f5;
  --masonry-flow-accent: #e94560;
  --masonry-flow-glow: rgba(26, 26, 46, 0.3);
}

.masonry-flow-card {
  position: relative;
  overflow: hidden;
}

.masonry-flow-card::before {
  content: "";
  position: absolute;
  inset: 0;
  opacity: 0;
  transition: opacity 0.3s ease;
  background: linear-gradient(135deg, rgba(26, 26, 46, 0.05), transparent);
  pointer-events: none;
}

.masonry-flow-card:hover::before {
  opacity: 1;
}

.masonry-flow-frosted {
  backdrop-filter: blur(12px) saturate(180%);
  -webkit-backdrop-filter: blur(12px) saturate(180%);
  background: rgba(26, 26, 46, 0.08);
}

.masonry-flow-accent-corner {
  clip-path: polygon(0 0, 100% 0, 100% calc(100% - 2rem), calc(100% - 2rem) 100%, 0 100%);
}

.masonry-flow-animate-in {
  animation: masonry-flow-fade-in 0.5s ease-out both;
}
```

## 无障碍规范（Accessibility）

```json
{
  "overall": 87,
  "contrast": {
    "score": 92,
    "ratio": 10.92,
    "meetsAA": true,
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
        "bg": "#e94560",
        "ratio": 4.63,
        "aa": true,
        "aaa": false,
        "context": "Text on accent 1"
      },
      {
        "fg": "#18181b",
        "bg": "#16c79a",
        "ratio": 8.16,
        "aa": true,
        "aaa": true,
        "context": "Text on accent 2"
      },
      {
        "fg": "#18181b",
        "bg": "#ffd460",
        "ratio": 12.52,
        "aa": true,
        "aaa": true,
        "context": "Text on accent 3"
      },
      {
        "fg": "#18181b",
        "bg": "#7579e7",
        "ratio": 4.76,
        "aa": true,
        "aaa": false,
        "context": "Text on accent 4"
      }
    ]
  },
  "readability": {
    "score": 77,
    "fontSize": "text-sm md:text-base",
    "fontWeight": "font-semibold tracking-tight",
    "lineHeight": "not-evaluated"
  },
  "grade": "B"
}
```
