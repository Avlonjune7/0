# Material Design（材料设计）

- **Slug**: `material-design`
- **类型**: visual · **分类**: modern
- **关键词**: Material、Google、层次、动效、海拔、涟漪、卡片

## 适用场景与特征

Google 推出的设计系统，基于纸张和墨水的隐喻，强调层次、动效、大胆色彩和响应式交互，是现代移动端设计的标准。

Material Design（材料设计）是 Google 在 2014 年推出的设计语言，将数字界面比作有物理属性的纸张和墨水。

核心理念：
- 材料隐喻：界面如同有厚度的纸张，可堆叠、移动
- 海拔系统：通过阴影表达层次关系
- 大胆色彩：鲜明的主色和强调色
- 有意义的动效：动画传达空间关系和反馈

## 注意事项

- 避免使用不一致的阴影深度
- 避免使用过于柔和的配色
- 保留交互反馈
- 避免打破 8dp 网格系统
- 避免按钮缺少 active:scale-[0.98]（Material Pseudo-Ripple 是触感真实性的核心）
- 避免使用非 Material 标准缓动曲线（必须使用 cubic-bezier(0.4,0,0.2,1)）
- 避免卡片 hover 时阴影不变深（海拔变化是 Material 物理规则，不可省略）

## 实现要点

- 使用海拔阴影系统表达层次
- 应用涟漪效果作为点击反馈
- 使用大胆鲜明的色彩
- 保持 8dp 的间距网格
- 使用 Roboto 字体
- 添加有意义的微动效
- 精确双层海拔阴影：hover 时从 dp2 升至 dp8，shadow-[0_1px_3px_rgba(0,0,0,0.12),0_1px_2px_rgba(0,0,0,0.24)] → shadow-[0_14px_28px_rgba(0,0,0,0.25),0_10px_10px_rgba(0,0,0,0.22)]（Elevation Physics）
- 使用 Material 标准缓动曲线 ease-[cubic-bezier(0.4,0,0.2,1)] duration-[250ms]（Deceleration Curve）
- 按钮 active:scale-[0.98]（Pseudo-Ripple，手指下压的涟漪前奏）
- 卡片 hover:-translate-y-1 配合海拔阴影升级（Z 轴物理抬升感）

## 配色

- 主色: #6200ee (紫色)
- 主色变体: #3700b3
- 次要色: #03dac6 (青色)
- 背景: #fafafa
- 表面: #ffffff
- 错误: #b00020

## 间距

- 基于 8dp 网格
- p-2 (8px), p-4 (16px), p-6 (24px), p-8 (32px)

## 动效与交互示例

- Elevation Physics: hover 时从低海拔阴影抬升到高海拔阴影，可配合轻微 -translate-y-1 强化 Z 轴感。
- Pseudo-Ripple: active 状态至少包含 active:scale-[0.98] 或明暗下压反馈，模拟触控涟漪前奏。
- Deceleration Curve: 交互过渡优先使用 ease-[cubic-bezier(0.4,0,0.2,1)]，时长 200-300ms。
- Input Float: 输入框聚焦时标签必须平滑上浮并缩小，边框高亮同步过渡。

## 完整 Design Tokens

