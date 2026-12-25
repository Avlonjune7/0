# Z-Pattern Layout（Z型布局）

- **Slug**: `z-pattern-layout`
- **类型**: layout · **分类**: modern
- **关键词**: Z型、着陆页、营销、视觉引导、CTA、扫描路径

## 布局与用途

适合内容精简、行动明确的落地页。视线从左上到右上，斜向左下再到右下。在路径末端放主要操作，窄屏按同样优先级纵向排列。

## 阅读顺序

1. 顶行用 `flex justify-between`，左放品牌，右放导航或首要操作。
2. 对角线中部居中呈现核心价值，保留足够留白。
3. 末行左放信任标识或辅助信息，右放最终行动按钮。用对比色突出按钮，保证各行单独可读。

## 响应式

宽屏保持完整 Z 型路径，空间不足先缩小间距。示例 CSS 在宽度不超过 768px 时将顶部和底部操作区改为纵向排列，保留内容优先级。

## 交互示例

过渡用 `duration-200 ease-out`。特性卡片或输入区悬停时可用 `hover:-translate-y-1 hover:shadow-xl`，主要按钮可用 `hover:scale-[1.02]` 和品牌色光晕。浅色页面的输入框聚焦时可提亮至白色，保留可见的焦点环。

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
    "md": "shadow-md",
    "lg": "shadow-lg shadow-[#6366f1]/25",
    "none": "shadow-none",
    "hover": "hover:shadow-xl hover:shadow-[#6366f1]/30",
    "focus": "focus:shadow-md",
    "colored": {}
  },
  "interaction": {
    "transition": "transition-all duration-300",
    "active": "active:scale-95",
    "hoverTranslate": "hover:-translate-y-0.5"
  },
  "typography": {
    "heading": "font-bold tracking-tight",
    "body": "font-sans",
    "mono": "font-mono",
    "sizes": {
      "hero": "text-4xl md:text-5xl lg:text-6xl",
      "h1": "text-3xl md:text-4xl",
      "h2": "text-2xl md:text-3xl",
      "h3": "text-lg md:text-xl",
      "body": "text-base md:text-lg",
      "small": "text-sm"
    }
  },
  "spacing": {
    "section": "py-12 md:py-16 lg:py-20",
    "container": "px-4 md:px-6 lg:px-8",
    "card": "p-6 md:p-8",
    "gap": {
      "sm": "gap-3 md:gap-4",
      "md": "gap-4 md:gap-6",
      "lg": "gap-6 md:gap-10"
    }
  },
  "colors": {
    "background": {
      "primary": "bg-white",
      "secondary": "bg-gray-50",
      "accent": [
        "bg-[#6366f1]",
        "bg-[#06b6d4]",
        "bg-[#f59e0b]",
        "bg-[#ec4899]"
      ]
    },
    "text": {
      "primary": "text-[#0f172a]",
      "secondary": "text-gray-600",
      "muted": "text-gray-400"
    },
    "button": {
      "primary": "bg-[#6366f1] text-white shadow-lg shadow-[#6366f1]/25",
      "secondary": "bg-white text-[#0f172a] border border-gray-200"
    }
  },
  "forbidden": {
    "classes": [
      "rounded-none",
      "font-black",
      "border-4",
      "border-8"
    ],
    "patterns": [
      "^rounded-none$",
      "^border-[48]"
    ],
    "reasons": {
      "rounded-none": "Z-Pattern Layout uses soft rounding (rounded-xl) for modern appeal",
      "border-4": "Z-Pattern Layout uses subtle borders for clean, conversion-focused design"
    }
  },
  "required": {
    "button": [
      "rounded-xl",
      "font-semibold",
      "transition-all",
      "duration-300"
    ],
    "card": [
      "bg-white",
      "rounded-2xl",
      "shadow-sm",
      "border",
      "text-center"
    ],
    "input": [
      "bg-white",
      "border",
      "border-gray-200",
      "rounded-xl",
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
/* Z-Pattern Layout 全局样式 */

/* Z型布局容器 */
.z-layout {
  max-width: 1200px;
  margin: 0 auto;
}

/* Z的第一行：品牌 + 导航/CTA */
.z-top-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1rem 1.5rem;
}

/* Z的对角线区域：核心内容 */
.z-diagonal {
  text-align: center;
  padding: 5rem 1.5rem;
  max-width: 800px;
  margin: 0 auto;
}

/* Z的第二行：信任 + 最终CTA */
.z-bottom-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 2rem 1.5rem;
}

