# Gothic（哥特式风）

- **Slug**: `gothic`
- **类型**: visual · **分类**: retro
- **关键词**: 哥特、暗黑、尖拱、华丽、神秘、中世纪
- **排版**: [本风格间距与字号](#完整-design-tokens) · [窄屏与触控示例](../references/engineering.md#通用排版示例)

## 适用场景与特征

中世纪哥特建筑美学，尖拱、玫瑰窗、手抄本装饰、大教堂氛围。深紫与血红配色，金色装饰线条，充满黑暗而庄严的神秘气息。

Gothic（哥特式）设计灵感源自中世纪晚期的大教堂建筑和手抄本装饰艺术，强调垂直线条、尖拱结构和精致的装饰纹样。

核心理念：
- 大教堂美学：尖拱、飞扶壁和玫瑰窗的结构之美
- 黑暗庄严：深色调营造神秘而肃穆的氛围
- 金色点缀：以金色装饰线条和细节突出奢华感
- 手抄本风格：繁复的装饰边框和花体字

## 注意事项

- 避免使用明亮欢快的配色
- 避免使用圆润可爱的元素
- 避免使用现代无衬线字体作为主标题
- 避免使用过于简约的设计
- 避免快速抖动、弹性跳动等轻浮动效

## 实现要点

- 使用深紫、血红、黑色为主色调
- 添加金色装饰线条和边框
- 使用衬线字体传达古典感
- 营造黑暗、神秘的氛围
- 使用尖拱形状和哥特式图案
- 添加精致的装饰纹样
- 交互以缓慢光影增强为主，保持庄严厚重感

## 配色

主色调：
- 深紫: #2d1b4e
- 血红: #8b1a1a
- 纯黑: #0a0a0a
- 金色: #c9a227

## 特殊元素

- 尖拱形状
- 金色装饰线
- 精致边框
- 玫瑰窗图案

## 动效与交互示例

- Cathedral Weight: 禁止轻浮弹跳或快速位移，交互应以光影与色阶的缓慢变化为主。
- Divine Illumination: 金色边框与文字在 hover 时缓慢增强发光，模拟烛火与神圣光晕。
- Stone Mechanism: `:active` 通过深色内阴影增强按压阻尼感，而非常规缩放反馈。
- Eternal Slowness: 动画建议 `duration-500` 到 `duration-700` 搭配 `ease-in-out`，维持庄严厚重气质。

## 完整 Design Tokens

```json
{
  "border": {
    "width": "border-2",
    "color": "border-[#c9a227]/40",
    "radius": "rounded-none",
    "style": "border-solid"
  },
  "shadow": {
    "sm": "shadow-[0_2px_8px_rgba(10,10,10,0.6)]",
    "md": "shadow-[0_4px_16px_rgba(10,10,10,0.7)]",
    "lg": "shadow-[0_8px_30px_rgba(10,10,10,0.8)]",
    "none": "shadow-none",
    "hover": "hover:shadow-[0_6px_24px_rgba(201,162,39,0.4)]",
    "focus": "focus:shadow-[0_0_16px_rgba(201,162,39,0.3)]",
    "colored": {
      "gold": "shadow-[0_4px_20px_rgba(201,162,39,0.3)]",
      "blood": "shadow-[0_4px_20px_rgba(139,26,26,0.3)]",
      "purple": "shadow-[0_4px_20px_rgba(45,27,78,0.4)]"
    }
  },
  "interaction": {
    "transition": "transition-all duration-300 ease-in-out",
    "active": "active:scale-95",
    "hoverScale": "hover:scale-[1.02]"
  },
  "typography": {
    "heading": "font-serif tracking-wider uppercase",
    "body": "font-serif",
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
      "primary": "bg-[#0a0a0a]",
      "secondary": "bg-[#2d1b4e]",
      "accent": [
        "bg-[#8b1a1a]",
        "bg-[#c9a227]",
        "bg-[#4a2d6e]"
      ]
    },
    "text": {
      "primary": "text-[#c9a227]",
      "secondary": "text-[#8b1a1a]",
      "muted": "text-[#c9a227]/50"
    },
    "button": {
      "primary": "bg-[#2d1b4e] text-[#c9a227] border-2 border-[#c9a227]/60",
      "secondary": "bg-[#0a0a0a] text-[#8b1a1a] border-2 border-[#8b1a1a]/60",
      "danger": "bg-[#8b1a1a] text-[#c9a227]"
    }
  },
  "forbidden": {
    "classes": [
      "rounded-full",
      "rounded-xl",
      "rounded-2xl",
      "rounded-3xl",
      "bg-white",
      "bg-gray-50",
      "bg-gray-100",
      "text-pink-",
      "text-green-",
      "text-blue-",
      "bg-pink-",
      "bg-green-",
      "bg-blue-",
      "shadow-[0_0_"
    ],
    "patterns": [
      "^rounded-(?:full|xl|2xl|3xl)$",
      "^bg-(?:white|gray-|pink-|green-|blue-)",
      "^text-(?:pink-|green-|blue-)"
    ],
    "reasons": {
      "rounded-full": "Gothic uses sharp angular edges, not rounded shapes",
      "bg-white": "Gothic uses dark backgrounds, never bright white",
      "text-pink-": "Gothic uses gold, blood red, and deep purple, not pink"
    }
  },
  "required": {
    "button": [
      "border-2",
      "font-serif",
      "transition-all",
      "duration-300",
      "ease-in-out"
    ],
    "card": [
      "bg-[#0a0a0a]/90",
      "border-2",
      "border-[#c9a227]/40",
      "shadow-[0_4px_20px_rgba(10,10,10,0.8)]"
    ],
    "input": [
      "border-2",
      "border-[#c9a227]/30",
      "bg-[#0a0a0a]/80",
      "text-[#c9a227]",
      "font-serif",
      "focus:border-[#c9a227]",
      "focus:outline-none"
    ]
  }
}
```

## 完整全局 CSS

```css
/* Gothic 全局样式 */

:root {
  --gothic-purple: #2d1b4e;
  --gothic-blood: #8b1a1a;
  --gothic-black: #0a0a0a;
  --gothic-gold: #c9a227;
}

/* 金色发光 */
.gothic-glow {
  text-shadow:
    0 0 10px var(--gothic-gold),
    0 0 20px rgba(201, 162, 39, 0.3);
}

/* 尖拱装饰 */
.gothic-arch {
  clip-path: polygon(0 100%, 0 20%, 50% 0, 100% 20%, 100% 100%);
}

/* 装饰边框 */
.gothic-border {
  border: 2px solid rgba(201, 162, 39, 0.4);
  box-shadow: inset 0 0 20px rgba(10, 10, 10, 0.8);
}

/* 玫瑰窗装饰 */
.gothic-rose-window {
  background: radial-gradient(
    circle,
    var(--gothic-purple) 20%,
    var(--gothic-blood) 40%,
    var(--gothic-black) 60%
  );
}
@keyframes gothic-fade-in {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes gothic-pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}

.gothic-card {
  position: relative;
  overflow: hidden;
}

.gothic-card::before {
  content: "";
  position: absolute;
  inset: 0;
  opacity: 0;
  transition: opacity 0.3s ease;
  background: linear-gradient(135deg, rgba(45, 27, 78, 0.05), transparent);
  pointer-events: none;
}

.gothic-card:hover::before {
  opacity: 1;
}

.gothic-frosted {
  backdrop-filter: blur(12px) saturate(180%);
  -webkit-backdrop-filter: blur(12px) saturate(180%);
  background: rgba(45, 27, 78, 0.08);
}

.gothic-animate-in {
  animation: gothic-fade-in 0.5s ease-out both;
}
```

## 无障碍规范（Accessibility）

```json
{
  "overall": 50,
  "contrast": {
    "score": 38,
    "ratio": 4.02,
    "meetsAA": false,
    "meetsAAA": false,
    "pairs": [
      {
        "fg": "#c9a227",
        "bg": "#0a0a0a",
        "ratio": 8.18,
        "aa": true,
        "aaa": true,
        "context": "Text on background"
      },
      {
        "fg": "#8b1a1a",
        "bg": "#0a0a0a",
        "ratio": 2.13,
        "aa": false,
        "aaa": false,
        "context": "Secondary text on background"
      },
      {
        "fg": "#c9a227",
        "bg": "#0a0a0a",
        "ratio": 8.18,
        "aa": true,
        "aaa": true,
        "context": "Muted text on background"
      },
      {
        "fg": "#c9a227",
        "bg": "#2d1b4e",
        "ratio": 6.3,
        "aa": true,
        "aaa": false,
        "context": "Text on secondary background"
      },
      {
        "fg": "#8b1a1a",
        "bg": "#2d1b4e",
        "ratio": 1.64,
        "aa": false,
        "aaa": false,
        "context": "Secondary text on secondary"
      },
      {
        "fg": "#c9a227",
        "bg": "#2d1b4e",
        "ratio": 6.3,
        "aa": true,
        "aaa": false,
        "context": "Button primary"
      },
      {
        "fg": "#c9a227",
        "bg": "#8b1a1a",
        "ratio": 3.84,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 1"
      },
      {
        "fg": "#8b1a1a",
        "bg": "#8b1a1a",
        "ratio": 1,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 1"
      },
      {
        "fg": "#c9a227",
        "bg": "#c9a227",
        "ratio": 1,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 2"
      },
      {
        "fg": "#8b1a1a",
        "bg": "#c9a227",
        "ratio": 3.84,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 2"
      },
      {
        "fg": "#c9a227",
        "bg": "#4a2d6e",
        "ratio": 4.59,
        "aa": true,
        "aaa": false,
        "context": "Text on accent 3"
      },
      {
        "fg": "#8b1a1a",
        "bg": "#4a2d6e",
        "ratio": 1.19,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 3"
      }
    ]
  },
  "readability": {
    "score": 77,
    "fontSize": "text-sm md:text-base",
    "fontWeight": "font-serif tracking-wider uppercase",
    "lineHeight": "not-evaluated"
  },
  "grade": "D"
}
```
