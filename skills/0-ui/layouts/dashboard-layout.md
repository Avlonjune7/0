# Dashboard Layout（仪表盘布局）

- **Slug**: `dashboard-layout`
- **类型**: layout · **分类**: modern
- **关键词**: 仪表盘、数据、面板、图表、监控、后台、分析

## 布局与用途

适合运营后台、分析和监控。侧栏导航，顶部放常用工具，主体按关键指标、趋势和明细分区。面板独立更新，给异常和常用操作留出位置。

## 响应式

| 屏宽 | 导航 | 关键指标（KPI） |
| --- | --- | --- |
| 大屏，大于 1024px | 显示侧栏 | 4 列，下接图表 |
| 中屏，大于 768px 且不超过 1024px | 显示侧栏 | 2 列 |
| 小屏，不超过 768px | 隐藏侧栏，另留导航入口 | 1 列 |

## 面板布局

- 顶部工具栏按需放搜索、通知与用户信息。侧栏可放图标和文字菜单，标出当前页面。
- 指标卡显示标签、数值和趋势，突出关键数字。用文字或图标说明增减，颜色按业务含义和项目规范选择。
- 主辅图表可按 2 ∶ 1 分配可用宽度，保持图表比例和面板间距一致。不要强制所有面板等大。检查加载、空状态与异常反馈。

## 样例样式

以下值仅说明这一版示例，沿用项目主题时无需照搬。

- 深色侧栏 `bg-gray-900 w-64`，当前项 `bg-white/10`，底部放用户信息。顶部用白色工具栏。
- 大屏指标网格 `grid grid-cols-4`。趋势示例用 `text-green-500` 表示增长、`text-red-500` 表示下降、`text-yellow-500` 表示平稳。
- 图表用三列网格，主图 `col-span-2`。按内容选 `aspect-video` 或 `aspect-square`。

## 示例动效与交互

悬停突出可操作的卡片或数据行（`hover:bg-gray-50`），指标可轻微上浮或用 `group-hover` 强调数字。按钮按下可用 `active:scale-[0.97]`，保留可见的焦点环。过渡示例为 `duration-150 ease-out`。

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
      "h3": "text-sm md:text-base",
      "body": "text-sm",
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
      "primary": "bg-[#f9fafb]",
      "secondary": "bg-white",
      "accent": [
        "bg-[#6366f1]",
        "bg-[#10b981]",
        "bg-[#f59e0b]",
        "bg-[#ef4444]"
      ]
    },
    "text": {
      "primary": "text-[#111827]",
      "secondary": "text-gray-500",
      "muted": "text-gray-400"
    },
    "button": {
      "primary": "bg-[#6366f1] text-white",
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
      "text-8xl",
      "rounded-3xl",
      "rounded-full"
    ],
    "patterns": [
      "^rounded-(?:none|3xl|full)",
      "^shadow-2xl",
      "^text-[5-8]xl"
    ],
    "reasons": {
      "rounded-none": "Dashboard Layout uses rounded-xl for a modern data panel aesthetic",
      "shadow-2xl": "Dashboard Layout uses minimal shadows to keep data focused",
      "text-6xl": "Dashboard Layout uses compact typography for data-dense screens",
      "rounded-full": "Dashboard Layout uses consistent rounded-xl panels, not pill shapes"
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
      "shadow-sm",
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
      "focus:ring-[#6366f1]/20",
      "focus:border-[#6366f1]",
      "transition-all"
    ]
  }
}
```

## 完整全局 CSS

```css
/* Dashboard Layout 全局样式 */

/* 仪表盘容器 */
.dashboard {
  display: flex;
  min-height: 100vh;
}

/* 侧边导航 */
.dashboard-sidebar {
  width: 256px;
  background: #111827;
  color: white;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
}

/* 主区域 */
.dashboard-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
}

/* 顶部工具栏 */
.dashboard-toolbar {
  background: white;
  border-bottom: 1px solid #e5e7eb;
  padding: 0.75rem 1.5rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

/* 内容区 */
.dashboard-content {
  flex: 1;
  padding: 1.5rem;
  background: #f9fafb;
}

/* KPI 卡片网格 */
.dashboard-kpi-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 1rem;
  margin-bottom: 1.5rem;
}

/* 图表网格 */
.dashboard-chart-grid {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 1rem;
}

/* KPI 卡片 */
.dashboard-kpi {
  background: white;
  border-radius: 12px;
  padding: 1rem;
  border: 1px solid #f3f4f6;
}