/* Z路径上的关键点 */
.z-point {
  position: relative;
}

.z-point::after {
  content: '';
  position: absolute;
  width: 8px;
  height: 8px;
  background: #6366f1;
  border-radius: 50%;
}

/* 响应式 */
@media (max-width: 768px) {
  .z-top-bar,
  .z-bottom-bar {
    flex-direction: column;
    gap: 1rem;
    text-align: center;
  }
  .z-diagonal {
    padding: 3rem 1.5rem;
  }
}
/* Z-Pattern Layout Design Tokens */
:root {
  --z-pattern-layout-primary: #0f172a;
  --z-pattern-layout-secondary: #ffffff;
  --z-pattern-layout-accent: #6366f1;
  --z-pattern-layout-glow: rgba(15, 23, 42, 0.3);
}

@keyframes z-pattern-layout-fade-in {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes z-pattern-layout-pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}

.z-pattern-layout-gradient {
  background: linear-gradient(135deg, #0f172a, #6366f1);
}

.z-pattern-layout-gradient-text {
  background: linear-gradient(135deg, #0f172a, #6366f1);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.z-pattern-layout-frosted {
  backdrop-filter: blur(12px) saturate(180%);
  -webkit-backdrop-filter: blur(12px) saturate(180%);
  background: rgba(15, 23, 42, 0.08);
}

.z-pattern-layout-accent-corner {
  clip-path: polygon(0 0, 100% 0, 100% calc(100% - 2rem), calc(100% - 2rem) 100%, 0 100%);
}

.z-pattern-layout-animate-in {
  animation: z-pattern-layout-fade-in 0.5s ease-out both;
}
```

## 无障碍规范（Accessibility）

```json
{
  "overall": 65,
  "contrast": {
    "score": 55,
    "ratio": 6.57,
    "meetsAA": false,
    "meetsAAA": false,
    "pairs": [
      {
        "fg": "#0f172a",
        "bg": "#ffffff",
        "ratio": 17.85,
        "aa": true,
        "aaa": true,
        "context": "Text on background"
      },
      {
        "fg": "#4b5563",
        "bg": "#ffffff",
        "ratio": 7.56,
        "aa": true,
        "aaa": true,
        "context": "Secondary text on background"
      },
      {
        "fg": "#9ca3af",
        "bg": "#ffffff",
        "ratio": 2.54,
        "aa": false,
        "aaa": false,
        "context": "Muted text on background"
      },
      {
        "fg": "#0f172a",
        "bg": "#f9fafb",
        "ratio": 17.08,
        "aa": true,
        "aaa": true,
        "context": "Text on secondary background"
      },
      {
        "fg": "#4b5563",
        "bg": "#f9fafb",
        "ratio": 7.23,
        "aa": true,
        "aaa": true,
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
        "fg": "#0f172a",
        "bg": "#6366f1",
        "ratio": 4,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 1"
      },
      {
        "fg": "#4b5563",
        "bg": "#6366f1",
        "ratio": 1.69,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 1"
      },
      {
        "fg": "#0f172a",
        "bg": "#06b6d4",
        "ratio": 7.35,
        "aa": true,
        "aaa": true,
        "context": "Text on accent 2"
      },
      {
        "fg": "#4b5563",
        "bg": "#06b6d4",
        "ratio": 3.11,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 2"
      },
      {
        "fg": "#0f172a",
        "bg": "#f59e0b",
        "ratio": 8.31,
        "aa": true,
        "aaa": true,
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
        "fg": "#0f172a",
        "bg": "#ec4899",
        "ratio": 5.06,
        "aa": true,
        "aaa": false,
        "context": "Text on accent 4"
      },
      {
        "fg": "#4b5563",
        "bg": "#ec4899",
        "ratio": 2.14,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 4"
      }
    ]
  },
  "readability": {
    "score": 87,
    "fontSize": "text-base md:text-lg",
    "fontWeight": "font-bold tracking-tight",
    "lineHeight": "not-evaluated"
  },
  "grade": "C"
}
```
