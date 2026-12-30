# Outrun（Outrun 复古未来）

- **Slug**: `outrun`
- **类型**: visual · **分类**: retro
- **关键词**: Outrun、复古未来、霓虹、网格、赛车、80年代
- **排版**: [本风格间距与字号](#完整-design-tokens) · [窄屏与触控示例](../references/engineering.md#通用排版示例)

## 适用场景与特征

80年代日落、棕榈树剪影、跑车、网格地平线和复古浪潮美学。洋红与紫色霓虹、青色天空，充满速度感和怀旧未来主义。

Outrun 是一种根植于80年代流行文化的视觉美学，命名自同名电子游戏。它将夕阳、跑车、棕榈树和霓虹灯光融为一体，创造出一种永恒的复古未来主义视觉语言。

核心理念：
- 日落驾驶：橙粉紫的日落天空下永恒的公路之旅
- 霓虹速度：洋红与紫色的霓虹灯光表达速度与激情
- 网格地平线：透视网格地板延伸向无限的地平线
- 棕榈剪影：黑色棕榈树映衬渐变天空

## 注意事项

- 避免使用明亮的白色背景
- 避免使用现代简约风格
- 保留霓虹发光效果
- 避免使用柔和低饱和配色
- 避免只使用单色发光（Outrun 必须有洋红+青色的色散层次）
- 避免完全静止的网格背景（缺少速度幻觉会丢失风格核心）

## 实现要点

- 使用洋红、紫色、青色霓虹配色
- 添加日落渐变天空背景
- 使用透视网格地面效果
- 添加霓虹发光效果
- 使用粗体无衬线字体
- 添加棕榈树或跑车剪影元素
- 交互叠加双霓虹光晕：hover:shadow-[0_0_20px_#ff006e,0_0_40px_#00d4ff]（Dual Neon Glow）
- 网格或扫描线在 hover 时可用 bg-position 产生位移，制造向地平线冲刺感（Perspective Drive）
- active 状态加入轻微屏幕闪烁（active:bg-[#ff006e]/20）与短促下压反馈

## 配色

主色调：
- 洋红: #ff006e
- 紫色: #a020f0
- 青色: #00d4ff
- 黑色: #0a0a0a
- 橙色: #ff6b35

## 特殊元素

- 透视网格地板
- 日落太阳
- 棕榈树剪影
- 扫描线效果

## 动效与交互示例

- Perspective Drive: 网格或扫描线在 hover 时通过 bg-position 位移制造高速前冲幻觉。
- Dual Neon Glow: 悬停发光至少叠加洋红与青色两层阴影，形成复古霓虹色散。
- CRT Jitter: active 状态允许短促闪烁和轻微下压，模拟老式屏幕反馈。
- Horizon Tilt: 卡片交互可配合极轻微抬升和底部光带增强地平线动势。

## 完整 Design Tokens

```json
{
  "border": {
    "width": "border",
    "color": "border-[#ff006e]/50",
    "radius": "rounded-lg",
    "style": "border-solid"
  },
  "shadow": {
    "sm": "shadow-[0_0_8px_rgba(255,0,110,0.4)] md:shadow-[0_0_12px_rgba(255,0,110,0.4)]",
    "md": "shadow-[0_0_16px_rgba(255,0,110,0.5)] md:shadow-[0_0_24px_rgba(255,0,110,0.5)]",
    "lg": "shadow-[0_0_24px_rgba(255,0,110,0.6)] md:shadow-[0_0_40px_rgba(255,0,110,0.6)]",
    "none": "shadow-none",
    "hover": "hover:shadow-[0_0_32px_rgba(0,212,255,0.7)]",
    "focus": "focus:shadow-[0_0_20px_rgba(0,212,255,0.6)]",
    "colored": {
      "magenta": "shadow-[0_0_20px_rgba(255,0,110,0.6)]",
      "cyan": "shadow-[0_0_20px_rgba(0,212,255,0.6)]",
      "purple": "shadow-[0_0_20px_rgba(160,32,240,0.6)]"
    }
  },
  "interaction": {
    "transition": "transition-all duration-300 ease-in-out",
    "active": "active:scale-95",
    "hoverScale": "hover:scale-105"
  },
  "typography": {
    "heading": "font-bold tracking-widest uppercase",
    "body": "font-sans",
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
      "secondary": "bg-[#1a0a2e]",
      "accent": [
        "bg-[#ff006e]",
        "bg-[#00d4ff]",
        "bg-[#a020f0]",
        "bg-[#ff6b35]"
      ]
    },
    "text": {
      "primary": "text-[#ff006e]",
      "secondary": "text-[#00d4ff]",
      "muted": "text-[#a020f0]/70"
    },
    "button": {
      "primary": "bg-gradient-to-r from-[#ff006e] to-[#a020f0] text-white",
      "secondary": "bg-[#00d4ff]/10 text-[#00d4ff] border border-[#00d4ff]/50",
      "danger": "bg-[#ff006e] text-white"
    }
  },
  "forbidden": {
    "classes": [
      "rounded-none",
      "bg-white",
      "bg-gray-50",
      "bg-gray-100",
      "bg-[#f5f0e8]",
      "text-black",
      "text-gray-900",
      "border-black",
      "shadow-[2px_2px_0px",
      "shadow-[4px_4px_0px",
      "bg-amber-",
      "bg-stone-",
      "bg-yellow-",
      "text-amber-",
      "text-stone-"
    ],
    "patterns": [
      "^rounded-none$",
      "^shadow-\\[\\d+px_\\d+px_0px",
      "^bg-(?:white|gray-|stone-|amber-|yellow-)",
      "^text-(?:black|gray-(?:[7-9])|stone-|amber-)"
    ],
    "reasons": {
      "rounded-none": "Outrun uses rounded shapes (rounded-lg) for a retro-futuristic feel",
      "bg-white": "Outrun uses dark backgrounds with neon accents, not light colors",
      "shadow-[4px_4px_0px": "Outrun uses neon glow shadows (0_0_Xpx_rgba), not hard-edge",
      "text-black": "Outrun uses neon-colored text on dark backgrounds"
    }
  },
  "required": {
    "button": [
      "rounded-lg",
      "hover:shadow-[0_0_32px_rgba(0,212,255,0.7)]",
      "transition-all",
      "duration-300",
      "ease-in-out",
      "font-bold",
      "uppercase"
    ],
    "card": [
      "rounded-lg",
      "bg-[#0a0a0a]/80",
      "border",
      "border-[#ff006e]/50",
      "shadow-[0_0_16px_rgba(255,0,110,0.4)]"
    ],
    "input": [
      "rounded-lg",
      "border",
      "border-[#a020f0]/50",
      "bg-[#0a0a0a]/60",
      "text-[#00d4ff]",
      "focus:shadow-[0_0_20px_rgba(0,212,255,0.6)]",
      "focus:outline-none"
    ]
  }
}
```

## 完整全局 CSS

```css
/* Outrun 全局样式 */

:root {
  --outrun-magenta: #ff006e;
  --outrun-purple: #a020f0;
  --outrun-cyan: #00d4ff;
  --outrun-black: #0a0a0a;
  --outrun-orange: #ff6b35;
}

/* 霓虹发光 */
.outrun-glow {
  text-shadow:
    0 0 10px var(--outrun-magenta),
    0 0 20px var(--outrun-magenta),
    0 0 40px var(--outrun-magenta);
}

/* 网格地板 */
.outrun-grid {
  background-image:
    linear-gradient(90deg, rgba(255, 0, 110, 0.3) 1px, transparent 1px),
    linear-gradient(rgba(255, 0, 110, 0.3) 1px, transparent 1px);
  background-size: 60px 30px;
  transform: perspective(500px) rotateX(60deg);
  transform-origin: bottom;
}

/* 日落渐变 */
.outrun-sunset {
  background: linear-gradient(
    to bottom,
    #0a0a0a 0%,
    #2d0a4e 30%,
    #ff006e 60%,
    #ff6b35 100%
  );
}

/* 扫描线 */
.outrun-scanlines::after {
  content: "";
  position: absolute;
  inset: 0;
  background: repeating-linear-gradient(
    0deg,
    rgba(0, 0, 0, 0.15) 0px,
    rgba(0, 0, 0, 0.15) 1px,
    transparent 1px,
    transparent 2px
  );
  pointer-events: none;
}
@keyframes outrun-fade-in {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes outrun-pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}

.outrun-frosted {
  backdrop-filter: blur(12px) saturate(180%);
  -webkit-backdrop-filter: blur(12px) saturate(180%);
  background: rgba(255, 0, 110, 0.08);
}

.outrun-accent-corner {
  clip-path: polygon(0 0, 100% 0, 100% calc(100% - 2rem), calc(100% - 2rem) 100%, 0 100%);
}

.outrun-animate-in {
  animation: outrun-fade-in 0.5s ease-out both;
}
```

## 无障碍规范（Accessibility）

```json
{
  "overall": 47,
  "contrast": {
    "score": 30,
    "ratio": 3.78,
    "meetsAA": false,
    "meetsAAA": false,
    "pairs": [
      {
        "fg": "#ff006e",
        "bg": "#0a0a0a",
        "ratio": 5.16,
        "aa": true,
        "aaa": false,
        "context": "Text on background"
      },
      {
        "fg": "#00d4ff",
        "bg": "#0a0a0a",
        "ratio": 11.18,
        "aa": true,
        "aaa": true,
        "context": "Secondary text on background"
      },
      {
        "fg": "#a020f0",
        "bg": "#0a0a0a",
        "ratio": 3.73,
        "aa": false,
        "aaa": false,
        "context": "Muted text on background"
      },
      {
        "fg": "#ff006e",
        "bg": "#1a0a2e",
        "ratio": 4.86,
        "aa": true,
        "aaa": false,
        "context": "Text on secondary background"
      },
      {
        "fg": "#00d4ff",
        "bg": "#1a0a2e",
        "ratio": 10.53,
        "aa": true,
        "aaa": true,
        "context": "Secondary text on secondary"
      },
      {
        "fg": "#ff006e",
        "bg": "#ff006e",
        "ratio": 1,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 1"
      },
      {
        "fg": "#00d4ff",
        "bg": "#ff006e",
        "ratio": 2.17,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 1"
      },
      {
        "fg": "#ff006e",
        "bg": "#00d4ff",
        "ratio": 2.17,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 2"
      },
      {
        "fg": "#00d4ff",
        "bg": "#00d4ff",
        "ratio": 1,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 2"
      },
      {
        "fg": "#ff006e",
        "bg": "#a020f0",
        "ratio": 1.38,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 3"
      },
      {
        "fg": "#00d4ff",
        "bg": "#a020f0",
        "ratio": 3,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 3"
      },
      {
        "fg": "#ff006e",
        "bg": "#ff6b35",
        "ratio": 1.35,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 4"
      },
      {
        "fg": "#00d4ff",
        "bg": "#ff6b35",
        "ratio": 1.6,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 4"
      }
    ]
  },
  "readability": {
    "score": 87,
    "fontSize": "text-sm md:text-base",
    "fontWeight": "font-bold tracking-widest uppercase",
    "lineHeight": "not-evaluated"
  },
  "grade": "D"
}
```
