# z-xhs-visual-kit

小红书视觉内容方法库：蒸馏自 [ziguishian/xhs-visual-director-skill](https://github.com/ziguishian/xhs-visual-director-skill)，把选风格、3:4 图文结构、标题公式、正文骨架、配色排版令牌、图像提示词和交付前自检沉淀成一套可复用的规则。适合做小红书封面、图文卡片、标题文案和配图提示词。

## 安装

```bash
npx skills add tjxj/z-skills --skill z-xhs-visual-kit
```

## 使用

对 Agent 说：

```text
给这个选题选一个小红书风格，写 1 个主推标题 + 6 个备选标题。
设计一套 8 页的 3:4 小红书图文，先锁定视觉母版，再给每页图像提示词。
```

## 里面有什么

- `SKILL.md`：五步法、内容类型 → 风格映射、页面结构、标题公式、正文骨架、视觉母版、提示词规则、交付前自检
- `references/styles.md`：24 款风格速查（适合 / 配色 / 字体 / 构图 / 示例标题）
- `references/color-layout.md`：色板令牌、字号、网格、7 种信息结构、视频迁移
- `references/copywriting.md`：标题公式、正文骨架、标签、置顶评论、合规与平台差异
- `references/prompts.md`：母版锁定前缀、单页提示词模板、负面词、风格提示词片段
- `references/checklist.md`：封面 / 内页 / 一致性 / 交付检查清单 + 6 类反模式

## 来源与许可

蒸馏自 [ziguishian/xhs-visual-director-skill](https://github.com/ziguishian/xhs-visual-director-skill)（MIT License），仅保留可复用的方法，保留原署名，见 [`LICENSE`](LICENSE)。
