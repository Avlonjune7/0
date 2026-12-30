# Magazine Grid（杂志网格布局）

- **Slug**: `magazine-grid`
- **类型**: layout · **分类**: modern
- **关键词**: 杂志、多栏、新闻、博客、内容、网格

## 布局与用途

适合新闻、博客和内容聚合。借鉴印刷杂志的多栏排版，头条占大格，次要内容沿统一基线和间距排列。窄屏优先保留阅读顺序。

## 网格与响应式

| 示例 CSS 的视口宽度 | 网格 | 头条 |
| --- | --- | --- |
| 1024px 起 | 四列 | 跨两行两列 |
| 768px 起，低于 1024px | 两列 | 跨两行两列，可按内容缩为一行或一列 |
| 767px 及以下 | 一列 | 取消跨格，按阅读顺序堆叠 |

用 CSS Grid 的 `grid-template-areas` 分区，头条可用 `col-span-2 row-span-2`。示例在 `max-width: 767px` 取消跨格，若需支持 767px 与 768px 之间的小数宽度，检查头条是否产生隐式列。

## 文章卡片

按比例裁图，依次放分类、限行标题、可选摘要、作者、日期和阅读时长。分类标签在各处含义一致，例如科技蓝、商业绿、文化琥珀、观点紫、精选红。预留广告空间，避免加载时打乱阅读位置。

## 交互示例

卡片用 `group` 联动。图片从 `grayscale-[20%]` 变为 `group-hover:grayscale-0 group-hover:scale-105`。分类装饰线用 `w-4 h-px group-hover:w-12 transition-all duration-300 ease-out`。标题直接变色（`group-hover:text-red-600 transition-colors duration-200 ease-out`），不加发光或阴影。正文保持静止。

## 完整 Design Tokens

```json
{
  "border": {
    "width": "border",
    "color": "border-zinc-200",
    "radius": "rounded-lg",
    "style": "border-solid"
  },
  "shadow": {
    "sm": "shadow-sm",
    "md": "shadow-sm",
    "lg": "shadow-md",
    "none": "shadow-none",
    "hover": "hover:shadow-md",
    "focus": "focus:shadow-sm",
    "colored": {}
  },
  "interaction": {
    "transition": "transition-all duration-300",
    "active": "active:scale-95",
    "hoverScale": "hover:scale-105"
  },
  "typography": {
    "heading": "font-bold tracking-tight",
    "body": "font-sans",
    "mono": "font-mono",
    "sizes": {
      "hero": "text-3xl md:text-4xl lg:text-5xl",
      "h1": "text-2xl md:text-3xl lg:text-4xl",
      "h2": "text-xl md:text-2xl",
      "h3": "text-lg md:text-xl",
      "body": "text-sm md:text-base",
      "small": "text-xs"
    }
  },
  "spacing": {
    "section": "py-8 md:py-12 lg:py-16",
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
      "primary": "bg-white",
      "secondary": "bg-zinc-50",
      "accent": [
        "bg-[#e63946]",
        "bg-[#2a9d8f]",
        "bg-[#e9c46a]",
        "bg-[#264653]"
      ]
    },
    "text": {
      "primary": "text-zinc-900",
      "secondary": "text-zinc-600",
      "muted": "text-zinc-500"
    },
    "button": {
      "primary": "bg-[#e63946] text-white",
      "secondary": "bg-zinc-100 text-zinc-700"
    }
  },
  "forbidden": {
    "classes": [
      "rounded-none",
      "border-4",
      "border-8",
      "shadow-2xl",
      "font-black"
    ],
    "patterns": [
      "^border-[48]",
      "^shadow-2xl"
    ],
    "reasons": {
      "rounded-none": "Magazine Grid uses soft rounded corners for a polished editorial feel",
      "border-4": "Magazine Grid uses thin subtle borders for elegant separation",
      "shadow-2xl": "Magazine Grid uses subtle shadows, relying on layout for visual hierarchy"
    }
  },
  "required": {
    "button": [
      "text-xs",
      "font-semibold",
      "uppercase",
      "tracking-wider",
      "rounded"
    ],
    "card": [
      "group",
      "bg-white"
    ],
    "input": [
      "bg-zinc-100",
      "border-0",
      "rounded-lg",
      "focus:outline-none",
      "focus:ring-2",
      "focus:ring-[#e63946]/20"
    ]
  }
}
```

