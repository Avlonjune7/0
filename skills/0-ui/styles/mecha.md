# Mecha（机甲风）

- **Slug**: `mecha`
- **类型**: visual · **分类**: expressive
- **关键词**: 机甲、高达、军事、钢铁、机械、工业
- **排版**: [本风格间距与字号](#完整-design-tokens) · [窄屏与触控示例](../references/engineering.md#通用排版示例)

## 适用场景与特征

灵感源自高达/EVA等机甲动画的设计风格，科技面板、警告标识、机械质感，军绿和深蓝底色搭配警告黄和危险红，充满工业力量感。

Mecha（机甲风）是源自日本机甲动画（高达、EVA等）的设计美学，融合军事工业风和科幻面板界面。

核心理念：
- 装甲面板：模拟机甲外壳的分块面板设计
- 警告系统：黄色警告和红色危险的信号系统
- 军事工业：军绿、深蓝海军色的工业配色
- 技术标注：等宽字体的技术参数和编号标识

## 注意事项

- 避免使用柔和的圆角设计
- 避免使用柔和的粉色或浅色调
- 避免使用花哨的渐变或毛玻璃效果
- 避免使用手写体或花体字

## 实现要点

- 使用军绿、深蓝海军色为底色
- 添加警告黄和危险红的强调色
- 使用等宽字体和大写字母
- 设计直角无圆角的面板元素
- 添加技术标注和编号装饰
- 使用硬边阴影和边框线条

## Color Palette

Primary:
- Navy: #1a2744
- Military Green: #4a5c3a
- Warning Yellow: #fbbf24
- Danger Red: #ef4444

## Special Elements

- Tech grid backgrounds
- Warning stripe patterns
- Status indicators with square dots
- Technical annotations and unit numbers
- Panel borders with offset outlines

## 动效与交互示例

- Hydraulic Rigidness: 交互应使用 duration-100~150 + ease-linear 的机械硬切，不使用柔软弹簧缓动。
- Armor Shifting: hover 可通过 clip-path 缺角变化与边框厚度突变，模拟装甲板咬合滑动。
- Hazard Flashing: 关键控件在 hover 需要出现警告色脉冲（红/黄）与斜纹提示，强化工业警戒感。
- Tactical Lock-on: active 使用干脆的直线位移与阴影回落，像扣动重型扳机后的锁定反馈。

## 完整 Design Tokens

```json
{
  "border": {
    "width": "border-2",
    "color": "border-[#4a5c3a]",
    "radius": "rounded-none",
    "style": "border-solid"
  },
  "shadow": {
    "sm": "shadow-[2px_2px_0px_rgba(251,191,36,0.3)]",
    "md": "shadow-[4px_4px_0px_rgba(251,191,36,0.3)]",
    "lg": "shadow-[6px_6px_0px_rgba(251,191,36,0.4)]",
    "none": "shadow-none",
    "hover": "hover:shadow-[6px_6px_0px_rgba(251,191,36,0.5)]",
    "focus": "focus:shadow-[0_0_8px_rgba(251,191,36,0.4)]",
    "colored": {
      "yellow": "shadow-[4px_4px_0px_rgba(251,191,36,0.4)]",
      "red": "shadow-[4px_4px_0px_rgba(239,68,68,0.4)]",
      "green": "shadow-[4px_4px_0px_rgba(74,92,58,0.4)]"
    }
  },
  "interaction": {
    "transition": "transition-all duration-200 ease-in-out",
    "active": "active:translate-x-[4px] active:translate-y-[4px] active:shadow-none",
    "hoverTranslate": "hover:translate-x-[2px] hover:translate-y-[2px]"
  },
  "typography": {
    "heading": "font-mono font-bold uppercase tracking-widest",
    "body": "font-mono",
    "mono": "font-mono",
    "sizes": {
      "hero": "text-4xl md:text-6xl lg:text-8xl",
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
      "primary": "bg-[#1a2744]",
      "secondary": "bg-[#4a5c3a]",
      "accent": [
        "bg-[#fbbf24]",
        "bg-[#ef4444]"
      ]
    },
    "text": {
      "primary": "text-[#fbbf24]",
      "secondary": "text-[#4a5c3a]",
      "muted": "text-[#4a5c3a]/70"
    },
    "button": {
      "primary": "bg-[#fbbf24] text-[#1a2744] border-2 border-[#1a2744]",
      "secondary": "bg-[#4a5c3a] text-[#fbbf24] border-2 border-[#fbbf24]/50",
      "danger": "bg-[#ef4444] text-white border-2 border-[#ef4444]"
    }
  },
  "forbidden": {
    "classes": [
      "rounded-lg",
      "rounded-xl",
      "rounded-2xl",
      "rounded-full",
      "bg-white",
      "bg-[#faf6f0]",
      "bg-[#fffbf0]",
      "font-serif",
      "text-[#ff00ff]",
      "text-[#00ffff]",
      "shadow-md",
      "shadow-lg",
      "backdrop-blur",
      "bg-pink-",
      "bg-rose-",
      "text-pink-"
    ],
    "patterns": [
      "^rounded-(?:lg|xl|2xl|full)$",
      "^bg-(?:white|pink-|rose-)",
      "^font-serif$",
      "^shadow-(?:md|lg|xl)$",
      "^backdrop-blur"
    ],
    "reasons": {
      "rounded-lg": "Mecha uses sharp angular shapes (rounded-none) for an industrial feel",
      "bg-white": "Mecha uses dark backgrounds (navy, green) for a military aesthetic",
      "font-serif": "Mecha uses monospace fonts for a technical/military look",
      "shadow-md": "Mecha uses hard-edge offset shadows, not soft ones",
      "backdrop-blur": "Mecha style is opaque and solid, no transparency effects"
    }
  },
  "required": {
    "button": [
      "rounded-none",
      "font-mono",
      "font-bold",
      "uppercase",
      "tracking-widest",
      "border-2",
      "transition-all",
      "duration-200",
      "ease-in-out"
    ],
    "card": [
      "rounded-none",
      "bg-[#1a2744]",
      "border-2",
      "border-[#4a5c3a]",
      "shadow-[4px_4px_0px_rgba(251,191,36,0.3)]"
    ],
    "input": [
      "rounded-none",
      "border-2",
      "border-[#4a5c3a]",
      "bg-[#1a2744]/80",
      "text-[#fbbf24]",
      "font-mono",
      "focus:outline-none",
      "focus:border-[#fbbf24]",
      "focus:shadow-[0_0_8px_rgba(251,191,36,0.4)]"
    ]
  }
}
```

## 完整全局 CSS

```css
/* Mecha Global Styles */

:root {
  --mecha-navy: #1a2744;
  --mecha-green: #4a5c3a;
  --mecha-yellow: #fbbf24;
  --mecha-red: #ef4444;
}

/* Tech grid background */
.mecha-grid {
  background-image:
    linear-gradient(rgba(74, 92, 58, 0.15) 1px, transparent 1px),
    linear-gradient(90deg, rgba(74, 92, 58, 0.15) 1px, transparent 1px);
  background-size: 40px 40px;
}

/* Warning stripe pattern */
.mecha-warning {
  background: repeating-linear-gradient(
    -45deg,
    var(--mecha-yellow),
    var(--mecha-yellow) 10px,
    var(--mecha-navy) 10px,
    var(--mecha-navy) 20px
  );
}

/* Panel border */
.mecha-panel {
  border: 2px solid var(--mecha-green);
  background: var(--mecha-navy);
  position: relative;
}
.mecha-panel::before {
  content: "";
  position: absolute;
  top: 4px;
  left: 4px;
  right: -4px;
  bottom: -4px;
  border: 1px solid rgba(251, 191, 36, 0.2);
  pointer-events: none;
}

/* Status indicator */
.mecha-status {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-family: monospace;
  font-size: 0.75rem;
  text-transform: uppercase;
  letter-spacing: 0.1em;
  color: var(--mecha-green);
}
.mecha-status::before {
  content: "";
  width: 8px;
  height: 8px;
  background: var(--mecha-yellow);
}
@keyframes mecha-fade-in {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes mecha-pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}

.mecha-frosted {
  backdrop-filter: blur(12px) saturate(180%);
  -webkit-backdrop-filter: blur(12px) saturate(180%);
  background: rgba(26, 39, 68, 0.08);
}

.mecha-accent-corner {
  clip-path: polygon(0 0, 100% 0, 100% calc(100% - 2rem), calc(100% - 2rem) 100%, 0 100%);
}

.mecha-animate-in {
  animation: mecha-fade-in 0.5s ease-out both;
}
```

## 无障碍规范（Accessibility）

```json
{
  "overall": 42,
  "contrast": {
    "score": 25,
    "ratio": 3.67,
    "meetsAA": false,
    "meetsAAA": false,
    "pairs": [
      {
        "fg": "#fbbf24",
        "bg": "#1a2744",
        "ratio": 8.87,
        "aa": true,
        "aaa": true,
        "context": "Text on background"
      },
      {
        "fg": "#4a5c3a",
        "bg": "#1a2744",
        "ratio": 2.03,
        "aa": false,
        "aaa": false,
        "context": "Secondary text on background"
      },
      {
        "fg": "#4a5c3a",
        "bg": "#1a2744",
        "ratio": 2.03,
        "aa": false,
        "aaa": false,
        "context": "Muted text on background"
      },
      {
        "fg": "#fbbf24",
        "bg": "#4a5c3a",
        "ratio": 4.36,
        "aa": false,
        "aaa": false,
        "context": "Text on secondary background"
      },
      {
        "fg": "#4a5c3a",
        "bg": "#4a5c3a",
        "ratio": 1,
        "aa": false,
        "aaa": false,
        "context": "Secondary text on secondary"
      },
      {
        "fg": "#1a2744",
        "bg": "#fbbf24",
        "ratio": 8.87,
        "aa": true,
        "aaa": true,
        "context": "Button primary"
      },
      {
        "fg": "#fbbf24",
        "bg": "#fbbf24",
        "ratio": 1,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 1"
      },
      {
        "fg": "#4a5c3a",
        "bg": "#fbbf24",
        "ratio": 4.36,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 1"
      },
      {
        "fg": "#fbbf24",
        "bg": "#ef4444",
        "ratio": 2.25,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 2"
      },
      {
        "fg": "#4a5c3a",
        "bg": "#ef4444",
        "ratio": 1.94,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 2"
      }
    ]
  },
  "readability": {
    "score": 82,
    "fontSize": "text-sm md:text-base",
    "fontWeight": "font-mono font-bold uppercase tracking-widest",
    "lineHeight": "not-evaluated"
  },
  "grade": "D"
}
```
