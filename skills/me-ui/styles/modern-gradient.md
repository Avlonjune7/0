# Modern Gradient（现代渐变风）

- **Slug**: `modern-gradient`
- **类型**: visual · **分类**: expressive
- **关键词**: 渐变、现代、活力、创业、数字、动态、科技感

## 适用场景与特征

充满活力的现代渐变风格，多彩渐变背景、玻璃质感卡片、动态光影效果。适合创业公司、数字产品、活动页面。

Modern Gradient 风格通过丰富的渐变色彩和光影效果创造视觉冲击力和活力感。

核心理念：
- 视觉活力：渐变色彩带来动感和能量
- 深度层次：通过渐变和透明度创造深度
- 现代科技：传达创新和前沿的品牌形象
- 情感共鸣：色彩激发积极的情感反应

## 实现要点

- 使用 bg-gradient-to-r from-violet-500 via-purple-500 to-fuchsia-500 等渐变
- 卡片使用 backdrop-blur-xl bg-white/10 的玻璃效果
- 按钮使用渐变 + hover 时渐变位移效果
- 深色背景 bg-slate-950 或 bg-[#1e1b4b]
- 文字使用 bg-gradient-to-r bg-clip-text text-transparent 渐变效果
- 使用 rounded-2xl 或 rounded-3xl 圆角
- 添加光晕效果 blur-3xl opacity-30 作为装饰

## 注意事项

- 避免使用纯色背景（主要区域）
- 避免使用单调的灰色调
- 避免使用尖锐边角 rounded-none
- 避免使用老式渐变（如垂直渐变的按钮）
- 避免过度使用渐变导致视觉混乱
- 避免在深色渐变上使用深色文字

COLOR COMBOS:
- Violet to Fuchsia: from-violet-500 to-fuchsia-500
- Cyan to Blue: from-cyan-500 to-blue-500
- Pink to Orange: from-pink-500 to-orange-500
- Multi-color: from-violet-500 via-fuchsia-500 to-cyan-500

TYPOGRAPHY:
- Headings: White or gradient text
- Body: text-white/70 or text-white/80
- Font weight: font-medium to font-semibold

## 动效与交互示例

- Gradient Flow: 渐变交互应包含色带位移（如 bg-[length:200%_auto] + hover:bg-right），避免静态变亮/变暗。
- Neon Dispersion: hover 时彩色阴影扩散半径显著增加，强化未来感光晕。
- Zero-Gravity Float: 卡片与按钮可轻微上浮并微缩放，建议 duration-500 + ease-out。
- Luminous Borders: 半透明边框在 hover 时提亮到品牌色透明度，形成被内部光线点亮的边缘。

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
    "sm": "shadow-lg shadow-violet-500/20",
    "md": "shadow-xl shadow-violet-500/25",
    "lg": "shadow-2xl shadow-violet-500/30",
    "none": "shadow-none",
    "hover": "shadow-2xl shadow-violet-500/40",
    "focus": "ring-2 ring-violet-500/50",
    "colored": {
      "violet": "shadow-xl shadow-violet-500/30",
      "fuchsia": "shadow-xl shadow-fuchsia-500/30",
      "cyan": "shadow-xl shadow-cyan-500/30"
    }
  },
  "interaction": {
    "transition": "transition-all duration-300",
    "active": "active:scale-95",
    "hoverScale": "hover:scale-[1.02]",
    "hoverOpacity": "hover:opacity-90"
  },
  "typography": {
    "heading": "font-bold",
    "body": "font-normal",
    "mono": "font-mono",
    "sizes": {
      "hero": "text-4xl md:text-6xl lg:text-7xl",
      "h1": "text-3xl md:text-5xl",
      "h2": "text-2xl md:text-4xl",
      "h3": "text-xl md:text-2xl",
      "body": "text-sm md:text-base",
      "small": "text-xs"
    }
  },
  "spacing": {
    "section": "py-20 md:py-32",
    "container": "px-4 md:px-8",
    "card": "p-6 md:p-8",
    "gap": {
      "sm": "gap-4",
      "md": "gap-6 md:gap-8",
      "lg": "gap-8 md:gap-16"
    }
  },
  "colors": {
    "background": {
      "primary": "bg-slate-950",
      "secondary": "bg-slate-900",
      "accent": [
        "bg-gradient-to-r from-violet-500 to-fuchsia-500",
        "bg-gradient-to-r from-cyan-500 to-blue-500"
      ]
    },
    "text": {
      "primary": "text-white",
      "secondary": "text-white/80",
      "muted": "text-white/60"
    },
    "button": {
      "primary": "bg-gradient-to-r from-violet-600 to-fuchsia-600 text-white",
      "secondary": "backdrop-blur-xl bg-white/10 border border-white/20 text-white",
      "danger": "bg-gradient-to-r from-red-600 to-orange-600 text-white"
    }
  },
  "forbidden": {
    "classes": [
      "bg-white",
      "bg-gray-50",
      "bg-slate-50",
      "shadow-sm",
      "shadow-md",
      "text-gray-900",
      "text-black",
      "rounded-none"
    ],
    "patterns": [
      "^bg-white$",
      "^bg-gray-[1-4]00",
      "^bg-slate-[1-4]00",
      "^text-gray-[89]00",
      "^text-black"
    ],
    "reasons": {
      "bg-white": "Modern Gradient uses dark backgrounds for contrast",
      "shadow-sm": "Use colored shadows: shadow-xl shadow-violet-500/30",
      "text-black": "Use text-white or text-white/80 on dark backgrounds"
    }
  },
  "required": {
    "button": [
      "rounded-2xl",
      "font-medium",
      "transition-all",
      "duration-300",
      "text-white"
    ],
    "card": [
      "backdrop-blur-xl",
      "bg-white/10",
      "border",
      "border-white/20",
      "rounded-3xl"
    ],
    "input": [
      "backdrop-blur-xl",
      "bg-white/10",
      "border",
      "border-white/20",
      "rounded-2xl",
      "text-white",
      "placeholder:text-white/40",
      "focus:border-violet-500/50",
      "focus:ring-2",
      "focus:ring-violet-500/20"
    ]
  }
}
```

## 完整全局 CSS

```css
/* Modern Gradient Global Styles */
@layer base {
  body {
    @apply bg-slate-950 text-white antialiased;
  }
}

