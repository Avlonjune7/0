# F-Pattern Layout（F型布局）

- **Slug**: `f-pattern-layout`
- **类型**: layout · **分类**: modern
- **关键词**: F型、眼动、内容优先、扫描、阅读、博客、新闻

## 布局与用途

适合文字密集的文章或新闻列表。按 F 型扫描路径布置内容，顶部放最重要的信息，第二条横向区域较短，左侧用小标题和列表支持快速扫读。

## 内容分区

| 区域 | 信息与操作 |
| --- | --- |
| 顶部全宽 | 品牌、导航和头条 |
| 第二条横向区域 | 分类和搜索 |
| 左侧主列 | 文章列表或带缩略图的卡片 |
| 右侧辅助栏 | 热门推荐、标签或广告，不放必读信息 |

标题按 `h1`、`h2`、`h3` 递进。正文左对齐（`text-left`），用 `max-w-prose` 控制行宽，长文分段，左侧留白不要挤占主列。

## 响应式与间距

- 示例 CSS 在宽度大于 768px 时左右并排，不超过 768px 时上下堆叠。平板需要全宽正文时，可另设侧栏折叠交互。使用 Tailwind 的 `flex-col md:flex-row` 时注意项目断点与示例的等号归属。
- 容器 `max-w-6xl mx-auto`，区块 `py-16 md:py-24`，卡片 `p-6 md:p-8`，间距 `gap-6 md:gap-8`，标题 `text-3xl md:text-5xl`。触控目标至少 44px。

## 扫读反馈

悬停时给标题加下划线或轻微右移（`translate-x-1`），可轻调缩略图亮度、边框或阴影，过渡 150–200ms。减少动态效果时关闭位移，保留焦点提示。

## 完整 Design Tokens

```json
{
  "border": {
    "width": "border",
    "color": "border-gray-200",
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
    "transition": "transition-colors duration-200",
    "active": "active:scale-95",
    "hoverOpacity": "hover:opacity-90"
  },
  "typography": {
    "heading": "font-semibold tracking-tight",
    "body": "font-sans",
    "mono": "font-mono",
    "sizes": {
      "hero": "text-3xl md:text-4xl",
      "h1": "text-2xl md:text-3xl",
      "h2": "text-xl md:text-2xl",
      "h3": "text-lg md:text-xl",
      "body": "text-sm md:text-base",
      "small": "text-xs"
    }
  },
  "spacing": {
    "section": "py-6 md:py-8 lg:py-12",
    "container": "px-4 md:px-6",
    "card": "p-4 md:p-6",
    "gap": {
      "sm": "gap-3 md:gap-4",
      "md": "gap-4 md:gap-6",
      "lg": "gap-6 md:gap-8"
    }
  },
  "colors": {
    "background": {
      "primary": "bg-[#f8f9fa]",
      "secondary": "bg-white",
      "accent": [
        "bg-[#e63946]",
        "bg-[#457b9d]",
        "bg-[#2a9d8f]",
        "bg-[#e9c46a]"
      ]
    },
    "text": {
      "primary": "text-[#1a1a2e]",
      "secondary": "text-gray-600",
      "muted": "text-gray-400"
    },
    "button": {
      "primary": "bg-[#e63946] text-white",
      "secondary": "bg-gray-100 text-gray-700"
    }
  },
  "forbidden": {
    "classes": [
      "text-center",
      "rounded-none",
      "rounded-2xl",
      "rounded-3xl",
      "shadow-2xl",
      "font-black"
    ],
    "patterns": [
      "^rounded-(?:none|2xl|3xl)",
      "^shadow-2xl"
    ],
    "reasons": {
      "text-center": "F-Pattern Layout uses left-aligned text to follow natural scanning patterns",
      "rounded-none": "F-Pattern Layout uses moderate rounding for professional appearance",
      "shadow-2xl": "F-Pattern Layout uses subtle shadows for clean readability"
    }
  },
  "required": {
    "button": [
      "rounded-lg",
      "font-medium",
      "transition-colors"
    ],
    "card": [
      "bg-white",
      "rounded-xl"
    ],
    "input": [
      "bg-gray-50",
      "border",
      "border-gray-200",
      "rounded-lg",
      "focus:outline-none",
      "focus:ring-2",
      "focus:ring-[#457b9d]/20",
      "focus:border-[#457b9d]",
      "transition-all"
    ]
  }
}
```

## 完整全局 CSS