```json
{
  "border": {
    "width": "border",
    "color": "border-[#e0e0e0]",
    "radius": "rounded-md",
    "style": "border-solid"
  },
  "shadow": {
    "sm": "shadow-[0_1px_3px_rgba(0,0,0,0.12),0_1px_2px_rgba(0,0,0,0.14)]",
    "md": "shadow-[0_3px_6px_rgba(0,0,0,0.15),0_2px_4px_rgba(0,0,0,0.12)]",
    "lg": "shadow-[0_10px_20px_rgba(0,0,0,0.15),0_3px_6px_rgba(0,0,0,0.1)]",
    "none": "shadow-none",
    "hover": "hover:shadow-[0_14px_28px_rgba(0,0,0,0.18),0_5px_10px_rgba(0,0,0,0.12)]",
    "focus": "focus:shadow-[0_3px_6px_rgba(0,0,0,0.15),0_2px_4px_rgba(0,0,0,0.12)]",
    "colored": {
      "purple": "shadow-[0_3px_6px_rgba(98,0,238,0.25)]",
      "teal": "shadow-[0_3px_6px_rgba(3,218,198,0.25)]"
    }
  },
  "interaction": {
    "transition": "transition-all duration-200 ease-in-out",
    "active": "active:scale-[0.99]",
    "hoverScale": "hover:scale-[1.01]"
  },
  "typography": {
    "heading": "font-sans font-medium tracking-tight",
    "body": "font-sans",
    "mono": "font-mono",
    "sizes": {
      "hero": "text-4xl md:text-6xl lg:text-7xl",
      "h1": "text-3xl md:text-5xl",
      "h2": "text-2xl md:text-3xl",
      "h3": "text-xl md:text-2xl",
      "body": "text-sm md:text-base",
      "small": "text-xs md:text-sm"
    }
  },
  "spacing": {
    "section": "py-10 md:py-16 lg:py-24",
    "container": "px-4 md:px-6 lg:px-8",
    "card": "p-4 md:p-6",
    "gap": {
      "sm": "gap-2 md:gap-3",
      "md": "gap-3 md:gap-4",
      "lg": "gap-4 md:gap-6"
    }
  },
  "colors": {
    "background": {
      "primary": "bg-white",
      "secondary": "bg-[#f5f5f5]",
      "accent": [
        "bg-[#6200ee]",
        "bg-[#03dac6]",
        "bg-[#018786]",
        "bg-[#bb86fc]"
      ]
    },
    "text": {
      "primary": "text-[#212121]",
      "secondary": "text-[#757575]",
      "muted": "text-[#9e9e9e]"
    },
    "button": {
      "primary": "bg-[#6200ee] text-white",
      "secondary": "bg-transparent text-[#6200ee] border border-[#6200ee]",
      "danger": "bg-[#b00020] text-white"
    }
  },
  "forbidden": {
    "classes": [
      "rounded-none",
      "border-black",
      "border-4",
      "shadow-[2px_2px_0px",
      "shadow-[4px_4px_0px",
      "shadow-[8px_8px_0px",
      "font-black",
      "font-serif",
      "bg-gradient-to-r",
      "bg-gradient-to-l"
    ],
    "patterns": [
      "^rounded-none$",
      "^shadow-\\[\\d+px_\\d+px_0px",
      "^font-(?:black|serif)$",
      "^border-(?:black|4)$"
    ],
    "reasons": {
      "rounded-none": "Material Design uses subtle rounding (rounded-md) for card elevation",
      "shadow-[4px_4px_0px": "Material Design uses elevation-based blur shadows, not hard-edge",
      "border-black": "Material Design uses subtle gray borders or relies on elevation shadows",
      "font-serif": "Material Design uses clean sans-serif typography (Roboto-style)"
    }
  },
  "required": {
    "button": [
      "rounded-full",
      "hover:shadow-lg",
      "transition-all",
      "duration-200",
      "font-medium"
    ],
    "card": [
      "rounded-xl",
      "bg-white"
    ],
    "input": [
      "rounded-md",
      "border-gray-400",
      "bg-transparent",
      "focus:border-[#1976d2]",
      "focus:outline-none"
    ]
  }
}
```

## 完整全局 CSS

