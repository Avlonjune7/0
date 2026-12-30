# Fixed Sidebar（固定侧边栏布局）

- **Slug**: `sidebar-fixed`
- **类型**: layout · **分类**: modern
- **关键词**: 侧边栏、后台、管理、导航、仪表盘、应用

## 布局与用途

适合后台、文档和 SaaS 应用。固定侧栏，主内容独立滚动。当前导航项保持可见，窄屏将导航收为抽屉或菜单。

## 响应式

| 视口宽度 | 示例 CSS 的默认侧栏 | 正文左边距 |
| --- | --- | --- |
| 大于 1024px | 固定展开，宽 `16rem` | `16rem`，根字号 16px 时为 256px |
| 不超过 1024px | 抽屉收起，`translateX(-100%)` 移出视口 | `0` |

菜单按钮切换 `.sidebar.open`，打开时显示遮罩。桌面图标折叠态 `.sidebar-collapsed` 是另一种变体，使用时同步收窄正文留位，避免把折叠态留位带到窄屏。

## 导航与正文

- 从上到下可放品牌、搜索、可滚动的主导航、次要导航或设置、账户区。相关项分组，图标配文字，层级较多时用手风琴展开，收起时提供名称与提示。
- 固定定位时按侧栏宽度给正文留位，如 `w-64` 配 `ml-64` 或 `pl-64`。通常控制在 280px 内。长标签需要加宽到 `w-72`（288px）时，同步调整留位并验证正文可用宽度。改用 `sticky` 且已占据布局空间时避免重复留位。
- 正文顶部放页标题，下方为内容。检查长菜单可滚动，当前项与正文位置清晰。

## 交互示例

当前项用稳定的左侧强调线或加粗边界。悬停时可轻调颜色、右移图标（`translate-x-0.5`），过渡用 `duration-150`，避免弹跳或旋转。正文卡片可微抬升（`-translate-y-0.5`）并略增阴影。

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
      "body": "text-sm",
      "small": "text-xs"
    }
  },
  "spacing": {
    "section": "py-6 md:py-8",
    "container": "px-4 md:px-6 lg:px-8",
    "card": "p-4 md:p-6",
    "gap": {
      "sm": "gap-2 md:gap-3",
      "md": "gap-4 md:gap-6",
      "lg": "gap-6 md:gap-8"
    }
  },
  "colors": {
    "background": {
      "primary": "bg-zinc-50",
      "secondary": "bg-white",
      "accent": [
        "bg-blue-500",
        "bg-emerald-500",
        "bg-amber-500",
        "bg-red-500"
      ]
    },
    "text": {
      "primary": "text-zinc-900",
      "secondary": "text-zinc-600",
      "muted": "text-zinc-400"
    },
    "button": {
      "primary": "bg-blue-500 text-white",
      "secondary": "bg-zinc-100 text-zinc-700",
      "danger": "bg-red-500 text-white"
    }
  },
  "forbidden": {
    "classes": [
      "rounded-2xl",
      "rounded-3xl",
      "rounded-full",
      "shadow-2xl",
      "font-black",
      "font-extrabold",
      "text-4xl",
      "text-5xl",
      "text-6xl"
    ],
    "patterns": [
      "^rounded-(?:2xl|3xl|full)",
      "^shadow-2xl",
      "^text-[456]xl"
    ],
    "reasons": {
      "rounded-2xl": "Sidebar Fixed uses compact rounded-lg for functional UI elements",
      "shadow-2xl": "Sidebar Fixed uses subtle shadows for a clean dashboard feel",
      "text-5xl": "Sidebar Fixed uses compact typography appropriate for data-dense layouts"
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
      "border-zinc-200"
    ],
    "input": [
      "bg-zinc-100",
      "border-0",
      "rounded-lg",
      "text-sm",
      "focus:outline-none",
      "focus:ring-2",
      "focus:ring-blue-500/30"
    ]
  }
}
```

## 完整全局 CSS

```css
/* Fixed Sidebar Global Styles */

/* Sidebar base */
.sidebar {
  position: fixed;
  top: 0;
  left: 0;
  width: 16rem; /* 256px */
  height: 100vh;
  background: white;
  border-right: 1px solid #e2e8f0;
  display: flex;
  flex-direction: column;
  z-index: 40;
  transition: transform 0.3s ease;
}

