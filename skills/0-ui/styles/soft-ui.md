# Soft UI（柔和界面风）

- **Slug**: `soft-ui`
- **类型**: visual · **分类**: modern
- **关键词**: 柔和、圆润、友好、消费类、App、社交、生活服务
- **排版**: [本风格间距与字号](#完整-design-tokens) · [窄屏与触控示例](../references/engineering.md#通用排版示例)

## 适用场景与特征

温和友好的界面风格，柔和的阴影、圆润的边角、低饱和度的配色。适合消费类应用、社交产品、生活服务类 App。

Soft UI 设计风格强调友好、亲和、舒适的视觉体验，让用户感到放松和愉悦。

核心理念：
- 温和友好：通过柔和的阴影和圆角传达亲和力
- 低对比度：避免强烈对比，使用柔和的色彩过渡
- 触感设计：让界面元素看起来可以触摸
- 情感连接：通过设计传达温暖和关怀

## 实现要点

- 使用 rounded-2xl 或 rounded-3xl 作为主要圆角
- 使用 shadow-lg 或 shadow-xl 配合透明度 shadow-[accent]/20
- 背景使用浅色调 bg-slate-50, bg-gray-50
- 使用低饱和度的主色调
- 按钮使用 hover:shadow-xl hover:-translate-y-0.5 的悬浮效果
- 卡片间使用 gap-6 或 gap-8 的宽松间距
- 图标使用圆形背景 rounded-full bg-[color]/10

## 注意事项

- 避免使用尖锐边角 rounded-none
- 避免使用纯黑色 #000000
- 避免使用高饱和度的纯色
- 避免使用硬边框 border-black
- 避免使用硬阴影（无模糊的阴影）
- 避免元素间距过于紧凑

COLOR RULES:
- Primary: Indigo/Purple tones (indigo-500)
- Background: Slate/Gray soft (slate-50, gray-50)
- Text: Gray-800 for headings, gray-500 for body
- Shadows: Always with color tint and opacity

SPACING:
- Card padding: p-6 md:p-8
- Section padding: py-16 md:py-24
- Gap: gap-6 md:gap-8

## 动效与交互示例

- Cloud Float: hover 以上浮加阴影扩散为主，阴影保持彩色且柔和，避免脏灰硬影。
- Pillow Press: active 状态用轻微缩放和内阴影，呈现按入枕面的柔软反馈。
- Friendly Viscosity: 交互节奏推荐 duration-300 和 ease-in-out，避免突兀速度变化。
- Halo Focus: 表单 focus 使用大半径低不透明度 ring 与柔光阴影，不依赖硬边框。

## 完整 Design Tokens

```json
{
  "border": {
    "width": "border-0",
    "color": "border-transparent",
    "radius": "rounded-2xl",
    "style": "border-none"
  },
  "shadow": {
    "sm": "shadow-md shadow-gray-200/50",
    "md": "shadow-lg shadow-gray-200/50",
    "lg": "shadow-xl shadow-gray-200/50",
    "none": "shadow-none",
    "hover": "shadow-xl shadow-indigo-500/20",
    "focus": "ring-2 ring-indigo-500/50",
    "colored": {
      "indigo": "shadow-lg shadow-indigo-500/30",
      "pink": "shadow-lg shadow-pink-500/30",
      "green": "shadow-lg shadow-emerald-500/30"
    }
  },
  "interaction": {
    "transition": "transition-all duration-200",
    "active": "active:scale-95",
    "hoverScale": "hover:-translate-y-0.5",
    "hoverOpacity": "hover:shadow-xl"
  },
  "typography": {
    "heading": "font-semibold",
    "body": "font-normal",
    "mono": "font-mono",
    "sizes": {
      "hero": "text-4xl md:text-5xl lg:text-6xl",
      "h1": "text-3xl md:text-4xl",
      "h2": "text-2xl md:text-3xl",
      "h3": "text-xl md:text-2xl",
      "body": "text-sm md:text-base",
      "small": "text-xs"
    }
  },
  "spacing": {
    "section": "py-16 md:py-24",
    "container": "px-4 md:px-6 lg:px-8",
    "card": "p-6 md:p-8",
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
        "bg-indigo-500",
        "bg-pink-500",
        "bg-emerald-500"
      ]
    },
    "text": {
      "primary": "text-gray-800",
      "secondary": "text-gray-600",
      "muted": "text-gray-400"
    },
    "button": {
      "primary": "bg-indigo-600 text-white shadow-lg shadow-indigo-600/30",
      "secondary": "bg-white text-gray-700 shadow-lg shadow-gray-200/50",
      "danger": "bg-red-600 text-white shadow-lg shadow-red-600/30"
    }
  },
  "forbidden": {
    "classes": [
      "rounded-none",
      "rounded-sm",
      "border-2",
      "border-4",
      "border-black",
      "shadow-[",
      "bg-black"
    ],
    "patterns": [
      "^rounded-none",
      "^rounded-sm$",
      "^border-[24]",
      "^border-black"
    ],
    "reasons": {
      "rounded-none": "Soft UI requires large rounded corners (rounded-2xl+)",
      "border-2": "Soft UI avoids visible borders, uses shadows instead",
      "border-black": "Soft UI uses soft colors, never hard black borders"
    }
  },
  "required": {
    "button": [
      "rounded-2xl",
      "font-medium",
      "hover:-translate-y-0.5",
      "hover:shadow-xl",
      "transition-all",
      "duration-200"
    ],
    "card": [
      "bg-white",
      "rounded-3xl",
      "shadow-xl",
      "shadow-gray-200/50",
      "transition-all",
      "duration-300"
    ],
    "input": [
      "bg-gray-50",
      "border-0",
      "rounded-2xl",
      "focus:ring-2",
      "focus:ring-indigo-500/50",
      "focus:bg-white",
      "transition-all",
      "duration-200"
    ]
  }
}
```

## 完整全局 CSS

```css
/* Soft UI Global Styles */
@layer base {
  :root {
    --soft-shadow: 0 10px 40px -10px rgba(0, 0, 0, 0.1);
  }

  body {
    @apply bg-slate-50 text-gray-800 antialiased;
  }

  h1, h2, h3, h4 {
    @apply font-semibold text-gray-800;
  }
}
@keyframes soft-ui-fade-in {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes soft-ui-pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}

.soft-ui-card {
  position: relative;
  overflow: hidden;
}

.soft-ui-card::before {
  content: "";
  position: absolute;
  inset: 0;
  opacity: 0;
  transition: opacity 0.3s ease;
  background: linear-gradient(135deg, rgba(99, 102, 241, 0.05), transparent);
  pointer-events: none;
}

.soft-ui-card:hover::before {
  opacity: 1;
}

.soft-ui-gradient {
  background: linear-gradient(135deg, #6366f1, #ec4899);
}

.soft-ui-gradient-text {
  background: linear-gradient(135deg, #6366f1, #ec4899);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.soft-ui-frosted {
  backdrop-filter: blur(12px) saturate(180%);
  -webkit-backdrop-filter: blur(12px) saturate(180%);
  background: rgba(99, 102, 241, 0.08);
}

.soft-ui-accent-corner {
  clip-path: polygon(0 0, 100% 0, 100% calc(100% - 2rem), calc(100% - 2rem) 100%, 0 100%);
}

.soft-ui-animate-in {
  animation: soft-ui-fade-in 0.5s ease-out both;
}
```

## 无障碍规范（Accessibility）

```json
{
  "overall": 46,
  "contrast": {
    "score": 29,
    "ratio": 3.59,
    "meetsAA": false,
    "meetsAAA": false,
    "pairs": [
      {
        "fg": "#4b5563",
        "bg": "#ffffff",
        "ratio": 7.56,
        "aa": true,
        "aaa": true,
        "context": "Secondary text on secondary"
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
        "fg": "#4b5563",
        "bg": "#ec4899",
        "ratio": 2.14,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 2"
      },
      {
        "fg": "#4b5563",
        "bg": "#10b981",
        "ratio": 2.98,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 3"
      }
    ]
  },
  "readability": {
    "score": 85,
    "fontSize": "text-sm md:text-base",
    "fontWeight": "font-semibold",
    "lineHeight": "not-evaluated"
  },
  "grade": "D"
}
```
