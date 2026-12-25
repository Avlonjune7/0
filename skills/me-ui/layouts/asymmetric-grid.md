# Asymmetric Grid（非对称网格）

- **Slug**: `asymmetric-grid`
- **类型**: layout · **分类**: modern
- **关键词**: 非对称、网格、不规则、动态、张力、重叠、创意

## 布局与用途

适合创意作品集、展览和品牌展示。用不等宽的行列、跨格内容和留白形成主次，让图片局部越界。缩窄时先保证内容可读，重叠元素仍可操作。

## 排布与响应式

- 用 `grid-template-columns` 定义不等宽轨道。可从 12 列起步，重点内容跨格（`col-span-2 row-span-3`），局部用负位移和 `z-index` 形成重叠。用字号和留白区分主次。
- 窄屏纵排，较宽时横排（`flex-col md:flex-row`）。示例标题用 `text-3xl md:text-5xl`，交互目标至少 44px。逐档检查文字遮挡、焦点与触控范围。
- 内容限宽 `max-w-6xl mx-auto`，区块 `py-16 md:py-24`，卡片 `p-6 md:p-8`，间距 `gap-6 md:gap-8`。

## 动效示例

悬停时将卡片置顶并放大（`z-50 scale-105`），配硬边阴影 `shadow-[8px_8px_0px_color]`。标题、标签和描述可用不同位移和 `delay-75`、`delay-100` 错开。过渡用 `ease-out`，控制在 200–300ms。按下时取消位移和阴影，减少动态效果时关闭位移和缩放。

## 完整 Design Tokens

```json
{
  "border": {
    "width": "border-2",
    "color": "border-[#0f0f0f]",
    "radius": "rounded-none",
    "style": "border-solid"
  },
  "shadow": {
    "sm": "shadow-none",
    "md": "shadow-[4px_4px_0px_#0f0f0f]",
    "lg": "shadow-[8px_8px_0px_#ff3366]",
    "none": "shadow-none",
    "hover": "hover:shadow-[4px_4px_0px_#ff3366]",
    "focus": "focus:shadow-[4px_4px_0px_#00d4ff]",
    "colored": {}
  },
  "interaction": {
    "transition": "transition-all duration-200",
    "active": "active:scale-95",
    "hoverOpacity": "hover:opacity-100"
  },
  "typography": {
    "heading": "font-bold tracking-tight",
    "body": "font-sans",
    "mono": "font-mono uppercase tracking-widest",
    "sizes": {
      "hero": "text-7xl md:text-9xl",
      "h1": "text-5xl md:text-7xl",
      "h2": "text-3xl md:text-5xl",
      "h3": "text-xl md:text-2xl",
      "body": "text-base",
      "small": "text-xs uppercase tracking-widest"
    }
  },
  "spacing": {
    "section": "py-16 md:py-24",
    "container": "px-6 md:px-12",
    "card": "p-6 md:p-10",
    "gap": {
      "sm": "gap-2",
      "md": "gap-4",
      "lg": "gap-8"
    }
  },
  "colors": {
    "background": {
      "primary": "bg-white",
      "secondary": "bg-[#0f0f0f]",
      "accent": [
        "bg-[#ff3366]",
        "bg-[#00d4ff]",
        "bg-[#ffcc00]"
      ]
    },
    "text": {
      "primary": "text-[#0f0f0f]",
      "secondary": "text-white",
      "muted": "text-gray-500"
    },
    "button": {
      "primary": "bg-[#0f0f0f] text-white",
      "secondary": "bg-white text-[#0f0f0f] border-2 border-[#0f0f0f]",
      "danger": "bg-[#ff3366] text-white"
    }
  },
  "forbidden": {
    "classes": [
      "rounded-lg",
      "rounded-xl",
      "rounded-2xl",
      "rounded-full",
      "shadow-sm",
      "shadow-md",
      "shadow-lg",
      "shadow-xl"
    ],
    "patterns": [
      "^rounded-(?:lg|xl|2xl|full)",
      "^shadow-(?:sm|md|lg|xl)"
    ],
    "reasons": {
      "rounded-lg": "Asymmetric Grid uses sharp edges only",
      "shadow-sm": "Asymmetric Grid uses offset shadows, not soft shadows"
    }
  },
  "required": {
    "button": [
      "font-bold",
      "uppercase",
      "tracking-widest"
    ],
    "card": [
      "border-2",
      "border-[#0f0f0f]"
    ],
    "input": [
      "border-2",
      "border-[#0f0f0f]"
    ]
  }
}
```