/* 状态颜色 */
.dashboard-up { color: #10b981; }
.dashboard-down { color: #ef4444; }
.dashboard-neutral { color: #f59e0b; }

/* 响应式 */
@media (max-width: 1024px) {
  .dashboard-kpi-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  .dashboard-chart-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .dashboard-sidebar {
    display: none;
  }
  .dashboard-kpi-grid {
    grid-template-columns: 1fr;
  }
}
/* Dashboard Layout Design Tokens */
:root {
  --dashboard-layout-primary: #111827;
  --dashboard-layout-secondary: #f9fafb;
  --dashboard-layout-accent: #6366f1;
  --dashboard-layout-glow: rgba(17, 24, 39, 0.3);
}

@keyframes dashboard-layout-fade-in {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes dashboard-layout-pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}

.dashboard-layout-card {
  position: relative;
  overflow: hidden;
}

.dashboard-layout-card::before {
  content: "";
  position: absolute;
  inset: 0;
  opacity: 0;
  transition: opacity 0.3s ease;
  background: linear-gradient(135deg, rgba(17, 24, 39, 0.05), transparent);
  pointer-events: none;
}

.dashboard-layout-card:hover::before {
  opacity: 1;
}

.dashboard-layout-gradient {
  background: linear-gradient(135deg, #111827, #6366f1);
}

.dashboard-layout-gradient-text {
  background: linear-gradient(135deg, #111827, #6366f1);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.dashboard-layout-frosted {
  backdrop-filter: blur(12px) saturate(180%);
  -webkit-backdrop-filter: blur(12px) saturate(180%);
  background: rgba(17, 24, 39, 0.08);
}

.dashboard-layout-accent-corner {
  clip-path: polygon(0 0, 100% 0, 100% calc(100% - 2rem), calc(100% - 2rem) 100%, 0 100%);
}

.dashboard-layout-animate-in {
  animation: dashboard-layout-fade-in 0.5s ease-out both;
}
```

## 无障碍规范（Accessibility）

```json
{
  "overall": 51,
  "contrast": {
    "score": 48,
    "ratio": 5.82,
    "meetsAA": false,
    "meetsAAA": false,
    "pairs": [
      {
        "fg": "#111827",
        "bg": "#f9fafb",
        "ratio": 16.98,
        "aa": true,
        "aaa": true,
        "context": "Text on background"
      },
      {
        "fg": "#6b7280",
        "bg": "#f9fafb",
        "ratio": 4.63,
        "aa": true,
        "aaa": false,
        "context": "Secondary text on background"
      },
      {
        "fg": "#9ca3af",
        "bg": "#f9fafb",
        "ratio": 2.43,
        "aa": false,
        "aaa": false,
        "context": "Muted text on background"
      },
      {
        "fg": "#111827",
        "bg": "#ffffff",
        "ratio": 17.74,
        "aa": true,
        "aaa": true,
        "context": "Text on secondary background"
      },
      {
        "fg": "#6b7280",
        "bg": "#ffffff",
        "ratio": 4.83,
        "aa": true,
        "aaa": false,
        "context": "Secondary text on secondary"
      },
      {
        "fg": "#ffffff",
        "bg": "#6366f1",
        "ratio": 4.47,
        "aa": false,
        "aaa": false,
        "context": "Button primary"
      },
      {
        "fg": "#111827",
        "bg": "#6366f1",
        "ratio": 3.97,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 1"
      },
      {
        "fg": "#6b7280",
        "bg": "#6366f1",
        "ratio": 1.08,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 1"
      },
      {
        "fg": "#111827",
        "bg": "#10b981",
        "ratio": 6.99,
        "aa": true,
        "aaa": false,
        "context": "Text on accent 2"
      },
      {
        "fg": "#6b7280",
        "bg": "#10b981",
        "ratio": 1.91,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 2"
      },
      {
        "fg": "#111827",
        "bg": "#f59e0b",
        "ratio": 8.26,
        "aa": true,
        "aaa": true,
        "context": "Text on accent 3"
      },
      {
        "fg": "#6b7280",
        "bg": "#f59e0b",
        "ratio": 2.25,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 3"
      },
      {
        "fg": "#111827",
        "bg": "#ef4444",
        "ratio": 4.71,
        "aa": true,
        "aaa": false,
        "context": "Text on accent 4"
      },
      {
        "fg": "#6b7280",
        "bg": "#ef4444",
        "ratio": 1.28,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 4"
      }
    ]
  },
  "readability": {
    "score": 58,
    "fontSize": "text-sm",
    "fontWeight": "font-semibold tracking-tight",
    "lineHeight": "not-evaluated"
  },
  "grade": "D"
}
```
