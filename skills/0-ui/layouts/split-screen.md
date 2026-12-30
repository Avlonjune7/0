# Split Screen（分屏布局）

- **Slug**: `split-screen`
- **类型**: layout · **分类**: modern
- **关键词**: 分屏、对比、左右布局、对称、品牌、展示

## 布局与用途

适合图文对照、登录或双选项。宽屏左右并排，等分或按内容设置比例。窄屏按阅读顺序堆叠，保留两个面板的关联。

## 响应式与比例

示例 CSS 默认单列，视觉面板在前。宽度达到 1024px 后分屏。若项目用 `md:` 提前切换，复核两侧最小可用宽度。

| 场景 | 实现示例 |
| --- | --- |
| 两侧同等重要 | `grid grid-cols-1 lg:grid-cols-2`，宽屏 50/50 |
| 突出主面板 | `grid-cols-1 lg:grid-cols-[60fr_40fr]`，也可反向分配 |
| 内容长度悬殊 | 宽屏一侧 `sticky top-0`，另一侧正常滚动。窄屏解除固定，避免遮挡 |

## 内容与交互

- 视觉面板用互补的图片、颜色或视频铺满，居中放少量文字。内容面板用 `p-8 lg:p-16` 留白，文字左对齐。面板最小高度可用 `min-h-[50vh] lg:min-h-screen`。
- 悬停一侧时可轻降另一侧饱和度，或短暂强调分界线。按钮可快速黑白反色。正文位置和字号保持稳定，避免用位移或缩放干扰阅读。

## 完整 Design Tokens

```json
{
  "border": {
    "width": "border-0",
    "color": "border-zinc-300",
    "radius": "rounded-none",
    "style": "border-solid"
  },
  "shadow": {
    "sm": "shadow-none",
    "md": "shadow-none",
    "lg": "shadow-none",
    "none": "shadow-none",
    "hover": "shadow-none",
    "focus": "shadow-none",
    "colored": {}
  },
  "interaction": {
    "transition": "transition-all duration-500",
    "active": "active:scale-95",
    "hoverOpacity": "hover:opacity-90"
  },
  "typography": {
    "heading": "font-bold tracking-tight",
    "body": "font-sans",
    "mono": "font-mono",
    "sizes": {
      "hero": "text-4xl md:text-6xl lg:text-7xl",
      "h1": "text-3xl md:text-5xl",
      "h2": "text-2xl md:text-4xl",
      "h3": "text-xl md:text-2xl",
      "body": "text-base md:text-lg",
      "small": "text-sm"
    }
  },
  "spacing": {
    "section": "py-0",
    "container": "px-8 md:px-12 lg:px-16",
    "card": "p-8 lg:p-16",
    "gap": {
      "sm": "gap-2 md:gap-4",
      "md": "gap-4 md:gap-6",
      "lg": "gap-6 md:gap-8"
    }
  },
  "colors": {
    "background": {
      "primary": "bg-black",
      "secondary": "bg-white",
      "accent": [
        "bg-[#ff4757]",
        "bg-[#2ed573]",
        "bg-[#1e90ff]",
        "bg-[#ffa502]"
      ]
    },
    "text": {
      "primary": "text-white",
      "secondary": "text-zinc-900",
      "muted": "text-zinc-500"
    },
    "button": {
      "primary": "bg-black text-white",
      "secondary": "bg-white text-black border-2 border-black"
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
      "^rounded-(?!none)",
      "^shadow-(?!none)"
    ],
    "reasons": {
      "rounded-lg": "Split Screen uses sharp edges for strong visual dividers",
      "shadow-lg": "Split Screen relies on contrast between panels, not shadows"
    }
  },
  "required": {
    "button": [
      "font-semibold",
      "transition-colors"
    ],
    "card": [
      "flex",
      "flex-col",
      "justify-center"
    ],
    "input": [
      "bg-transparent",
      "border-b-2",
      "border-zinc-300",
      "text-lg",
      "focus:outline-none",
      "focus:border-black",
      "transition-colors"
    ]
  }
}
```

## 完整全局 CSS

