---
name: 订单工作台示例
colors:
  primary: "#1557B0"
  primary-foreground: "#FFFFFF"
typography:
  body:
    fontFamily: system-ui
    fontSize: 1rem
    lineHeight: 1.5
spacing:
  field: 12px
rounded:
  control: 6px
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.primary-foreground}"
    rounded: "{rounded.control}"
---

<!-- 仅示范格式。按已确认的设计替换示例值和正文，补充实际路径与必要章节，删除提示。 -->

## Overview

运营人员先核对异常订单，再处理普通订单。首屏保留待核实入口、筛选条件和处理结果。

## Colors

主色用于当前任务的首要操作。异常同时显示文字和图标，避免只靠颜色区分。

## Typography

订单号与金额保持完整，长编号可换行。辅助说明沿用正文字体，降低视觉权重。

## Layout

宽屏用紧凑表格，窄屏按订单分组。筛选条件折叠后仍显示生效项。

## Components

行内操作只处理当前订单。确认框显示订单号和后果，提交期间防止重复操作，失败时保留输入并提供重试。关闭后焦点回到触发按钮。
