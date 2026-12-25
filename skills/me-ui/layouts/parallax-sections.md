# Parallax Sections（视差滚动）

- **Slug**: `parallax-sections`
- **类型**: layout · **分类**: modern
- **关键词**: 视差、滚动、深度、层次、沉浸、固定背景、全屏

## 布局与用途

适合品牌故事和产品展示。每段有独立背景层，前景随滚动推进。窄屏和减少动态效果模式下保留内容顺序，弱化或关闭视差。

## 场景与响应式

- 各区块用 `min-h-screen` 保持节奏。固定背景可用 `bg-fixed bg-cover bg-center`，需要分段停留时可用 `sticky top-0`。固定导航可加 `backdrop-blur-lg`。限制视差层数，实测滚动流畅度。
- 内容限宽 `max-w-6xl mx-auto`，区块 `py-16 md:py-24`，卡片 `p-6 md:p-8`，间距 `gap-6 md:gap-8`。减少单屏文字密度，在复杂背景上用 `bg-white/90` 或 `bg-black/40` 配合 `backdrop-blur`，按最不利背景检查文字对比度。
- 窄屏纵排，宽屏可横排（`flex-col md:flex-row`），标题用 `text-3xl md:text-5xl`，触控目标至少 44px。关闭视差时检查内容可见性和焦点顺序。

## 动效示例

背景已有位移时，前景卡片以透明度、模糊或渐变扫光表现景深，按下时调整明暗。区块间用渐变或模糊过渡，示例时长 500–700ms。避免突然缩放和大幅上下移动。

## 完整 Design Tokens

```json
{
  "border": {
    "width": "border",
    "color": "border-white/20",
    "radius": "rounded-2xl",
    "style": "border-solid"
  },
  "shadow": {
    "sm": "shadow-lg",
    "md": "shadow-xl",
    "lg": "shadow-2xl",
    "none": "shadow-none",
    "hover": "hover:shadow-2xl",
    "focus": "focus:shadow-xl",
    "colored": {}
  },
  "interaction": {
    "transition": "transition-all duration-300",
    "active": "active:scale-95",
    "hoverOpacity": "hover:opacity-100"
  },
  "typography": {
    "heading": "font-bold tracking-tight",
    "body": "font-sans leading-relaxed",
    "mono": "font-mono",
    "sizes": {
      "hero": "text-6xl md:text-8xl",
      "h1": "text-5xl md:text-7xl",
      "h2": "text-4xl md:text-5xl",
      "h3": "text-2xl md:text-3xl",
      "body": "text-lg md:text-xl",
      "small": "text-sm"
    }
  },
  "spacing": {
    "section": "py-0",
    "container": "px-6 md:px-12",
    "card": "p-8 md:p-12",
    "gap": {
      "sm": "gap-4",
      "md": "gap-8",
      "lg": "gap-12"
    }
  },
  "colors": {
    "background": {
      "primary": "bg-[#1e3a5f]",
      "secondary": "bg-white/90",
      "accent": [
        "bg-[#3b82f6]",
        "bg-[#93c5fd]",
        "bg-[#0ea5e9]"
      ]
    },
    "text": {
      "primary": "text-white",
      "secondary": "text-[#1e3a5f]",
      "muted": "text-white/60"
    },
    "button": {
      "primary": "bg-white/20 backdrop-blur-md text-white border border-white/30",
      "secondary": "bg-[#1e3a5f] text-white",
      "danger": "bg-red-500/80 backdrop-blur-md text-white"
    }
  },
  "forbidden": {
    "classes": [
      "bg-scroll",
      "rounded-none",
      "shadow-none"
    ],
    "patterns": [
      "^bg-scroll"
    ],
    "reasons": {
      "bg-scroll": "Parallax Sections requires fixed backgrounds for depth effect"
    }
  },
  "required": {
    "button": [
      "backdrop-blur-md",
      "rounded-full"
    ],
    "card": [
      "backdrop-blur-sm",
      "rounded-2xl"
    ],
    "input": [
      "backdrop-blur-md",
      "rounded-full"
    ]
  }
}
```

## 完整全局 CSS

```css
/* Parallax Sections 全局样式 */
.parallax-sections {
  --ps-primary: #1e3a5f;
  --ps-light: #93c5fd;
  --ps-accent: #3b82f6;
}

.parallax-section {
  background-attachment: fixed;
  background-size: cover;
  background-position: center;
}
@keyframes parallax-sections-fade-in {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes parallax-sections-pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}

.parallax-sections-card {
  position: relative;
  overflow: hidden;
}

.parallax-sections-card::before {
  content: "";
  position: absolute;
  inset: 0;
  opacity: 0;
  transition: opacity 0.3s ease;
  background: linear-gradient(135deg, rgba(30, 58, 95, 0.05), transparent);
  pointer-events: none;
}

.parallax-sections-card:hover::before {
  opacity: 1;
}

.parallax-sections-gradient {
  background: linear-gradient(135deg, #1e3a5f, #3b82f6);
}

.parallax-sections-gradient-text {
  background: linear-gradient(135deg, #1e3a5f, #3b82f6);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.parallax-sections-frosted {
  backdrop-filter: blur(12px) saturate(180%);
  -webkit-backdrop-filter: blur(12px) saturate(180%);
  background: rgba(30, 58, 95, 0.08);
}

.parallax-sections-accent-corner {
  clip-path: polygon(0 0, 100% 0, 100% calc(100% - 2rem), calc(100% - 2rem) 100%, 0 100%);
}

.parallax-sections-animate-in {
  animation: parallax-sections-fade-in 0.5s ease-out both;
}
```

## 无障碍规范（Accessibility）

```json
{
  "overall": 44,
  "contrast": {
    "score": 27,
    "ratio": 4.3,
    "meetsAA": false,
    "meetsAAA": false,
    "pairs": [
      {
        "fg": "#ffffff",
        "bg": "#1e3a5f",
        "ratio": 11.5,
        "aa": true,
        "aaa": true,
        "context": "Text on background"
      },
      {
        "fg": "#1e3a5f",
        "bg": "#1e3a5f",
        "ratio": 1,
        "aa": false,
        "aaa": false,
        "context": "Secondary text on background"
      },
      {
        "fg": "#ffffff",
        "bg": "#3b82f6",
        "ratio": 3.68,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 1"
      },
      {
        "fg": "#1e3a5f",
        "bg": "#3b82f6",
        "ratio": 3.13,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 1"
      },
      {
        "fg": "#ffffff",
        "bg": "#93c5fd",
        "ratio": 1.8,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 2"
      },
      {
        "fg": "#1e3a5f",
        "bg": "#93c5fd",
        "ratio": 6.38,
        "aa": true,
        "aaa": false,
        "context": "Alt text on accent 2"
      },
      {
        "fg": "#ffffff",
        "bg": "#0ea5e9",
        "ratio": 2.77,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 3"
      },
      {
        "fg": "#1e3a5f",
        "bg": "#0ea5e9",
        "ratio": 4.15,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 3"
      }
    ]
  },
  "readability": {
    "score": 83,
    "fontSize": "text-lg md:text-xl",
    "fontWeight": "font-bold tracking-tight",
    "lineHeight": "not-evaluated"
  },
  "grade": "D"
}
```
