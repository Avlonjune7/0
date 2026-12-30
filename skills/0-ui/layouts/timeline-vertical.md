# Vertical Timeline（垂直时间线布局）

- **Slug**: `timeline-vertical`
- **类型**: layout · **分类**: minimal
- **关键词**: 时间线、历程、里程碑、流程、步骤、进度

## 布局与用途

适合历史进程、项目里程碑、经历或流程。连接线串起有时间或序号的节点，宽屏可左右交替，窄屏单侧排列。

## 响应式

默认单侧排列，左侧连线，卡片占满内容区。示例 CSS 在宽度达到 768px 且启用 `timeline-alternating` 时将连线移到中间，两侧卡片各占一半，按顺序交替排列。

## 节点与连线

- 容器相对定位，窄屏左侧留出连线空间。用绝对定位的伪元素或独立元素绘制 2px 浅色线。圆点统一尺寸（`w-4 h-4`），白色描边，圆心对齐连线。检查不同内容高度下连线不断开。
- 卡片依次放日期或序号、标题、简述和可选操作。时间与序号格式统一，长内容按需展开。用文字配合颜色标识状态。

## 交互示例

滚动时节点可依次淡入，当前节点可轻微脉动。悬停卡片时同步突出对应圆点，卡片可微抬升或沿水平轴向外移动（`translate-x`）。过渡用 `duration-200 ease-out`，焦点边框呼应主线颜色并保持清晰。

## 完整 Design Tokens

```json
{
  "border": {
    "width": "border",
    "color": "border-zinc-100",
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
    "transition": "transition-all duration-300",
    "active": "active:scale-95",
    "hoverTranslate": "hover:-translate-y-0.5"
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
    "section": "py-12 md:py-16 lg:py-20",
    "container": "px-4 md:px-6 lg:px-8",
    "card": "p-6",
    "gap": {
      "sm": "gap-4",
      "md": "gap-6 md:gap-8",
      "lg": "gap-8 md:gap-12"
    }
  },
  "colors": {
    "background": {
      "primary": "bg-slate-50",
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
      "rounded-none": "Timeline Vertical uses soft rounded corners (rounded-xl) for cards",
      "border-4": "Timeline Vertical uses subtle thin borders (border)",
      "shadow-2xl": "Timeline Vertical uses subtle shadows, not dramatic ones"
    }
  },
  "required": {
    "button": [
      "inline-flex",
      "items-center",
      "gap-2",
      "font-medium",
      "transition-colors"
    ],
    "card": [
      "bg-white",
      "rounded-xl",
      "border",
      "border-zinc-100"
    ],
    "input": [
      "border",
      "border-zinc-200",
      "rounded-lg",
      "text-slate-900",
      "focus:outline-none",
      "focus:ring-2",
      "focus:ring-blue-500/20",
      "focus:border-blue-500"
    ]
  }
}
```

## 完整全局 CSS

```css
/* Vertical Timeline Global Styles */

/* Timeline container */
.timeline {
  position: relative;
  padding-left: 2rem;
}

/* Central line */
.timeline::before {
  content: '';
  position: absolute;
  left: 0.5rem;
  top: 0;
  bottom: 0;
  width: 2px;
  background: #e2e8f0;
}

/* Timeline item */
.timeline-item {
  position: relative;
  padding-left: 2rem;
  padding-bottom: 2rem;
}

/* Node dot */
.timeline-item::before {
  content: '';
  position: absolute;
  left: -0.5rem;
  top: 0.5rem;
  width: 1rem;
  height: 1rem;
  border-radius: 50%;
  background: #3b82f6;
  border: 4px solid white;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

/* Alternating layout for desktop */
@media (min-width: 768px) {
  .timeline-alternating {
    padding-left: 0;
  }

  .timeline-alternating::before {
    left: 50%;
    transform: translateX(-50%);
  }

  .timeline-alternating .timeline-item {
    width: 50%;
    padding-left: 0;
    padding-right: 2rem;
  }

  .timeline-alternating .timeline-item:nth-child(even) {
    margin-left: 50%;
    padding-left: 2rem;
    padding-right: 0;
  }

  .timeline-alternating .timeline-item::before {
    left: auto;
    right: -0.5rem;
  }

  .timeline-alternating .timeline-item:nth-child(even)::before {
    left: -0.5rem;
    right: auto;
  }
}

/* Scroll animation */
.timeline-item {
  opacity: 0;
  transform: translateY(20px);
  transition: opacity 0.5s ease, transform 0.5s ease;
}

.timeline-item.in-view {
  opacity: 1;
  transform: translateY(0);
}

/* Node color variants */
.timeline-item[data-status="complete"]::before {
  background: #10b981;
}

.timeline-item[data-status="current"]::before {
  background: #3b82f6;
  box-shadow: 0 0 0 4px rgba(59, 130, 246, 0.2);
}

.timeline-item[data-status="upcoming"]::before {
  background: #d1d5db;
}
/* Vertical Timeline Design Tokens */
:root {
  --timeline-vertical-primary: #1e293b;
  --timeline-vertical-secondary: #f8fafc;
  --timeline-vertical-accent: #3b82f6;
  --timeline-vertical-glow: rgba(30, 41, 59, 0.3);
}

@keyframes timeline-vertical-fade-in {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes timeline-vertical-pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}

.timeline-vertical-gradient {
  background: linear-gradient(135deg, #1e293b, #3b82f6);
}

.timeline-vertical-gradient-text {
  background: linear-gradient(135deg, #1e293b, #3b82f6);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.timeline-vertical-frosted {
  backdrop-filter: blur(12px) saturate(180%);
  -webkit-backdrop-filter: blur(12px) saturate(180%);
  background: rgba(30, 41, 59, 0.08);
}

.timeline-vertical-accent-corner {
  clip-path: polygon(0 0, 100% 0, 100% calc(100% - 2rem), calc(100% - 2rem) 100%, 0 100%);
}

.timeline-vertical-animate-in {
  animation: timeline-vertical-fade-in 0.5s ease-out both;
}
```

## 无障碍规范（Accessibility）

```json
{
  "overall": 74,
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
    "score": 77,
    "fontSize": "text-sm md:text-base",
    "fontWeight": "font-semibold tracking-tight",
    "lineHeight": "not-evaluated"
  },
  "grade": "C"
}
```
