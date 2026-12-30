# Natural Organic（自然有机风）

- **Slug**: `natural-organic`
- **类型**: visual · **分类**: minimal
- **关键词**: 自然、有机、大地色、手工、健康、环保、可持续
- **排版**: [本风格间距与字号](#完整-design-tokens) · [窄屏与触控示例](../references/engineering.md#通用排版示例)

## 适用场景与特征

温暖自然的有机风格，大地色系、自然纹理、手工感元素。适合健康品牌、有机食品、环保产品、手工艺品。

Natural Organic 风格从自然界汲取灵感，通过大地色系、有机形状和自然纹理创造温暖亲切的体验。

核心理念：
- 自然和谐：色彩和形状来自自然界
- 温暖亲切：让用户感到舒适和信任
- 手工质感：避免过于工业化的冷感
- 可持续美学：简约但不冷淡

## 实现要点

- 使用大地色系 amber, stone, olive, sage
- 背景使用温暖的米色 bg-[#faf6f1], bg-amber-50
- 使用不规则圆角 rounded-[2rem] 或 blob 形状
- 添加纸张/织物纹理 (可通过 CSS 或 SVG)
- 使用手写风格或衬线字体
- 按钮使用柔和的过渡 hover:bg-stone-200
- 图片使用自然/有机/手工内容

## 注意事项

- 避免使用冷色调（蓝、紫除非作为辅助）
- 避免使用纯黑 #000000
- 避免使用尖锐的几何形状
- 避免使用高科技感的设计元素
- 避免使用霓虹/高饱和度颜色
- 避免使用完美的圆形/矩形

COLOR PALETTE:
- Primary: Stone/Brown (#5c4033)
- Background: Warm cream (#faf6f1)
- Accent: Sage green (#8b9d77)
- Secondary: Warm tan (#d4a373)

TYPOGRAPHY:
- Headings: font-serif, tracking-tight
- Body: font-sans, stone-600
- Comfortable line-height

## 动效与交互示例

- Organic Morphing: 使用不规则圆角（blob）并在交互中缓慢变化，避免工业化标准圆角。
- Soft Earth Press: hover 可轻微下沉（translate-y-0.5）并加深土色层次，不做漂浮弹跳。
- Botanical Slowness: 动画节奏建议 duration-500 以上 + ease-in-out，模拟自然生长速度。
- Verdant Tint: 交互时文字/图标向深绿色缓慢过渡，表达植物被光照唤醒的生命感。

## 完整 Design Tokens

```json
{
  "border": {
    "width": "border",
    "color": "border-stone-200",
    "radius": "rounded-full",
    "style": "border-solid"
  },
  "shadow": {
    "sm": "shadow-none",
    "md": "shadow-sm",
    "lg": "shadow-md",
    "none": "shadow-none",
    "hover": "shadow-md",
    "focus": "ring-2 ring-stone-300",
    "colored": {}
  },
  "interaction": {
    "transition": "transition-colors duration-300",
    "active": "active:scale-95",
    "hoverOpacity": "hover:bg-stone-100"
  },
  "typography": {
    "heading": "font-serif",
    "body": "font-sans",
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
    "container": "px-6 md:px-12",
    "card": "p-6 md:p-8",
    "gap": {
      "sm": "gap-4",
      "md": "gap-6 md:gap-8",
      "lg": "gap-8 md:gap-12"
    }
  },
  "colors": {
    "background": {
      "primary": "bg-[#faf6f1]",
      "secondary": "bg-white",
      "accent": [
        "bg-[#8b9d77]",
        "bg-[#d4a373]",
        "bg-stone-800"
      ]
    },
    "text": {
      "primary": "text-stone-800",
      "secondary": "text-stone-600",
      "muted": "text-stone-600"
    },
    "button": {
      "primary": "bg-stone-800 text-stone-50",
      "secondary": "bg-transparent text-stone-800 border border-stone-300",
      "danger": "bg-red-700 text-white"
    }
  },
  "forbidden": {
    "classes": [
      "bg-blue-500",
      "bg-purple-500",
      "bg-cyan-500",
      "text-black",
      "rounded-none",
      "rounded-sm",
      "shadow-lg",
      "shadow-xl",
      "shadow-2xl",
      "bg-gradient-to-r"
    ],
    "patterns": [
      "^bg-blue-",
      "^bg-purple-",
      "^bg-cyan-",
      "^bg-gradient-",
      "^shadow-[lx2]"
    ],
    "reasons": {
      "bg-blue-500": "Natural Organic uses warm earth tones, not cool colors",
      "rounded-none": "Natural Organic uses organic shapes (rounded-full, rounded-[2rem])",
      "shadow-xl": "Natural Organic avoids heavy shadows, keep it subtle",
      "bg-gradient-to-r": "Natural Organic uses solid, natural colors"
    }
  },
  "required": {
    "button": [
      "rounded-full",
      "font-medium",
      "transition-colors",
      "duration-300"
    ],
    "card": [
      "bg-[#faf6f1]",
      "rounded-[2rem]",
      "border",
      "border-stone-200"
    ],
    "input": [
      "bg-white",
      "border",
      "border-stone-200",
      "rounded-full",
      "text-stone-800",
      "placeholder:text-stone-400",
      "focus:border-stone-400",
      "focus:ring-2",
      "focus:ring-stone-200",
      "transition-all",
      "duration-300"
    ]
  }
}
```

## 完整全局 CSS

```css
/* Natural Organic Global Styles */
@layer base {
  body {
    @apply bg-[#faf6f1] text-stone-800 antialiased;
  }

  h1, h2, h3, h4 {
    @apply font-serif;
  }
}

/* Optional paper texture overlay */
.organic-texture {
  background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 400 400' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noiseFilter'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noiseFilter)' opacity='0.04'/%3E%3C/svg%3E");
}
/* Natural Organic Design Tokens */
:root {
  --natural-organic-primary: #5c4033;
  --natural-organic-secondary: #faf6f1;
  --natural-organic-accent: #8b9d77;
  --natural-organic-glow: rgba(92, 64, 51, 0.3);
}

@keyframes natural-organic-fade-in {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes natural-organic-pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}

.natural-organic-card {
  position: relative;
  overflow: hidden;
}

.natural-organic-card::before {
  content: "";
  position: absolute;
  inset: 0;
  opacity: 0;
  transition: opacity 0.3s ease;
  background: linear-gradient(135deg, rgba(92, 64, 51, 0.05), transparent);
  pointer-events: none;
}

.natural-organic-card:hover::before {
  opacity: 1;
}

.natural-organic-gradient {
  background: linear-gradient(135deg, #5c4033, #8b9d77);
}

.natural-organic-gradient-text {
  background: linear-gradient(135deg, #5c4033, #8b9d77);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.natural-organic-frosted {
  backdrop-filter: blur(12px) saturate(180%);
  -webkit-backdrop-filter: blur(12px) saturate(180%);
  background: rgba(92, 64, 51, 0.08);
}

.natural-organic-accent-corner {
  clip-path: polygon(0 0, 100% 0, 100% calc(100% - 2rem), calc(100% - 2rem) 100%, 0 100%);
}

.natural-organic-animate-in {
  animation: natural-organic-fade-in 0.5s ease-out both;
}
```

## 无障碍规范（Accessibility）

```json
{
  "overall": 59,
  "contrast": {
    "score": 50,
    "ratio": 0,
    "meetsAA": false,
    "meetsAAA": false,
    "pairs": []
  },
  "readability": {
    "score": 80,
    "fontSize": "text-sm md:text-base",
    "fontWeight": "font-serif",
    "lineHeight": "not-evaluated"
  },
  "grade": "D"
}
```
