# 图像生成提示词（xhs-visual-kit）

## 1. 母版锁定前缀（多页图文每条提示词都必须复制）

```text
Series visual master lock: create one page of the same Xiaohongshu carousel series, 1080x1440px, strict 3:4 vertical portrait canvas, no square, no landscape, no crop, no extra border. Keep identical canvas ratio, identical safe margins, identical typography system, identical page-number position, identical color tokens, identical card radius, identical line weight, and identical icon style across all pages. Use a 12-column grid and 8px spacing system. Keep text-safe zones clean and high contrast. This page belongs to the same visual series as the other pages; only the main visual and information structure may change.
```

每页提示词还要写：
- 沿用元素：背景、色彩、字体、角标、页码、卡片、线条、图标。
- 本页变化：只写本页独有主视觉和信息结构。
- 比例限制：`1080x1440px, strict 3:4 vertical portrait, no square, no landscape`。

## 2. 单页提示词结构

```text
[母版锁定前缀]

生成一张 1080x1440px、strict 3:4 vertical portrait 的小红书图文页面。
主题：[主题]
页面任务：[封面 / 痛点 / 认知 / 方法 / 案例 / 操作 / 总结 / 引导]
风格：[风格名称]（主 + 辅）
布局：[标题区 + 主视觉区 + 信息区] 的位置与占比
文字区域：[标题位置、正文位置、安全留白；明确不生成真实中文正文时写“只保留文字占位区”]
配色：[背景色 / 主文字 / 辅助文字 / 强调色；强调色只用在哪]
字体：[中文标题粗黑 + 正文无衬线 + 英文注释]
视觉元素：[具体元素，2–4 个]
质感：[玻璃 / 磨砂 / 金属 / 纸感 / 屏幕光]
比例限制：no square, no landscape, no crop, no extra border
一致性限制：no inconsistent margins, no different template, no random layout shift
限制：[其他负面要求]
```

写作要点：写视觉做法（留白比例、标题占比、元素位置、强调色用在哪），不要只堆“高级 / 科技 / 极简”。

## 3. 通用负面提示词

```text
不要廉价蓝紫渐变，不要随机霓虹线条，不要文字变形，不要小字堆积，不要 PPT bullet 列表，不要塑料质感，不要儿童卡通，不要低清晰度，不要过度装饰，不要元素遮挡标题，不要页码喧宾夺主，不要方图，不要横图，不要裁切，不要改变画幅比例，不要改变安全边距，不要每页换模板，不要随机改变页码位置，不要不一致的卡片圆角，不要不一致的线条粗细。
```

英文简版：`no square, no landscape, no crop, no extra border, no inconsistent margins, no different template, no random layout shift, no purple-blue cheap gradient, no random neon, no garbled text, no tiny text.`

## 4. 常用风格提示词片段（可拼接进单页结构）

**深色科技杂志风**
> 黑色和深灰背景，极细网格和结构线，右下角抽象 Agent 网络 / 代码窗口 / 数据流作为主视觉，左上保留大标题安全区，标题粗黑体无衬线，正文小号 Inter 风格，银白灰为主，少量荧光绿强调关键词、编号或连线。像高端 AI 产品发布杂志封面，留白清晰。

**黑白灰 + 荧光绿冲击风**
> 纯黑或近黑背景，标题区占画面 40%，超大粗黑体，标题中只有一个关键词用荧光绿突出；少量细线、编号和几何切割，形成犀利、克制、有攻击性的视觉；底部一行小注释占位；强对比和高级留白。

**Notion 高级卡片风**
> 浅灰或米白背景，多张低圆角白色卡片有秩序排列，包含标签、步骤、引用块、checkbox、目录感结构；顶部清晰大标题区，中部 3–5 张卡片，底部小号注释；干净无衬线，黑字灰字分层，少量蓝灰或薄荷绿强调。

**液态玻璃 / 弥散极光风**
> 深色背景，低饱和蓝绿 / 粉橙弥散极光从边缘柔和扩散，前景一块半透明液态玻璃面板，标题区在清晰暗色区域，40% 以上留白；现代无衬线；光效柔和高级，不盖住文字。

**反差冲击封面风**
> 左右对比结构：左侧错误旧方式用低饱和红和暗色阴影，右侧正确新方式用低饱和绿和清晰结构；中央或顶部超大标题占位形成一眼停住的反差；粗黑体、强分割线、少量对勾和叉号。

**架构图 / 系统拆解风**
> 深色背景，顶部一句结论标题占位，中部模块化架构图：输入、处理、工具、数据、输出五类节点，绿色或电光蓝细线连接；节点用白色或深灰玻璃卡片，层级清楚，箭头方向明确；底部结果区和小注释。

**白底杂志风**
> 米白或纯白背景，大量留白，左上或中部大标题占位，右下极简图形或引用注释；黑、灰、少量红或蓝强调，细线组织版面，像杂志专栏而不是 PPT 标题页。

**红绿对错对比风**
> 顶部一句结论标题占位，下方左右两栏对比：左侧错误示范低饱和红暗色卡片，右侧正确示范低饱和绿清晰卡片；中间细分隔线，卡片内保留短句占位。

**赛博档案 / 黑客文件风**
> 黑色背景，像技术实验档案：文件编号、终端窗口、系统日志、扫描线、暗绿色状态灯；标题区左上，粗体无衬线，局部等宽字体做技术注释；神秘、硬核、实验感，但文字区域清晰。

**个人品牌宣言风**
> 黑白灰背景，左侧一句大宣言，右侧抽象头像或个人符号，下方个人标签和签名，小号英文注释，细线框，克制锋利。

## 5. 中文文字处理

- 图像模型中文不稳定时，先要“可排版底图 + 清晰文字安全区 + 占位块”，中文由后期叠加（HTML/Pillow/排版工具），并在交付说明里写明。
- 若让模型直接出字：标题要 ≤2 行、正文 ≤2–4 行、字号大，并在提示词里写“文字清晰、无变形、无错字”。
- 生成后逐张检查：比例、字是否变形、元素是否遮挡标题、是否和上下页同一套。

## 6. 出图流程（给做图 skill 用）

1. 写统一视觉母版 → 2. 先出 1 张视觉确认图（默认封面）→ 3. 用户确认风格/构图/色彩/信息密度 → 4. 批量出全套 → 5. 逐张查比例与可读性 → 6. 记录每页提示词作为返工依据。
用户明确说“不用确认，直接出全套”才可跳过第 3 步。