```css
/* Split Screen Global Styles */

/* Base split container */
.split-screen {
  display: grid;
  grid-template-columns: 1fr;
  min-height: 100vh;
}

@media (min-width: 1024px) {
  .split-screen {
    grid-template-columns: 1fr 1fr;
  }
}

/* Ratio variants */
.split-screen-60-40 {
  grid-template-columns: 1fr;
}

@media (min-width: 1024px) {
  .split-screen-60-40 {
    grid-template-columns: 60fr 40fr;
  }
}

.split-screen-40-60 {
  grid-template-columns: 1fr;
}

@media (min-width: 1024px) {
  .split-screen-40-60 {
    grid-template-columns: 40fr 60fr;
  }
}

/* Panel styles */
.split-panel {
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: 2rem;
}

@media (min-width: 1024px) {
  .split-panel {
    padding: 4rem;
  }
}

/* Sticky scroll effect */
.split-sticky {
  position: sticky;
  top: 0;
  height: 100vh;
}

/* Diagonal split */
.split-diagonal {
  clip-path: polygon(0 0, 100% 0, 85% 100%, 0 100%);
}

@media (min-width: 1024px) {
  .split-diagonal {
    clip-path: polygon(0 0, 100% 0, 85% 100%, 0 100%);
  }
}

/* Hover reveal effect */
.split-hover-left:hover ~ .split-hover-right {
  flex: 0.3;
}

.split-hover-right:hover {
  flex: 0.7;
}

.split-hover-left, .split-hover-right {
  flex: 0.5;
  transition: flex 0.5s ease;
}
/* Split Screen Design Tokens */
:root {
  --split-screen-primary: #0f0f0f;
  --split-screen-secondary: #ffffff;
  --split-screen-accent: #ff4757;
  --split-screen-glow: rgba(15, 15, 15, 0.3);
}

@keyframes split-screen-fade-in {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes split-screen-pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}

.split-screen-card {
  position: relative;
  overflow: hidden;
}

.split-screen-card::before {
  content: "";
  position: absolute;
  inset: 0;
  opacity: 0;
  transition: opacity 0.3s ease;
  background: linear-gradient(135deg, rgba(15, 15, 15, 0.05), transparent);
  pointer-events: none;
}

.split-screen-card:hover::before {
  opacity: 1;
}

.split-screen-gradient {
  background: linear-gradient(135deg, #0f0f0f, #ff4757);
}

.split-screen-gradient-text {
  background: linear-gradient(135deg, #0f0f0f, #ff4757);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.split-screen-frosted {
  backdrop-filter: blur(12px) saturate(180%);
  -webkit-backdrop-filter: blur(12px) saturate(180%);
  background: rgba(15, 15, 15, 0.08);
}

.split-screen-animate-in {
  animation: split-screen-fade-in 0.5s ease-out both;
}
```

## 无障碍规范（Accessibility）

```json
{
  "overall": 65,
  "contrast": {
    "score": 57,
    "ratio": 7.79,
    "meetsAA": false,
    "meetsAAA": false,
    "pairs": [
      {
        "fg": "#ffffff",
        "bg": "#000000",
        "ratio": 21,
        "aa": true,
        "aaa": true,
        "context": "Text on background"
      },
      {
        "fg": "#18181b",
        "bg": "#000000",
        "ratio": 1.19,
        "aa": false,
        "aaa": false,
        "context": "Secondary text on background"
      },
      {
        "fg": "#ffffff",
        "bg": "#ffffff",
        "ratio": 1,
        "aa": false,
        "aaa": false,
        "context": "Text on secondary background"
      },
      {
        "fg": "#18181b",
        "bg": "#ffffff",
        "ratio": 17.72,
        "aa": true,
        "aaa": true,
        "context": "Secondary text on secondary"
      },
      {
        "fg": "#ffffff",
        "bg": "#000000",
        "ratio": 21,
        "aa": true,
        "aaa": true,
        "context": "Button primary"
      },
      {
        "fg": "#ffffff",
        "bg": "#ff4757",
        "ratio": 3.34,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 1"
      },
      {
        "fg": "#18181b",
        "bg": "#ff4757",
        "ratio": 5.31,
        "aa": true,
        "aaa": false,
        "context": "Alt text on accent 1"
      },
      {
        "fg": "#ffffff",
        "bg": "#2ed573",
        "ratio": 1.93,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 2"
      },
      {
        "fg": "#18181b",
        "bg": "#2ed573",
        "ratio": 9.18,
        "aa": true,
        "aaa": true,
        "context": "Alt text on accent 2"
      },
      {
        "fg": "#ffffff",
        "bg": "#1e90ff",
        "ratio": 3.24,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 3"
      },
      {
        "fg": "#18181b",
        "bg": "#1e90ff",
        "ratio": 5.47,
        "aa": true,
        "aaa": false,
        "context": "Alt text on accent 3"
      },
      {
        "fg": "#ffffff",
        "bg": "#ffa502",
        "ratio": 1.97,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 4"
      },
      {
        "fg": "#18181b",
        "bg": "#ffa502",
        "ratio": 8.97,
        "aa": true,
        "aaa": true,
        "context": "Alt text on accent 4"
      }
    ]
  },
  "readability": {
    "score": 83,
    "fontSize": "text-base md:text-lg",
    "fontWeight": "font-bold tracking-tight",
    "lineHeight": "not-evaluated"
  },
  "grade": "C"
}
```