```css
/* Material Design 全局样式 */

:root {
  --md-primary: #6200ee;
  --md-primary-variant: #3700b3;
  --md-secondary: #03dac6;
  --md-secondary-variant: #018786;
  --md-background: #fafafa;
  --md-surface: #ffffff;
  --md-error: #b00020;
}

/* 海拔阴影系统 */
.md-elevation-1 {
  box-shadow: 0 1px 3px rgba(0,0,0,0.12), 0 1px 2px rgba(0,0,0,0.24);
}

.md-elevation-2 {
  box-shadow: 0 3px 6px rgba(0,0,0,0.16), 0 3px 6px rgba(0,0,0,0.23);
}

.md-elevation-3 {
  box-shadow: 0 10px 20px rgba(0,0,0,0.19), 0 6px 6px rgba(0,0,0,0.23);
}

.md-elevation-4 {
  box-shadow: 0 14px 28px rgba(0,0,0,0.25), 0 10px 10px rgba(0,0,0,0.22);
}

/* 涟漪效果基础 */
.md-ripple {
  position: relative;
  overflow: hidden;
}

/* 浮动标签输入框 */
.md-text-field {
  background: #f5f5f5;
  border-radius: 4px 4px 0 0;
  border-bottom: 2px solid #9e9e9e;
}

.md-text-field:focus {
  border-bottom-color: var(--md-primary);
}
@keyframes material-design-fade-in {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes material-design-pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}

.material-design-card {
  position: relative;
  overflow: hidden;
}

.material-design-card::before {
  content: "";
  position: absolute;
  inset: 0;
  opacity: 0;
  transition: opacity 0.3s ease;
  background: linear-gradient(135deg, rgba(98, 0, 238, 0.05), transparent);
  pointer-events: none;
}

.material-design-card:hover::before {
  opacity: 1;
}

.material-design-gradient {
  background: linear-gradient(135deg, #6200ee, #ff0266);
}

.material-design-gradient-text {
  background: linear-gradient(135deg, #6200ee, #ff0266);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.material-design-frosted {
  backdrop-filter: blur(12px) saturate(180%);
  -webkit-backdrop-filter: blur(12px) saturate(180%);
  background: rgba(98, 0, 238, 0.08);
}

.material-design-accent-corner {
  clip-path: polygon(0 0, 100% 0, 100% calc(100% - 2rem), calc(100% - 2rem) 100%, 0 100%);
}

.material-design-animate-in {
  animation: material-design-fade-in 0.5s ease-out both;
}
```

## 无障碍规范（Accessibility）

```json
{
  "overall": 57,
  "contrast": {
    "score": 45,
    "ratio": 5.57,
    "meetsAA": false,
    "meetsAAA": false,
    "pairs": [
      {
        "fg": "#212121",
        "bg": "#ffffff",
        "ratio": 16.1,
        "aa": true,
        "aaa": true,
        "context": "Text on background"
      },
      {
        "fg": "#757575",
        "bg": "#ffffff",
        "ratio": 4.61,
        "aa": true,
        "aaa": false,
        "context": "Secondary text on background"
      },
      {
        "fg": "#9e9e9e",
        "bg": "#ffffff",
        "ratio": 2.68,
        "aa": false,
        "aaa": false,
        "context": "Muted text on background"
      },
      {
        "fg": "#212121",
        "bg": "#f5f5f5",
        "ratio": 14.77,
        "aa": true,
        "aaa": true,
        "context": "Text on secondary background"
      },
      {
        "fg": "#757575",
        "bg": "#f5f5f5",
        "ratio": 4.23,
        "aa": false,
        "aaa": false,
        "context": "Secondary text on secondary"
      },
      {
        "fg": "#ffffff",
        "bg": "#6200ee",
        "ratio": 7.63,
        "aa": true,
        "aaa": true,
        "context": "Button primary"
      },
      {
        "fg": "#212121",
        "bg": "#6200ee",
        "ratio": 2.11,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 1"
      },
      {
        "fg": "#757575",
        "bg": "#6200ee",
        "ratio": 1.65,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 1"
      },
      {
        "fg": "#212121",
        "bg": "#03dac6",
        "ratio": 9.08,
        "aa": true,
        "aaa": true,
        "context": "Text on accent 2"
      },
      {
        "fg": "#757575",
        "bg": "#03dac6",
        "ratio": 2.6,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 2"
      },
      {
        "fg": "#212121",
        "bg": "#018786",
        "ratio": 3.69,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 3"
      },
      {
        "fg": "#757575",
        "bg": "#018786",
        "ratio": 1.06,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 3"
      },
      {
        "fg": "#212121",
        "bg": "#bb86fc",
        "ratio": 6.08,
        "aa": true,
        "aaa": false,
        "context": "Text on accent 4"
      },
      {
        "fg": "#757575",
        "bg": "#bb86fc",
        "ratio": 1.74,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 4"
      }
    ]
  },
  "readability": {
    "score": 85,
    "fontSize": "text-sm md:text-base",
    "fontWeight": "font-sans font-medium tracking-tight",
    "lineHeight": "not-evaluated"
  },
  "grade": "D"
}
```
