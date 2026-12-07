# z-writing-editor：绝不代写初稿的 AI 编辑部

一个独立、通用、模型无关的「人类主笔 + AI 编辑」写作 Skill（灵感源自 Anthropic 工程师 Felix Rieseberg 的写作方法《The slop machine is a great editor》）。

它刻意**拒绝替你写初稿**，把大模型放回最擅长的四个位置：**思考陪练、结构骨架顾问、独立干净上下文的冷酷文字编辑、以及局部磨句搭档**。适用于深度长文、博客、观点文章、PRD、工作汇报、演讲稿与重要邮件。

## 为什么做这个 Skill

直接让 AI 一口气生成长文，常常产出四平八稳、像「电梯背景音乐」一样的模板文本；自己写完丢给同一个聊天窗口审稿，模型又会顺着前期上下文一味附和。

`z-writing-editor` 用三层机制把这套人机分工固定下来：

1. **严格禁代写边界**：聊观点（Stage 1）与搭骨架（Stage 2）阶段锁死禁止输出正文段落；初稿阶段（Stage 3）主动退场把键盘交还给人类；审稿阶段（Stage 4）绝不擅自通篇覆盖重写。
2. **文件状态机接力**：写作过程拆成 `01-thinking.md` → `02-outline.md` → `03-draft.md` → `04-review.md` → `05-revised.md`，跨天中断也能无缝续接，并支持任意阶段空降。
3. **独立子代理冷酷审稿**：进入 Stage 4 时，自动拉起零历史上下文的独立 Subagent，只读初稿与读者画像，给出第一读者卡点、斯蒂芬·金 10% 瘦身清单与最高杠杆的 3 个修改抓手；辅以零依赖 Python 脚本校验实际削减比例与水词密度。

## 快速安装

```bash
# 通过 skills CLI 安装（需要 Node.js）
npx skills add tjxj/z-skills --skill z-writing-editor
```

或手动复制目录到你的 Agent skills 目录：

```bash
git clone https://github.com/tjxj/z-skills.git
cp -R z-skills/z-writing-editor "/path/to/your/.agent/skills/"
```

## 五种切入方式

安装后直接用自然语言唤醒，随时可以从任意一步切入：

| 你手里的状态 | 怎么说 | 触发阶段 |
|---|---|---|
| 只有一团零散想法或语音转文字 | 「帮我理清写作思路，先别写正文：……」 | Stage 1：思想陪练 → `01-thinking.md` |
| 观点清楚，需要挑文章结构 | 「按这些观点帮我出 3 套文章骨架」 | Stage 2：骨架顾问 → `02-outline.md` |
| 大纲定了，准备自己写初稿 | 「建好初稿文件，我自己来写」 | Stage 3：人类写烂初稿 → `03-draft.md` |
| 初稿已写完，想挑刺并砍掉 10% 废话 | 「当我的冷酷编辑审改这份初稿：xxx.md」 | Stage 4：独立子代理审稿 → `04-review.md` |
| 卡在某一段觉得节奏别扭 | 「这段话读着别扭，给我 5 个局部改写版本」 | 快捷模式：局部 5 选 1 磨句 |

## 初稿体检与 10% 瘦身脚本

自带零外部依赖的 Python 3 脚本，可单独运行：

```bash
# 单稿体检：统计中英文有效字数、10% 瘦身目标、超长段落与高频水词行号
python3 z-writing-editor/scripts/draft_stats.py path/to/03-draft.md

# 修订对比：验收实际削减比例是否达到斯蒂芬·金 ≥10% 目标
python3 z-writing-editor/scripts/draft_stats.py path/to/03-draft.md --compare path/to/05-revised.md
```

## 可选：挂载个人风格卡

如果你有鲜明的个人表达习惯，不想被编辑改得过于圆滑，可把 `references/voice-profile.example.md` 复制到写作目录重命名为 `voice-profile.md` 并填写你的语感偏好与黑名单词，Stage 4 审稿时会自动尊重这份风格约束。

## 目录结构

```text
z-writing-editor/
├── SKILL.md                             # 四阶段状态机、禁代写纪律与子代理调度
├── README.md                            # 说明文档
├── agents/
│   └── cold-editor.md                   # 独立干净上下文冷酷编辑指令与五维体检表
├── references/
│   ├── structures.md                    # 6 套经典非虚构写作结构骨架库
│   ├── cut-rules.md                     # 中英文含糊词、多余副词、空过渡与套话清单
│   └── voice-profile.example.md         # 可插拔个人风格卡模板
└── scripts/
    └── draft_stats.py                   # 零依赖初稿体检与 10% 瘦身对比脚本
```
