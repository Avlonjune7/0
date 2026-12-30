# Cottagecore（田园核风）

- **Slug**: `cottagecore`
- **类型**: visual · **分类**: retro
- **关键词**: 田园、乡村、花卉、手工、温馨、自然
- **排版**: [本风格间距与字号](#完整-design-tokens) · [窄屏与触控示例](../references/engineering.md#通用排版示例)

## 适用场景与特征

田园乡村美学，花卉图案、刺绣质感、蘑菇元素和温馨家庭感。柔和的衬线字体、圆润边角、温暖自然的配色，唤起对简单田园生活的向往。

Cottagecore（田园核）是一种浪漫化田园乡村生活的美学运动，起源于2010年代末的互联网文化。

核心理念：
- 田园诗意：对简单乡村生活的浪漫化想象
- 手工温暖：刺绣、编织、手写字体的手工质感
- 自然亲密：花卉、蘑菇、蜜蜂、莓果等自然元素
- 家庭舒适：温暖的色调和柔软的材质感

## 注意事项

- 避免使用冰冷的蓝灰色调
- 避免使用尖锐的直角和硬边框
- 避免使用霓虹色或高饱和荧光色
- 避免使用科技感或工业风元素

## 实现要点

- 使用温暖的大地色和花卉色调
- 采用圆润的边角和柔和的阴影
- 使用衬线字体传达古典感
- 添加花朵、叶子等自然装饰元素
- 使用亚麻/纸张质感的背景
- 保持温馨舒适的整体氛围

## Color Palette

Primary:
- Grass Green: #5a8f5a
- Daisy Yellow: #f5d75f
- Earth Brown: #8b7355
- Flower Pink: #d4a0a0
- Cream: #faf6f0

## Special Elements

- Floral and botanical decorations
- Linen/paper texture backgrounds
- Hand-drawn or embroidery style accents
- Mushroom and berry motifs

## 动效与交互示例

- Gentle & Breezy: 动画节奏应轻柔舒缓，优先 `duration-500` 到 `duration-700` 搭配 `ease-in-out`。
- Handmade Imperfection: 悬停可加入非常轻微的旋转（建议不超过 1deg）和小幅放大，避免机械式直上直下。
- Soft Cushion Press: 点击反馈以柔和按压为主，推荐 `active:scale-[0.97]`；`0.95` 仅用于大面积元素，避免显得卡通化。
- Botanical Sway: 装饰性花叶图标可在 hover 时微幅摆动，幅度需克制，不能变成明显抖动动画。

## 完整 Design Tokens

```json
{
  "border": {
    "width": "border",
    "color": "border-[#d4a0a0]/40",
    "radius": "rounded-2xl",
    "style": "border-solid"
  },
  "shadow": {
    "sm": "shadow-sm",
    "md": "shadow-md",
    "lg": "shadow-lg",
    "none": "shadow-none",
    "hover": "hover:shadow-lg",
    "focus": "focus:shadow-[0_0_12px_rgba(90,143,90,0.2)]",
    "colored": {
      "green": "shadow-[0_4px_12px_rgba(90,143,90,0.2)]",
      "pink": "shadow-[0_4px_12px_rgba(212,160,160,0.3)]",
      "brown": "shadow-[0_4px_12px_rgba(139,115,85,0.2)]"
    }
  },
  "interaction": {
    "transition": "transition-all duration-300 ease-in-out",
    "active": "active:scale-95",
    "hoverScale": "hover:scale-105"
  },
  "typography": {
    "heading": "font-serif text-[#8b7355]",
    "body": "font-serif",
    "mono": "font-mono",
    "sizes": {
      "hero": "text-4xl md:text-6xl lg:text-7xl",
      "h1": "text-3xl md:text-5xl",
      "h2": "text-2xl md:text-4xl",
      "h3": "text-xl md:text-2xl",
      "body": "text-sm md:text-base",
      "small": "text-xs md:text-sm"
    }
  },
  "spacing": {
    "section": "py-12 md:py-20 lg:py-28",
    "container": "px-4 md:px-8 lg:px-12",
    "card": "p-5 md:p-8",
    "gap": {
      "sm": "gap-3 md:gap-4",
      "md": "gap-4 md:gap-6",
      "lg": "gap-6 md:gap-10"
    }
  },
  "colors": {
    "background": {
      "primary": "bg-[#faf6f0]",
      "secondary": "bg-[#f5d75f]/10",
      "accent": [
        "bg-[#5a8f5a]",
        "bg-[#f5d75f]",
        "bg-[#8b7355]",
        "bg-[#d4a0a0]"
      ]
    },
    "text": {
      "primary": "text-[#8b7355]",
      "secondary": "text-[#5a8f5a]",
      "muted": "text-[#8b7355]/60"
    },
    "button": {
      "primary": "bg-[#5a8f5a] text-white",
      "secondary": "bg-[#f5d75f]/20 text-[#8b7355] border border-[#8b7355]/40",
      "danger": "bg-[#d4a0a0] text-white"
    }
  },
  "forbidden": {
    "classes": [
      "rounded-none",
      "bg-[#0a0a1a]",
      "bg-[#0a0a0f]",
      "bg-black",
      "text-[#00ffff]",
      "text-[#ff00ff]",
      "border-[#ff00ff]",
      "border-[#00ffff]",
      "shadow-[0_0_16px_rgba(255,0,255",
      "shadow-[0_0_20px_rgba(0,255,255",
      "font-mono",
      "tracking-widest",
      "uppercase"
    ],
    "patterns": [
      "^bg-(?:black|\\[#0[0-9a-f]{5}\\])",
      "^text-(?:\\[#(?:00ffff|ff00ff)\\])",
      "^shadow-\\[0_0_\\d+px_rgba\\((?:255,0,255|0,255,255)"
    ],
    "reasons": {
      "rounded-none": "Cottagecore uses soft, rounded shapes (rounded-2xl, rounded-full)",
      "bg-black": "Cottagecore uses warm cream/linen backgrounds, not dark ones",
      "font-mono": "Cottagecore uses serif fonts for a classical feel",
      "uppercase": "Cottagecore prefers natural case text, not industrial uppercase"
    }
  },
  "required": {
    "button": [
      "rounded-full",
      "font-serif",
      "transition-all",
      "duration-300",
      "ease-in-out"
    ],
    "card": [
      "rounded-2xl",
      "bg-[#faf6f0]",
      "border",
      "border-[#d4a0a0]/40",
      "shadow-md"
    ],
    "input": [
      "rounded-xl",
      "border",
      "border-[#8b7355]/30",
      "bg-[#faf6f0]",
      "text-[#8b7355]",
      "font-serif",
      "focus:outline-none",
      "focus:border-[#5a8f5a]/60",
      "focus:shadow-[0_0_12px_rgba(90,143,90,0.2)]"
    ]
  }
}
```

## 完整全局 CSS

```css
/* Cottagecore Global Styles */

:root {
  --cottage-green: #5a8f5a;
  --cottage-yellow: #f5d75f;
  --cottage-brown: #8b7355;
  --cottage-pink: #d4a0a0;
  --cottage-cream: #faf6f0;
}

/* Linen texture background */
.cottage-linen {
  background-color: var(--cottage-cream);
  background-image: url("data:image/svg+xml,%3Csvg width='40' height='40' viewBox='0 0 40 40' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='%238b7355' fill-opacity='0.03'%3E%3Cpath d='M0 0h20v20H0zM20 20h20v20H20z'/%3E%3C/g%3E%3C/svg%3E");
}

/* Floral border accent */
.cottage-border {
  border: 1px solid rgba(212, 160, 160, 0.4);
  border-radius: 1rem;
}

/* Warm serif heading */
.cottage-heading {
  font-family: Georgia, 'Times New Roman', serif;
  color: var(--cottage-brown);
}
@keyframes cottagecore-fade-in {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes cottagecore-pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}

.cottagecore-card {
  position: relative;
  overflow: hidden;
}

.cottagecore-card::before {
  content: "";
  position: absolute;
  inset: 0;
  opacity: 0;
  transition: opacity 0.3s ease;
  background: linear-gradient(135deg, rgba(90, 143, 90, 0.05), transparent);
  pointer-events: none;
}

.cottagecore-card:hover::before {
  opacity: 1;
}

.cottagecore-gradient {
  background: linear-gradient(135deg, #5a8f5a, #f5d75f);
}

.cottagecore-gradient-text {
  background: linear-gradient(135deg, #5a8f5a, #f5d75f);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.cottagecore-frosted {
  backdrop-filter: blur(12px) saturate(180%);
  -webkit-backdrop-filter: blur(12px) saturate(180%);
  background: rgba(90, 143, 90, 0.08);
}

.cottagecore-accent-corner {
  clip-path: polygon(0 0, 100% 0, 100% calc(100% - 2rem), calc(100% - 2rem) 100%, 0 100%);
}

.cottagecore-animate-in {
  animation: cottagecore-fade-in 0.5s ease-out both;
}
```

## 无障碍规范（Accessibility）

```json
{
  "overall": 27,
  "contrast": {
    "score": 5,
    "ratio": 2.53,
    "meetsAA": false,
    "meetsAAA": false,
    "pairs": [
      {
        "fg": "#8b7355",
        "bg": "#faf6f0",
        "ratio": 4.17,
        "aa": false,
        "aaa": false,
        "context": "Text on background"
      },
      {
        "fg": "#5a8f5a",
        "bg": "#faf6f0",
        "ratio": 3.54,
        "aa": false,
        "aaa": false,
        "context": "Secondary text on background"
      },
      {
        "fg": "#8b7355",
        "bg": "#faf6f0",
        "ratio": 4.17,
        "aa": false,
        "aaa": false,
        "context": "Muted text on background"
      },
      {
        "fg": "#8b7355",
        "bg": "#f5d75f",
        "ratio": 3.15,
        "aa": false,
        "aaa": false,
        "context": "Text on secondary background"
      },
      {
        "fg": "#5a8f5a",
        "bg": "#f5d75f",
        "ratio": 2.68,
        "aa": false,
        "aaa": false,
        "context": "Secondary text on secondary"
      },
      {
        "fg": "#ffffff",
        "bg": "#5a8f5a",
        "ratio": 3.81,
        "aa": false,
        "aaa": false,
        "context": "Button primary"
      },
      {
        "fg": "#8b7355",
        "bg": "#5a8f5a",
        "ratio": 1.18,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 1"
      },
      {
        "fg": "#5a8f5a",
        "bg": "#5a8f5a",
        "ratio": 1,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 1"
      },
      {
        "fg": "#8b7355",
        "bg": "#f5d75f",
        "ratio": 3.15,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 2"
      },
      {
        "fg": "#5a8f5a",
        "bg": "#f5d75f",
        "ratio": 2.68,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 2"
      },
      {
        "fg": "#8b7355",
        "bg": "#8b7355",
        "ratio": 1,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 3"
      },
      {
        "fg": "#5a8f5a",
        "bg": "#8b7355",
        "ratio": 1.18,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 3"
      },
      {
        "fg": "#8b7355",
        "bg": "#d4a0a0",
        "ratio": 1.99,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 4"
      },
      {
        "fg": "#5a8f5a",
        "bg": "#d4a0a0",
        "ratio": 1.69,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 4"
      }
    ]
  },
  "readability": {
    "score": 77,
    "fontSize": "text-sm md:text-base",
    "fontWeight": "font-serif text-[#8b7355]",
    "lineHeight": "not-evaluated"
  },
  "grade": "F"
}
```