/* Gradient text utility */
.gradient-text {
  @apply bg-gradient-to-r from-violet-400 via-fuchsia-400 to-pink-400 bg-clip-text text-transparent;
}

/* Glow orb decoration */
.glow-orb {
  @apply absolute blur-3xl opacity-30 pointer-events-none;
}

/* Animated gradient background */
@keyframes gradient-shift {
  0%, 100% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
}

.animated-gradient {
  background-size: 200% 200%;
  animation: gradient-shift 8s ease infinite;
}
/* Modern Gradient Design Tokens */
:root {
  --modern-gradient-primary: #8b5cf6;
  --modern-gradient-secondary: #1e1b4b;
  --modern-gradient-accent: #06b6d4;
  --modern-gradient-glow: rgba(139, 92, 246, 0.3);
}

.modern-gradient-card {
  position: relative;
  overflow: hidden;
}

.modern-gradient-card::before {
  content: "";
  position: absolute;
  inset: 0;
  opacity: 0;
  transition: opacity 0.3s ease;
  background: linear-gradient(135deg, rgba(139, 92, 246, 0.05), transparent);
  pointer-events: none;
}

.modern-gradient-card:hover::before {
  opacity: 1;
}

.modern-gradient-frosted {
  backdrop-filter: blur(12px) saturate(180%);
  -webkit-backdrop-filter: blur(12px) saturate(180%);
  background: rgba(139, 92, 246, 0.08);
}

.modern-gradient-accent-corner {
  clip-path: polygon(0 0, 100% 0, 100% calc(100% - 2rem), calc(100% - 2rem) 100%, 0 100%);
}

.modern-gradient-animate-in {
  animation: modern-gradient-fade-in 0.5s ease-out both;
}
```

## 无障碍规范（Accessibility）

```json
{
  "overall": 97,
  "contrast": {
    "score": 100,
    "ratio": 17.85,
    "meetsAA": true,
    "meetsAAA": true,
    "pairs": [
      {
        "fg": "#ffffff",
        "bg": "#0f172a",
        "ratio": 17.85,
        "aa": true,
        "aaa": true,
        "context": "Text on secondary background"
      }
    ]
  },
  "readability": {
    "score": 90,
    "fontSize": "text-sm md:text-base",
    "fontWeight": "font-bold",
    "lineHeight": "not-evaluated"
  },
  "grade": "A"
}
```