```css
/* F-Pattern Layout 全局样式 */

/* F型布局容器 */
.f-layout {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 1.5rem;
}

/* 顶部扫描区（F的第一笔） */
.f-top-bar {
  width: 100%;
  padding: 2rem 0;
  border-bottom: 1px solid #e5e7eb;
}

/* 第二扫描区（F的第二笔，较短） */
.f-secondary {
  width: 75%;
  padding: 1.5rem 0;
}

/* 垂直扫描区（F的竖线） */
.f-vertical {
  display: flex;
  gap: 2rem;
}

.f-vertical-main {
  flex: 1;
}

.f-vertical-aside {
  width: 250px;
  flex-shrink: 0;
}

/* 内容优先级 */
.f-priority-high {
  font-size: 1.5rem;
  font-weight: 700;
  color: #1a1a2e;
}

.f-priority-medium {
  font-size: 1.125rem;
  font-weight: 600;
  color: #374151;
}

.f-priority-low {
  font-size: 0.875rem;
  color: #6b7280;
}

/* 响应式 */
@media (max-width: 768px) {
  .f-vertical {
    flex-direction: column;
  }
  .f-vertical-aside {
    width: 100%;
  }
  .f-secondary {
    width: 100%;
  }
}
/* F-Pattern Layout Design Tokens */
:root {
  --f-pattern-layout-primary: #1a1a2e;
  --f-pattern-layout-secondary: #f8f9fa;
  --f-pattern-layout-accent: #e63946;
  --f-pattern-layout-glow: rgba(26, 26, 46, 0.3);
}

@keyframes f-pattern-layout-fade-in {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes f-pattern-layout-pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}

.f-pattern-layout-card {
  position: relative;
  overflow: hidden;
}

.f-pattern-layout-card::before {
  content: "";
  position: absolute;
  inset: 0;
  opacity: 0;
  transition: opacity 0.3s ease;
  background: linear-gradient(135deg, rgba(26, 26, 46, 0.05), transparent);
  pointer-events: none;
}

.f-pattern-layout-card:hover::before {
  opacity: 1;
}

.f-pattern-layout-gradient {
  background: linear-gradient(135deg, #1a1a2e, #e63946);
}

.f-pattern-layout-gradient-text {
  background: linear-gradient(135deg, #1a1a2e, #e63946);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.f-pattern-layout-frosted {
  backdrop-filter: blur(12px) saturate(180%);
  -webkit-backdrop-filter: blur(12px) saturate(180%);
  background: rgba(26, 26, 46, 0.08);
}

.f-pattern-layout-accent-corner {
  clip-path: polygon(0 0, 100% 0, 100% calc(100% - 2rem), calc(100% - 2rem) 100%, 0 100%);
}

.f-pattern-layout-animate-in {
  animation: f-pattern-layout-fade-in 0.5s ease-out both;
}
```

## 无障碍规范（Accessibility）

```json
{
  "overall": 58,
  "contrast": {
    "score": 52,
    "ratio": 6.28,
    "meetsAA": false,
    "meetsAAA": false,
    "pairs": [
      {
        "fg": "#1a1a2e",
        "bg": "#f8f9fa",
        "ratio": 16.18,
        "aa": true,
        "aaa": true,
        "context": "Text on background"
      },
      {
        "fg": "#4b5563",
        "bg": "#f8f9fa",
        "ratio": 7.17,
        "aa": true,
        "aaa": true,
        "context": "Secondary text on background"
      },
      {
        "fg": "#9ca3af",
        "bg": "#f8f9fa",
        "ratio": 2.41,
        "aa": false,
        "aaa": false,
        "context": "Muted text on background"
      },
      {
        "fg": "#1a1a2e",
        "bg": "#ffffff",
        "ratio": 17.06,
        "aa": true,
        "aaa": true,
        "context": "Text on secondary background"
      },
      {
        "fg": "#4b5563",
        "bg": "#ffffff",
        "ratio": 7.56,
        "aa": true,
        "aaa": true,
        "context": "Secondary text on secondary"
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
        "fg": "#1a1a2e",
        "bg": "#e63946",
        "ratio": 4.09,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 1"
      },
      {
        "fg": "#4b5563",
        "bg": "#e63946",
        "ratio": 1.81,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 1"
      },
      {
        "fg": "#1a1a2e",
        "bg": "#457b9d",
        "ratio": 3.71,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 2"
      },
      {
        "fg": "#4b5563",
        "bg": "#457b9d",
        "ratio": 1.65,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 2"
      },
      {
        "fg": "#1a1a2e",
        "bg": "#2a9d8f",
        "ratio": 5.13,
        "aa": true,
        "aaa": false,
        "context": "Text on accent 3"
      },
      {
        "fg": "#4b5563",
        "bg": "#2a9d8f",
        "ratio": 2.27,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 3"
      },
      {
        "fg": "#1a1a2e",
        "bg": "#e9c46a",
        "ratio": 10.21,
        "aa": true,
        "aaa": true,
        "context": "Text on accent 4"
      },
      {
        "fg": "#4b5563",
        "bg": "#e9c46a",
        "ratio": 4.52,
        "aa": true,
        "aaa": false,
        "context": "Alt text on accent 4"
      }
    ]
  },
  "readability": {
    "score": 73,
    "fontSize": "text-sm md:text-base",
    "fontWeight": "font-semibold tracking-tight",
    "lineHeight": "not-evaluated"
  },
  "grade": "D"
}
```
