# Holy Grail Layout（圣杯布局）

- **Slug**: `holy-grail-layout`
- **类型**: layout · **分类**: modern
- **关键词**: 三栏、圣杯、经典、页头、页脚、侧边栏、导航

## 布局与用途

适合正文两侧有导航与辅助信息的页面。页头、页脚之间为等高三栏，左右固定宽度，正文自适应。安排源码顺序时优先正文，同时核对键盘顺序和窄屏阅读顺序。

## 响应式

示例 CSS 中两条 `max-width` 规则叠加，边界值归较窄的一档。

| 视口宽度 | 导航与正文 | 右栏 |
| --- | --- | --- |
| 大于 1024px | 并排 | 显示，共三列 |
| 大于 768px 且不超过 1024px | 并排 | 隐藏 |
| 不超过 768px | 上下堆叠，导航占满宽度 | 仍隐藏 |

## 实现示例

- 外层 `flex flex-col min-h-screen`，页头 `sticky top-0 z-50` 放品牌与导航。中间区域 `flex flex-1` 撑满剩余高度，短页的页脚落在底部。示例页脚随文档滚动，需要常驻时另加 `sticky bottom-0`。
- 中间可用 Flexbox 或 CSS Grid。正文 `flex-1 min-w-0`，两侧 `flex-shrink-0`。左栏可选 `w-60` 或 `w-64`，右栏可选 `w-64` 或 `w-72`，空间不足按上表折叠。

## 交互示例

阅读区反馈用 `duration-150 ease-out`，不超过 200ms。

- 卡片只微抬升（`hover:-translate-y-0.5 hover:shadow-md`），避免 `hover:-translate-y-2` 这类大幅位移。
- 侧栏导航保持位置稳定。悬停用 `hover:border-l-2 hover:border-[#3b82f6] hover:bg-gray-50`，为边框预留空间。当前项持续高亮（`bg-[#3b82f6]/10 text-[#3b82f6]`）。
- 按钮悬停用 `hover:-translate-y-0.5 hover:shadow-[0_4px_10px_rgba(59,130,246,0.4)]`，按下用 `active:scale-[0.98] active:translate-y-0 active:shadow-none`，焦点用 `focus:ring-2 focus:ring-[#3b82f6] focus:ring-offset-2`。

## 完整 Design Tokens

```json
{
  "border": {
    "width": "border",
    "color": "border-gray-200",
    "radius": "rounded-xl",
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
      "hero": "text-2xl md:text-3xl",
      "h1": "text-xl md:text-2xl",
      "h2": "text-lg md:text-xl",
      "h3": "text-base md:text-lg",
      "body": "text-sm md:text-base",
      "small": "text-xs"
    }
  },
  "spacing": {
    "section": "py-4 md:py-6",
    "container": "px-4 md:px-6",
    "card": "p-4 md:p-6",
    "gap": {
      "sm": "gap-2 md:gap-3",
      "md": "gap-3 md:gap-4",
      "lg": "gap-4 md:gap-6"
    }
  },
  "colors": {
    "background": {
      "primary": "bg-[#f1f5f9]",
      "secondary": "bg-white",
      "accent": [
        "bg-[#3b82f6]",
        "bg-[#10b981]",
        "bg-[#f59e0b]",
        "bg-[#ef4444]"
      ]
    },
    "text": {
      "primary": "text-[#1e293b]",
      "secondary": "text-gray-600",
      "muted": "text-gray-400"
    },
    "button": {
      "primary": "bg-[#3b82f6] text-white",
      "secondary": "bg-gray-100 text-gray-700",
      "danger": "bg-[#ef4444] text-white"
    }
  },
  "forbidden": {
    "classes": [
      "rounded-none",
      "shadow-2xl",
      "font-black",
      "font-extrabold",
      "text-5xl",
      "text-6xl",
      "text-7xl",
      "text-8xl"
    ],
    "patterns": [
      "^rounded-none$",
      "^shadow-2xl",
      "^text-[5-8]xl"
    ],
    "reasons": {
      "rounded-none": "Holy Grail Layout uses moderate rounding (rounded-xl) for a professional look",
      "shadow-2xl": "Holy Grail Layout uses subtle shadows befitting a standard web layout",
      "text-6xl": "Holy Grail Layout uses moderate type sizes for balanced three-column reading"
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
      "rounded-xl",
      "border",
      "border-gray-100"
    ],
    "input": [
      "bg-gray-50",
      "border",
      "border-gray-200",
      "rounded-lg",
      "text-sm",
      "focus:outline-none",
      "focus:ring-2",
      "focus:ring-[#3b82f6]/20",
      "focus:border-[#3b82f6]",
      "transition-all"
    ]
  }
}
```

## 完整全局 CSS