## 完整全局 CSS

```css
/* Magazine Grid Global Styles */

/* Base magazine grid */
.magazine-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 1.5rem;
}

@media (min-width: 768px) {
  .magazine-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (min-width: 1024px) {
  .magazine-grid {
    grid-template-columns: repeat(4, 1fr);
  }
}

/* Featured item spans */
.magazine-featured {
  grid-column: span 2;
  grid-row: span 2;
}

@media (max-width: 767px) {
  .magazine-featured {
    grid-column: span 1;
    grid-row: span 1;
  }
}

/* Article card styles */
.magazine-article {
  position: relative;
}

.magazine-article img {
  transition: transform 0.3s ease;
}

.magazine-article:hover img {
  transform: scale(1.05);
}

/* Category tags */
.magazine-category {
  display: inline-block;
  padding: 0.25rem 0.75rem;
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  border-radius: 0.25rem;
}

/* Category colors */
.magazine-category-tech { color: #3b82f6; background: #eff6ff; }
.magazine-category-business { color: #10b981; background: #ecfdf5; }
.magazine-category-culture { color: #f59e0b; background: #fffbeb; }
.magazine-category-opinion { color: #8b5cf6; background: #f5f3ff; }
.magazine-category-featured { color: white; background: #dc2626; }

/* Line clamp for excerpts */
.line-clamp-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.line-clamp-3 {
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
/* Magazine Grid Design Tokens */
:root {
  --magazine-grid-primary: #1a1a1a;
  --magazine-grid-secondary: #fafafa;
  --magazine-grid-accent: #e63946;
  --magazine-grid-glow: rgba(26, 26, 26, 0.3);
}

@keyframes magazine-grid-fade-in {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes magazine-grid-pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}

.magazine-grid-card {
  position: relative;
  overflow: hidden;
}

.magazine-grid-card::before {
  content: "";
  position: absolute;
  inset: 0;
  opacity: 0;
  transition: opacity 0.3s ease;
  background: linear-gradient(135deg, rgba(26, 26, 26, 0.05), transparent);
  pointer-events: none;
}

.magazine-grid-card:hover::before {
  opacity: 1;
}

.magazine-grid-gradient {
  background: linear-gradient(135deg, #1a1a1a, #e63946);
}

.magazine-grid-gradient-text {
  background: linear-gradient(135deg, #1a1a1a, #e63946);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.magazine-grid-frosted {
  backdrop-filter: blur(12px) saturate(180%);
  -webkit-backdrop-filter: blur(12px) saturate(180%);
  background: rgba(26, 26, 26, 0.08);
}

.magazine-grid-accent-corner {
  clip-path: polygon(0 0, 100% 0, 100% calc(100% - 2rem), calc(100% - 2rem) 100%, 0 100%);
}

.magazine-grid-animate-in {
  animation: magazine-grid-fade-in 0.5s ease-out both;
}
```

## 无障碍规范（Accessibility）

```json
{
  "overall": 62,
  "contrast": {
    "score": 53,
    "ratio": 7.31,
    "meetsAA": false,
    "meetsAAA": false,
    "pairs": [
      {
        "fg": "#18181b",
        "bg": "#ffffff",
        "ratio": 17.72,
        "aa": true,
        "aaa": true,
        "context": "Text on background"
      },
      {
        "fg": "#ffffff",
        "bg": "#e63946",
        "ratio": 4.17,
        "aa": false,
        "aaa": false,
        "context": "Button primary"
      },
      {
        "fg": "#18181b",
        "bg": "#e63946",
        "ratio": 4.25,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 1"
      },
      {
        "fg": "#18181b",
        "bg": "#2a9d8f",
        "ratio": 5.33,
        "aa": true,
        "aaa": false,
        "context": "Text on accent 2"
      },
      {
        "fg": "#18181b",
        "bg": "#e9c46a",
        "ratio": 10.6,
        "aa": true,
        "aaa": true,
        "context": "Text on accent 3"
      },
      {
        "fg": "#18181b",
        "bg": "#264653",
        "ratio": 1.76,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 4"
      }
    ]
  },
  "readability": {
    "score": 82,
    "fontSize": "text-sm md:text-base",
    "fontWeight": "font-bold tracking-tight",
    "lineHeight": "not-evaluated"
  },
  "grade": "C"
}
```