/* Main content offset */
.main-content {
  margin-left: 16rem;
  min-height: 100vh;
}

/* Mobile sidebar hidden by default */
@media (max-width: 1024px) {
  .sidebar {
    transform: translateX(-100%);
  }

  .sidebar.open {
    transform: translateX(0);
  }

  .main-content {
    margin-left: 0;
  }
}

/* Sidebar overlay for mobile */
.sidebar-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
  z-index: 30;
  opacity: 0;
  visibility: hidden;
  transition: opacity 0.3s, visibility 0.3s;
}

.sidebar-overlay.visible {
  opacity: 1;
  visibility: visible;
}

/* Collapsed sidebar variant */
.sidebar-collapsed {
  width: 4rem; /* 64px */
}

.sidebar-collapsed .sidebar-label {
  display: none;
}

.sidebar-collapsed + .main-content {
  margin-left: 4rem;
}

/* Navigation item active state */
.nav-item {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.75rem 1rem;
  border-radius: 0.5rem;
  color: #64748b;
  transition: all 0.2s;
}

.nav-item:hover {
  background: #f1f5f9;
  color: #0f172a;
}

.nav-item.active {
  background: #eff6ff;
  color: #2563eb;
  font-weight: 500;
}
/* Fixed Sidebar Design Tokens */
:root {
  --sidebar-fixed-primary: #1e293b;
  --sidebar-fixed-secondary: #f8fafc;
  --sidebar-fixed-accent: #3b82f6;
  --sidebar-fixed-glow: rgba(30, 41, 59, 0.3);
}

@keyframes sidebar-fixed-fade-in {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes sidebar-fixed-pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}

.sidebar-fixed-card {
  position: relative;
  overflow: hidden;
}

.sidebar-fixed-card::before {
  content: "";
  position: absolute;
  inset: 0;
  opacity: 0;
  transition: opacity 0.3s ease;
  background: linear-gradient(135deg, rgba(30, 41, 59, 0.05), transparent);
  pointer-events: none;
}

.sidebar-fixed-card:hover::before {
  opacity: 1;
}

.sidebar-fixed-gradient {
  background: linear-gradient(135deg, #1e293b, #3b82f6);
}

.sidebar-fixed-gradient-text {
  background: linear-gradient(135deg, #1e293b, #3b82f6);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.sidebar-fixed-frosted {
  backdrop-filter: blur(12px) saturate(180%);
  -webkit-backdrop-filter: blur(12px) saturate(180%);
  background: rgba(30, 41, 59, 0.08);
}

.sidebar-fixed-accent-corner {
  clip-path: polygon(0 0, 100% 0, 100% calc(100% - 2rem), calc(100% - 2rem) 100%, 0 100%);
}

.sidebar-fixed-animate-in {
  animation: sidebar-fixed-fade-in 0.5s ease-out both;
}
```

## 无障碍规范（Accessibility）

```json
{
  "overall": 69,
  "contrast": {
    "score": 73,
    "ratio": 7.69,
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
        "bg": "#3b82f6",
        "ratio": 3.68,
        "aa": false,
        "aaa": false,
        "context": "Button primary"
      },
      {
        "fg": "#18181b",
        "bg": "#3b82f6",
        "ratio": 4.82,
        "aa": true,
        "aaa": false,
        "context": "Text on accent 1"
      },
      {
        "fg": "#18181b",
        "bg": "#10b981",
        "ratio": 6.98,
        "aa": true,
        "aaa": false,
        "context": "Text on accent 2"
      },
      {
        "fg": "#18181b",
        "bg": "#f59e0b",
        "ratio": 8.25,
        "aa": true,
        "aaa": true,
        "context": "Text on accent 3"
      },
      {
        "fg": "#18181b",
        "bg": "#ef4444",
        "ratio": 4.71,
        "aa": true,
        "aaa": false,
        "context": "Text on accent 4"
      }
    ]
  },
  "readability": {
    "score": 58,
    "fontSize": "text-sm",
    "fontWeight": "font-semibold tracking-tight",
    "lineHeight": "not-evaluated"
  },
  "grade": "C"
}
```