## 完整全局 CSS

```css
/* Asymmetric Grid 全局样式 */
.asymmetric-grid {
  --ag-black: #0f0f0f;
  --ag-accent: #ff3366;
  --ag-secondary: #00d4ff;
  --ag-tertiary: #ffcc00;
}

/* 硬边阴影弹出 */
.ag-pop {
  transition: transform 0.2s ease-out, box-shadow 0.2s ease-out;
}

.ag-pop:hover {
  transform: translate(-4px, -4px);
  box-shadow: 8px 8px 0 var(--ag-accent);
}

.ag-pop:active {
  transform: translate(0, 0);
  box-shadow: none;
}
@keyframes asymmetric-grid-fade-in {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes asymmetric-grid-pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}

.asymmetric-grid-card {
  position: relative;
  overflow: hidden;
}

.asymmetric-grid-card::before {
  content: "";
  position: absolute;
  inset: 0;
  opacity: 0;
  transition: opacity 0.3s ease;
  background: linear-gradient(135deg, rgba(15, 15, 15, 0.05), transparent);
  pointer-events: none;
}

.asymmetric-grid-card:hover::before {
  opacity: 1;
}

.asymmetric-grid-gradient {
  background: linear-gradient(135deg, #0f0f0f, #ff3366);
}

.asymmetric-grid-gradient-text {
  background: linear-gradient(135deg, #0f0f0f, #ff3366);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.asymmetric-grid-frosted {
  backdrop-filter: blur(12px) saturate(180%);
  -webkit-backdrop-filter: blur(12px) saturate(180%);
  background: rgba(15, 15, 15, 0.08);
}

.asymmetric-grid-accent-corner {
  clip-path: polygon(0 0, 100% 0, 100% calc(100% - 2rem), calc(100% - 2rem) 100%, 0 100%);
}

.asymmetric-grid-animate-in {
  animation: asymmetric-grid-fade-in 0.5s ease-out both;
}
```

## 无障碍规范（Accessibility）

```json
{
  "overall": 69,
  "contrast": {
    "score": 60,
    "ratio": 8.34,
    "meetsAA": false,
    "meetsAAA": false,
    "pairs": [
      {
        "fg": "#0f0f0f",
        "bg": "#ffffff",
        "ratio": 19.17,
        "aa": true,
        "aaa": true,
        "context": "Text on background"
      },
      {
        "fg": "#ffffff",
        "bg": "#ffffff",
        "ratio": 1,
        "aa": false,
        "aaa": false,
        "context": "Secondary text on background"
      },
      {
        "fg": "#6b7280",
        "bg": "#ffffff",
        "ratio": 4.83,
        "aa": true,
        "aaa": false,
        "context": "Muted text on background"
      },
      {
        "fg": "#0f0f0f",
        "bg": "#0f0f0f",
        "ratio": 1,
        "aa": false,
        "aaa": false,
        "context": "Text on secondary background"
      },
      {
        "fg": "#ffffff",
        "bg": "#0f0f0f",
        "ratio": 19.17,
        "aa": true,
        "aaa": true,
        "context": "Secondary text on secondary"
      },
      {
        "fg": "#ffffff",
        "bg": "#0f0f0f",
        "ratio": 19.17,
        "aa": true,
        "aaa": true,
        "context": "Button primary"
      },
      {
        "fg": "#0f0f0f",
        "bg": "#ff3366",
        "ratio": 5.4,
        "aa": true,
        "aaa": false,
        "context": "Text on accent 1"
      },
      {
        "fg": "#ffffff",
        "bg": "#ff3366",
        "ratio": 3.55,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 1"
      },
      {
        "fg": "#0f0f0f",
        "bg": "#00d4ff",
        "ratio": 10.83,
        "aa": true,
        "aaa": true,
        "context": "Text on accent 2"
      },
      {
        "fg": "#ffffff",
        "bg": "#00d4ff",
        "ratio": 1.77,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 2"
      },
      {
        "fg": "#0f0f0f",
        "bg": "#ffcc00",
        "ratio": 12.68,
        "aa": true,
        "aaa": true,
        "context": "Text on accent 3"
      },
      {
        "fg": "#ffffff",
        "bg": "#ffcc00",
        "ratio": 1.51,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 3"
      }
    ]
  },
  "readability": {
    "score": 90,
    "fontSize": "text-base",
    "fontWeight": "font-bold tracking-tight",
    "lineHeight": "not-evaluated"
  },
  "grade": "C"
}
```