```css
/* Holy Grail Layout 全局样式 */

/* 圣杯布局容器 */
.holy-grail {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

/* 页头 */
.holy-grail-header {
  position: sticky;
  top: 0;
  z-index: 50;
  background: white;
  border-bottom: 1px solid #e2e8f0;
}

/* 三列主体 */
.holy-grail-body {
  display: flex;
  flex: 1;
}

/* 左侧导航栏 */
.holy-grail-nav {
  width: 240px;
  flex-shrink: 0;
  background: white;
  border-right: 1px solid #e2e8f0;
  padding: 1rem;
}

/* 主内容区 */
.holy-grail-main {
  flex: 1;
  padding: 1.5rem;
  min-width: 0;
}

/* 右侧边栏 */
.holy-grail-aside {
  width: 256px;
  flex-shrink: 0;
  background: white;
  border-left: 1px solid #e2e8f0;
  padding: 1rem;
}

/* 页脚 */
.holy-grail-footer {
  background: white;
  border-top: 1px solid #e2e8f0;
  padding: 1rem 1.5rem;
  text-align: center;
}

/* 响应式 */
@media (max-width: 1024px) {
  .holy-grail-aside {
    display: none;
  }
}

@media (max-width: 768px) {
  .holy-grail-body {
    flex-direction: column;
  }
  .holy-grail-nav {
    width: 100%;
    border-right: none;
    border-bottom: 1px solid #e2e8f0;
  }
}
/* Holy Grail Layout Design Tokens */
:root {
  --holy-grail-layout-primary: #1e293b;
  --holy-grail-layout-secondary: #f1f5f9;
  --holy-grail-layout-accent: #3b82f6;
  --holy-grail-layout-glow: rgba(30, 41, 59, 0.3);
}

@keyframes holy-grail-layout-fade-in {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes holy-grail-layout-pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}

.holy-grail-layout-card {
  position: relative;
  overflow: hidden;
}

.holy-grail-layout-card::before {
  content: "";
  position: absolute;
  inset: 0;
  opacity: 0;
  transition: opacity 0.3s ease;
  background: linear-gradient(135deg, rgba(30, 41, 59, 0.05), transparent);
  pointer-events: none;
}

.holy-grail-layout-card:hover::before {
  opacity: 1;
}

.holy-grail-layout-gradient {
  background: linear-gradient(135deg, #1e293b, #3b82f6);
}

.holy-grail-layout-gradient-text {
  background: linear-gradient(135deg, #1e293b, #3b82f6);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.holy-grail-layout-frosted {
  backdrop-filter: blur(12px) saturate(180%);
  -webkit-backdrop-filter: blur(12px) saturate(180%);
  background: rgba(30, 41, 59, 0.08);
}

.holy-grail-layout-accent-corner {
  clip-path: polygon(0 0, 100% 0, 100% calc(100% - 2rem), calc(100% - 2rem) 100%, 0 100%);
}

.holy-grail-layout-animate-in {
  animation: holy-grail-layout-fade-in 0.5s ease-out both;
}
```

## 无障碍规范（Accessibility）

```json
{
  "overall": 51,
  "contrast": {
    "score": 43,
    "ratio": 5.67,
    "meetsAA": false,
    "meetsAAA": false,
    "pairs": [
      {
        "fg": "#1e293b",
        "bg": "#f1f5f9",
        "ratio": 13.35,
        "aa": true,
        "aaa": true,
        "context": "Text on background"
      },
      {
        "fg": "#4b5563",
        "bg": "#f1f5f9",
        "ratio": 6.9,
        "aa": true,
        "aaa": false,
        "context": "Secondary text on background"
      },
      {
        "fg": "#9ca3af",
        "bg": "#f1f5f9",
        "ratio": 2.32,
        "aa": false,
        "aaa": false,
        "context": "Muted text on background"
      },
      {
        "fg": "#1e293b",
        "bg": "#ffffff",
        "ratio": 14.63,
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
        "bg": "#3b82f6",
        "ratio": 3.68,
        "aa": false,
        "aaa": false,
        "context": "Button primary"
      },
      {
        "fg": "#1e293b",
        "bg": "#3b82f6",
        "ratio": 3.98,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 1"
      },
      {
        "fg": "#4b5563",
        "bg": "#3b82f6",
        "ratio": 2.05,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 1"
      },
      {
        "fg": "#1e293b",
        "bg": "#10b981",
        "ratio": 5.77,
        "aa": true,
        "aaa": false,
        "context": "Text on accent 2"
      },
      {
        "fg": "#4b5563",
        "bg": "#10b981",
        "ratio": 2.98,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 2"
      },
      {
        "fg": "#1e293b",
        "bg": "#f59e0b",
        "ratio": 6.81,
        "aa": true,
        "aaa": false,
        "context": "Text on accent 3"
      },
      {
        "fg": "#4b5563",
        "bg": "#f59e0b",
        "ratio": 3.52,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 3"
      },
      {
        "fg": "#1e293b",
        "bg": "#ef4444",
        "ratio": 3.89,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 4"
      },
      {
        "fg": "#4b5563",
        "bg": "#ef4444",
        "ratio": 2.01,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 4"
      }
    ]
  },
  "readability": {
    "score": 68,
    "fontSize": "text-sm md:text-base",
    "fontWeight": "font-semibold tracking-tight",
    "lineHeight": "not-evaluated"
  },
  "grade": "D"
}
```
