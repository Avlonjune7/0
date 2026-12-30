# Luxury Retail（奢品零售）

- **Slug**: `luxury-retail`
- **类型**: visual · **分类**: modern
- **关键词**: 奢侈品、高端、品牌、零售、大留白、衬线
- **排版**: [本风格间距与字号](#完整-design-tokens) · [窄屏与触控示例](../references/engineering.md#通用排版示例)

## 适用场景与特征

高端零售与奢侈品牌风格，大面积留白搭配衬线字体，金色与大理石质感传递尊贵感。

Luxury Retail 的设计哲学源自高端时装与珠宝零售。

核心理念：
- 克制即尊贵：越少的元素越能传递高端感，留白是最昂贵的设计语言
- 衬线权威感：使用衬线字体建立品牌的历史感和工艺传承
- 金色点缀：金色仅作为点缀色出现在关键交互和分隔线上
- 触感质地：通过微妙的纹理和渐变暗示材质的精致

## 注意事项

- 避免使用饱和度高的彩色（破坏高端感）
- 避免使用无衬线粗体作为主标题
- 避免使用圆角超过 rounded-sm（奢品倾向直角或微圆角）
- 避免大面积使用金色（金色只能是点缀）
- 避免使用表情符号或卡通图形
- 避免使用小尺寸产品图（奢品图片必须大而清晰）

## 实现要点

- 使用暖白背景 bg-[#faf9f6] 而非纯白
- 标题使用衬线字体 font-serif text-[#1a1a1a]
- 金色点缀仅限边框、分隔线和图标：border-[#c9a96e] 或 text-[#c9a96e]
- 产品图片使用大面积展示，至少 aspect-[3/4]
- 按钮使用细边框样式 border border-[#1a1a1a] bg-transparent hover:bg-[#1a1a1a] hover:text-white
- 正文使用 tracking-wide 和 leading-relaxed 增加优雅感
- 使用 1px 分隔线 border-[#e8e0d4] 代替粗分割

## 细节约定
- 标题必须使用衬线字体
- 背景必须使用暖白色 #faf9f6，不能用纯白
- 金色 #c9a96e 只能作为强调色，用于边框、分隔线和少量文字
- 产品图片必须足够大（至少使用 aspect-[3/4]）
- 按钮必须使用描边样式，不能填充；hover 时反转为实心样式
- 所有文字都应采用宽松的字距和行距

## 响应式布局
- 移动端：全宽 Hero，产品卡片纵向排列
- 桌面：2-3 列编辑式网格

## 完整 Design Tokens

```json
{
  "border": {
    "width": "border",
    "color": "border-[#e8e0d4]",
    "radius": "rounded-sm",
    "style": "border-solid"
  },
  "shadow": {
    "sm": "shadow-none",
    "md": "shadow-none",
    "lg": "shadow-none",
    "none": "shadow-none",
    "hover": "hover:shadow-none",
    "focus": "focus:shadow-none",
    "colored": {}
  },
  "interaction": {
    "transition": "transition-all duration-300",
    "active": "active:scale-95",
    "hoverOpacity": "hover:opacity-80"
  },
  "typography": {
    "heading": "font-serif text-[#1a1a1a] tracking-wide",
    "body": "text-[#8b7355] tracking-wide leading-relaxed",
    "mono": "font-mono text-sm",
    "sizes": {
      "hero": "text-4xl md:text-5xl lg:text-6xl",
      "h1": "text-3xl md:text-4xl lg:text-5xl",
      "h2": "text-2xl md:text-3xl",
      "h3": "text-lg md:text-xl",
      "body": "text-sm md:text-base",
      "small": "text-xs"
    }
  },
  "spacing": {
    "section": "py-16 md:py-24",
    "container": "px-6 md:px-8",
    "card": "p-0",
    "gap": {
      "sm": "gap-4",
      "md": "gap-8",
      "lg": "gap-16"
    }
  },
  "colors": {
    "background": {
      "primary": "bg-[#faf9f6]",
      "secondary": "bg-[#f0ece4]",
      "accent": [
        "bg-[#1a1a1a]",
        "bg-[#c9a96e]"
      ]
    },
    "text": {
      "primary": "text-[#1a1a1a]",
      "secondary": "text-[#8b7355]",
      "muted": "text-[#c9a96e]"
    },
    "button": {
      "primary": "border border-[#1a1a1a] text-[#1a1a1a] bg-transparent",
      "secondary": "bg-[#1a1a1a] text-[#faf9f6]"
    }
  },
  "forbidden": {
    "classes": [
      "rounded-lg",
      "rounded-xl",
      "rounded-2xl",
      "rounded-full",
      "bg-blue-500",
      "bg-red-500",
      "shadow-2xl"
    ],
    "patterns": [
      "^rounded-(?:lg|xl|2xl|3xl|full)",
      "^bg-(?:blue|red|green|yellow|purple|pink)-\\d+",
      "^shadow-(?:lg|xl|2xl)"
    ],
    "reasons": {
      "rounded-lg": "Luxury style uses sharp or micro-rounded corners (rounded-sm max)",
      "bg-blue-500": "Luxury style avoids saturated colors; use gold #c9a96e or muted tones",
      "shadow-2xl": "Luxury style avoids heavy shadows; uses clean lines and borders"
    }
  },
  "required": {
    "button": [
      "border",
      "tracking-[0.2em]",
      "uppercase",
      "hover:bg-[#1a1a1a]",
      "hover:text-[#faf9f6]",
      "transition-all",
      "duration-300"
    ],
    "card": [
      "bg-[#faf9f6]",
      "rounded-sm"
    ],
    "input": [
      "bg-transparent",
      "border-b",
      "border-[#c9a96e]",
      "text-[#1a1a1a]",
      "placeholder:text-[#8b7355]",
      "focus:outline-none",
      "focus:border-[#1a1a1a]",
      "tracking-wide"
    ]
  }
}
```

## 完整全局 CSS

```css
.luxury-divider {
  height: 1px;
  background: linear-gradient(to right, transparent, #c9a96e, transparent);
  margin: 2rem 0;
}
/* Luxury Retail Design Tokens */
:root {
  --luxury-retail-primary: #faf9f6;
  --luxury-retail-secondary: #1a1a1a;
  --luxury-retail-accent: #c9a96e;
  --luxury-retail-glow: rgba(250, 249, 246, 0.3);
}

@keyframes luxury-retail-fade-in {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes luxury-retail-pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}

.luxury-retail-card {
  position: relative;
  overflow: hidden;
}

.luxury-retail-card::before {
  content: "";
  position: absolute;
  inset: 0;
  opacity: 0;
  transition: opacity 0.3s ease;
  background: linear-gradient(135deg, rgba(250, 249, 246, 0.05), transparent);
  pointer-events: none;
}

.luxury-retail-card:hover::before {
  opacity: 1;
}

.luxury-retail-frosted {
  backdrop-filter: blur(12px) saturate(180%);
  -webkit-backdrop-filter: blur(12px) saturate(180%);
  background: rgba(250, 249, 246, 0.08);
}

.luxury-retail-accent-corner {
  clip-path: polygon(0 0, 100% 0, 100% calc(100% - 2rem), calc(100% - 2rem) 100%, 0 100%);
}

.luxury-retail-animate-in {
  animation: luxury-retail-fade-in 0.5s ease-out both;
}
```

## 无障碍规范（Accessibility）

```json
{
  "overall": 53,
  "contrast": {
    "score": 42,
    "ratio": 6.24,
    "meetsAA": false,
    "meetsAAA": false,
    "pairs": [
      {
        "fg": "#1a1a1a",
        "bg": "#faf9f6",
        "ratio": 16.53,
        "aa": true,
        "aaa": true,
        "context": "Text on background"
      },
      {
        "fg": "#8b7355",
        "bg": "#faf9f6",
        "ratio": 4.26,
        "aa": false,
        "aaa": false,
        "context": "Secondary text on background"
      },
      {
        "fg": "#c9a96e",
        "bg": "#faf9f6",
        "ratio": 2.13,
        "aa": false,
        "aaa": false,
        "context": "Muted text on background"
      },
      {
        "fg": "#1a1a1a",
        "bg": "#f0ece4",
        "ratio": 14.77,
        "aa": true,
        "aaa": true,
        "context": "Text on secondary background"
      },
      {
        "fg": "#8b7355",
        "bg": "#f0ece4",
        "ratio": 3.81,
        "aa": false,
        "aaa": false,
        "context": "Secondary text on secondary"
      },
      {
        "fg": "#1a1a1a",
        "bg": "#1a1a1a",
        "ratio": 1,
        "aa": false,
        "aaa": false,
        "context": "Text on accent 1"
      },
      {
        "fg": "#8b7355",
        "bg": "#1a1a1a",
        "ratio": 3.88,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 1"
      },
      {
        "fg": "#1a1a1a",
        "bg": "#c9a96e",
        "ratio": 7.78,
        "aa": true,
        "aaa": true,
        "context": "Text on accent 2"
      },
      {
        "fg": "#8b7355",
        "bg": "#c9a96e",
        "ratio": 2,
        "aa": false,
        "aaa": false,
        "context": "Alt text on accent 2"
      }
    ]
  },
  "readability": {
    "score": 80,
    "fontSize": "text-sm md:text-base",
    "fontWeight": "font-serif text-[#1a1a1a] tracking-wide",
    "lineHeight": "not-evaluated"
  },
  "grade": "D"
}
```
