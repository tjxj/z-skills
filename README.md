# z-skills

`z-skills` 是一组可复用的本地 Agent Skills，用来把常见工作流沉淀成稳定能力：网页素材采集、手写字体制作、视频下载、视频学习网页、全景音频生成、文档解析、邮件读取、表格处理、Markdown 转 Word/PDF、诗词与技术文章成书、互动科普网页、证据型资料问答、docx 模板格式刷、互动式 PPT、手写幻灯片、手写 HTML 动画、会动的解析图、名人人生轨迹长图（含地铁线版 v2、能点着玩的互动版 v3）、普通人年度轨迹长图、夯到拉排行榜、文章四格漫画配图、小红书视觉内容方法库，以及绝不代写初稿的 AI 写作编辑部

这些 Skill 面向中文创作、知识管理和自动化任务，可按需安装到支持 Agent Skills 的环境中。当前共 **29 个 Skill**，另有 [`z-life-hub`](z-life-hub/README.md) 家庭生活管理后台技能组（日记、读书笔记、健康档案、凭证、电脑管理），具体能力、依赖与执行流程以各目录的 `SKILL.md` 为准。

[互动式 PPT](#互动式-ppt) · [快速安装](#快速安装) · [Skills 一览](#skills-一览) · [AI 写作编辑部](#ai-写作编辑部绝不代写初稿) · [「动」悉万物](#动悉万物会动的解析图) · [人生轨迹长图](#人生轨迹长图) · [人生轨迹长图 v2](#人生轨迹长图-v2) · [人生轨迹长图 v3](#人生轨迹长图-v3) · [普通人年度轨迹](#普通人年度轨迹) · [夯到拉排行榜](#夯到拉排行榜) · [诗词与技术文章成书](#诗词与技术文章成书) · [使用建议](#使用建议)

## 互动式 PPT

**《纸的背面》** 从夜车上孩子的一句「爸爸，月亮为什么总跟着我们走？」开始。你可以拖动小车，看路灯和月亮在窗外怎么走。试着写几个字，再翻开最后那本书。

[![《纸的背面》影片封面，点击下载完整影片](docs/paper-showcase.jpg)](https://github.com/tjxj/z-skills/releases/download/paper-showcase-v1/z-skills-film.mp4)

**[下载互动版 HTML](https://github.com/tjxj/z-skills/releases/download/paper-showcase-v1/z-skills-interactive.html)** · **[下载完整影片 MP4 · 3 分 20 秒](https://github.com/tjxj/z-skills/releases/download/paper-showcase-v1/z-skills-film.mp4)** · **[下载三十个技能 PDF · 32 页](https://github.com/tjxj/z-skills/releases/download/paper-showcase-v1/z-skills-handbook.pdf)**

互动版下载后用电脑浏览器打开，断网也能播放。作品收录了制作时的 24 个独立技能和 6 个家庭生活技能。

### 用自己的题材做一场演示

[`z-interactive-ppt`](z-interactive-ppt/SKILL.md) 把这次创作的方法用到新题材上。讲印刷，让观众亲手对齐色版。讲语文，挪一个问号，看看整句话的意思怎么变。每次重新设计场景和交互，观众的选择会带进后面的画面。

```bash
npx skills add tjxj/z-skills --skill z-interactive-ppt
```

> 用 $z-interactive-ppt 讲清楚午高峰为什么总要排队。让观众把一个人从点单调到出餐，最后跟原来的排班比一比。用模拟数据，做成能离线播放的互动演示。

可选的离线打包脚本使用 Python 3.9+ 标准库。自动检查需要 Node.js、Playwright 和 Chromium。详见[制作和检查方法](z-interactive-ppt/references/runtime.md)。

## 快速安装

### 通过 npx skills 按需安装

需要 Node.js / npm。以通用证据问答和全景音频为例：

```bash
npx skills add tjxj/z-skills --skill z-grounded-source-qa
npx skills add tjxj/z-skills --skill z-qwen-audio-studio
```

按安装器提示选择目标 Agent。目录名与 Skill 的 `name` 不一定相同，例如 `z-poetry-book` 的 Skill 名为 `poetry-book`，其专用安装方式见下文。

### 克隆后手动安装

```bash
git clone https://github.com/tjxj/z-skills.git
cd z-skills

# 示例目标目录；请替换为你的 Agent 实际读取的 skills 目录
mkdir -p "/path/to/your/.agent/skills"

# 安装一个 Skill，保留整个目录及其资源
cp -R z-xkcd-panda-comic "/path/to/your/.agent/skills/"

# 或安装全部 Skill
cp -R z-* "/path/to/your/.agent/skills/"
```

安装后按宿主要求刷新 Skills 或开启新会话，再用自然语言描述任务，也可明确点名 Skill。复制目录只安装工作流与资源，Python 包、系统工具和模型 API 仍需按各 Skill 的说明配置。

下文脚本命令均从克隆后的仓库根目录运行；若已安装到其他目录，请相应调整脚本路径。`python3` 应指向已安装所需依赖的环境。

## Skills 一览

| Skill | 用途 | 典型触发 |
| --- | --- | --- |
| [`z-web-pack`](z-web-pack/SKILL.md) | 采集网页正文、链接、图片和视频链接，整理成本地写作素材包 | 采集网页素材、把链接正文拿到本地、做成备用写作素材包 |
| [`z-video-downloader`](z-video-downloader/SKILL.md) | 下载 YouTube、B站、微信视频号、m3u8、mp4 直链等视频 | 下载视频、下载 B站、下载 YouTube、下载 m3u8、下载视频号 |
| [`z-video-study-webpage-qwen`](z-video-study-webpage-qwen/SKILL.md) | 用转录、关键帧和 Qwen 多模态分析视频，生成图文学习网页 | 理解视频内容、视频学习总结网页、关键知识点匹配画面 |
| [`z-qwen-audio-studio`](z-qwen-audio-studio/SKILL.md) | 用 qwen-audio-3.1-tts-next 生成播客、广播剧、广告和包含环境声、音效、BGM 的完整音频 | 全景音频、双人播客、广播剧、环境声、动作音效、参考音频、TTS Next |
| [`z-smart-xparse`](z-smart-xparse/SKILL.md) | 用 xparse-cli 把 PDF、图片、Office 等文档转成 Markdown 或结构化结果 | 解析 PDF、文档转 Markdown、读取扫描件 |
| [`z-mail-reader`](z-mail-reader/SKILL.md) | 通过 IMAP 读取邮件、下载附件、摘要邮件内容、监听新邮件 | 读邮件、查收邮件、邮件摘要、监听邮件 |
| [`z-md-to-word`](z-md-to-word/SKILL.md) | 把本地 Markdown 文章转换成 Word 文档，生成 `.docx` 和 `.doc` 并做打开检查 | 转成doc、Markdown转Word、md转doc、导出Word |
| [`z-md-to-pdf`](z-md-to-pdf/SKILL.md) | 把 Markdown 排成学术、书籍、现代报告三种中文 PDF，支持指定风格、批量生成和 XeLaTeX 项目复编 | Markdown转PDF、排版成PDF、一次生成多种风格PDF |
| [`z-poetry-book`](z-poetry-book/SKILL.md) | 把诗词、古籍资料和技术文章做成有出处、可重建、逐页校验的图文书，内置六套宋式审美主题 | 编年诗传、诗词成书、技术文章样张、青瓷/墨禅/月夜/竹影模板 |
| [`z-md-excel`](z-md-excel/SKILL.md) | 把 Markdown 里的表格提取成 Excel 文件 | Markdown 表格转 Excel、导出 MD 表格 |
| [`z-excel-editor`](z-excel-editor/SKILL.md) | 读取、编辑、清洗、格式化电子表格文件 | 修改 xlsx、清洗 csv、补公式、做表格 |
| [`z-xkcd-panda-comic`](z-xkcd-panda-comic/SKILL.md) | 把文章、主题或观点改写成黑白手绘四格熊猫梗图 | 四格漫画、金馆长熊猫表情、金教授熊猫脸、熊猫梗图、文章转四格漫画 |
| [`z-interactive-ppt`](z-interactive-ppt/SKILL.md) | 把讲稿、数据或任意主题做成可自动放映、可现场操作的离线互动演示，观众的选择影响后续画面 | 互动式 PPT、酷炫的 PPT、沉浸式演示、能接手的发布会 |
| [`z-wanghong-handwritten-ppt`](z-wanghong-handwritten-ppt/SKILL.md) | 把文章或讲稿做成王虹学术手写风 16:9 单文件 HTML 幻灯片（整页版 + 逐步书写版），导出 PNG / PDF，macOS / Windows 通用 | 王虹PPT风格、王虹手写PPT、Notability学术手写幻灯片、手写网页PPT |
| [`z-wanghong-handwritten-video`](z-wanghong-handwritten-video/SKILL.md) | 直接驱动王虹手写 PPT 的原 HTML DOM，锁定预览封面字形和原布局，输出无音轨动画 MP4 | 动画版王虹PPT、王虹手写动画、Notability手写视频、手写PPT转MP4 |
| [`z-grounded-source-qa`](z-grounded-source-qa/SKILL.md) | 对任意本地 Markdown/TXT 资料做多表达式检索、证据型问答、核对和写作 | 只根据这些资料回答、按原文核对、给出出处、从访谈里找依据 |
| [`z-expense-policy-qa`](z-expense-policy-qa/SKILL.md) | 把报销与差旅制度变成可核对金额、材料、时限、例外和条款出处的问答助手，内置虚构演示制度 | 报销制度、差旅标准、这笔钱能不能报、缺什么材料 |
| [`z-sci-viz-lab`](z-sci-viz-lab/SKILL.md) | 把数学/科学概念生成可视化互动科普单页，支持多场景切换、Three.js/Canvas、单文件构建与 Cloudflare Pages 部署 | 可视化科普、互动科普实验、科学交互演示 |
| [`z-docx-format-brush`](z-docx-format-brush/SKILL.md) | 从模板 docx 提取格式指纹（字体/字号/行距/缩进/表格边框/封面/分页），统一刷到目标 docx，修复 pandoc/模型产物的格式混乱 | 格式刷、格式统一、套用模板格式、docx格式修复、公文格式 |
| [`z-dongxi`](z-dongxi/README.md) | 「动」悉万物：一段内容变一张会动的解析图，35 种图型 × 27 种风格 × 5 种画幅（3:4 公众号默认），单行 SVG 直接粘进公众号，可导出 PNG/GIF/MP4 | 动态图、动态流程图、动态SVG、动图解释、让这张图动起来、mermaid动起来、excalidraw风动图、动态甘特图、动态桑基图、层级状态机、等距图 |
| [`z-xiaohongshu-cards`](z-xiaohongshu-cards/README.md) | 小红书 3:4 风格库：13 种可复现的命名风格，文章直接出 1080×1440 PNG，新风格持续沉淀 | 小红书卡片、小红书图文、3:4 图文、小绿书配图、做成卡片、沉淀这个风格 |
| [`z-xhs-visual-kit`](z-xhs-visual-kit/README.md) | 小红书视觉内容方法库：24 款风格、3:4 图文结构、标题公式、正文骨架、配色排版令牌、图像提示词与交付前自检 | 小红书视觉、小红书封面、小红书标题、小红书文案、小红书配色排版、小红书图像提示词 |
| [`z-handwriting-font`](z-handwriting-font/README.md) | 把自己或家人的手写字做成可安装的 OpenType 字体：打印模板拍照自动切字，或从旧信件按抄录切出现有的字 | 手写字体、把字迹做成字体、家人字迹字体、手写体 otf |
| [`z-life-trajectory`](z-life-trajectory/README.md) | 把任意名人的一生做成可粘进公众号的超长动态 SVG（3:4 分屏、蛇形人生线路图、22 种内容块、50 个动态图标），还能录成 3:4 竖屏视频 | 人生轨迹、人生回顾、生平回顾、名人生平、人物时间线、XX 的一生、人生轨迹视频 |
| [`z-life-trajectory-v2`](z-life-trajectory-v2/README.md) | 人生轨迹的地铁线版：一条线从出生开到今天，换阶段就换线换色，一屏一站，屏底报「下一站」，终点收成一张人生车票；字号按手机宽度定，每个人配几幅专属插画，可粘进公众号，也能录成 3:4 竖屏视频 | 人生轨迹v2、新版人生轨迹、人生地铁线、人生地铁图、人生车票、地铁线版人生轨迹 |
| [`z-life-trajectory-v3`](z-life-trajectory-v3/README.md) | 人生轨迹的互动版：读者检票上车，点自己的年龄看他当年在干什么，在人生岔路口替他做选择，猜数字，亲手洗碗、扣杀、推雪球；年龄、每次选择、每枚印章都记在最后那张「你的车票」上；可粘进公众号，也能录成手指自动点完的 3:4 竖屏视频 | 人生轨迹v3、互动版人生轨迹、能点的人生轨迹、互动长图、人生岔路口、替他选一次、能点着玩的人生长图 |
| [`z-year-trajectory`](z-year-trajectory/README.md) | 人生轨迹的普通人版：从 ima 知识库或本地文件夹读出这一年的计划、数据表和文章，排成每个节点都带出处的年度动态长图（3:4 分屏、年度线路图、每月数据、Flag 对照），还能录成 3:4 竖屏视频 | 年度轨迹、普通人年度轨迹、年度复盘长图、年终总结长图、我的 2026、一张图看完我的一年、年度轨迹视频 |
| [`z-hang-tierlist`](z-hang-tierlist/README.md) | 给任意主题做「夯 / 顶级 / 人上人 / NPC / 拉完了」梯度榜 PNG：先广泛查资料，按加权维度打分并自动分档，每条锐评有出处；暗金、宣纸两种风格，3:4 到 16:9 多种尺寸，附逐条带链接的评分依据表 | 夯到拉、从夯到拉、夯拉排行榜、梯度榜、tier list、锐评排行、给XX排个榜 |
| [`z-writing-editor`](z-writing-editor/README.md) | 独立通用的「人类主笔 + AI 编辑」写作工作流：绝不代写初稿，专职思想陪练、骨架顾问、零上下文污染的独立冷酷编辑与局部 5 选 1 磨句，内置 10% 瘦身统计脚本与可插拔风格卡 | z-writing-editor、帮我理清写作思路、当我的写作编辑、审改我的初稿、帮我砍掉10%废话、给文章搭骨架、帮我局部磨句 |

## AI 写作编辑部（绝不代写初稿）

[z-writing-editor](z-writing-editor/README.md) 把大模型放回它最擅长的写作辅助位置：Stage 1 聊透观点（禁止写正文）→ Stage 2 对比 3–4 套经典结构骨架（禁止写正文）→ Stage 3 人类亲手写烂初稿 → Stage 4 拉起零历史上下文的独立子代理冷酷审稿，按斯蒂芬·金 10% 瘦身法则砍废话并支持局部 5 选 1 磨句。完全独立、零外部依赖，自带初稿体检与修订对比脚本，支持挂载个人风格卡。

```bash
npx skills add tjxj/z-skills --skill z-writing-editor
python3 z-writing-editor/scripts/draft_stats.py path/to/03-draft.md
python3 z-writing-editor/scripts/draft_stats.py path/to/03-draft.md --compare path/to/05-revised.md
```

## 「动」悉万物：会动的解析图

[z-dongxi](z-dongxi/README.md) 把有过程、有数字的内容演出来：RAG 的数据怎么流、HTTPS 怎么握手、钱花在哪、流量去了哪、两周排期卡在哪、几个模型谁强谁弱。给主题和内容，Agent 自动选图型和风格、写 spec、渲染、lint、截帧自检。

<p align="center">
<img src="z-dongxi/demos/svg/rag.svg" width="240"> <img src="z-dongxi/demos/svg/traffic-sankey.svg" width="240"> <img src="z-dongxi/demos/svg/launch-stat.svg" width="240">

<img src="z-dongxi/docs/types-grid.jpg" width="100%">
</p>

```bash
npx skills add tjxj/z-skills --skill z-dongxi
python3 z-dongxi/scripts/render.py --spec z-dongxi/demos/specs/rag.json --style sketch --out rag.svg --png rag.png
```

## 人生轨迹长图

[z-life-trajectory](z-life-trajectory/README.md) 把一个人的一生排成一张超长的动态 SVG：封面是蛇形人生线路图，往下每屏一个时期，用站点、计数、航线、倒计时圆环、市值柱状图、人生进度条等 22 种块把故事演出来。每屏 3:4，可以直接粘进公众号；也能录成 1080×1440 的竖屏视频，配乐在剪辑时加。

<img src="z-life-trajectory/docs/preview.jpg" width="100%">

```bash
npx skills add tjxj/z-skills --skill z-life-trajectory
python3 z-life-trajectory/scripts/lifeline.py build z-life-trajectory/examples/jensen-huang.json -o jensen.svg --strict
python3 z-life-trajectory/scripts/record.py z-life-trajectory/examples/jensen-huang.json -o jensen.mp4
```

## 人生轨迹长图 v2

[z-life-trajectory-v2](z-life-trajectory-v2/README.md) 把一个人的一生做成一条会动的地铁线：封面自动发车，童年、求学、工作各是一段有颜色的线路，换阶段就换乘；一屏一站，屏底灯牌报「下一站」；重要的人是旁边并行的另一条线，这个人离开，线就停在那一站；最后收成一张人生车票，一根条码是一年。字号按手机宽度重新定过，每个人都有自己的插画。v1 保留，两个可以同时装。

<img src="z-life-trajectory-v2/docs/preview.jpg" width="100%">

```bash
npx skills add tjxj/z-skills --skill z-life-trajectory-v2
python3 z-life-trajectory-v2/scripts/lifeline.py build z-life-trajectory-v2/examples/buffett.json -o buffett.svg --strict
python3 z-life-trajectory-v2/scripts/record.py z-life-trajectory-v2/examples/buffett.json -o buffett.mp4
```

## 人生轨迹长图 v3

[z-life-trajectory-v3](z-life-trajectory-v3/README.md) 让读者自己动手：点封面检票，列车从出生站重新开一遍；点自己的年龄，看他在你这个岁数在干什么；走到人生岔路口，先替他选一次，再揭晓他当年走了哪条路；中间还能猜数字，亲手洗碗、扣杀、推雪球。年龄、每次选择、每枚印章都记在最后那张「你的车票」上，截图就能和朋友比谁和他同路更多。不点也能看，每屏静止时都是一张完整的图。v1、v2 都保留，可以同时装。

<img src="z-life-trajectory-v3/docs/preview.jpg" width="100%">

```bash
npx skills add tjxj/z-skills --skill z-life-trajectory-v3
python3 z-life-trajectory-v3/scripts/lifeline.py build z-life-trajectory-v3/examples/buffett.json -o buffett.svg --strict
python3 z-life-trajectory-v3/scripts/lifeline.py page buffett.svg -o buffett.html --names 巴菲特
python3 z-life-trajectory-v3/scripts/record.py z-life-trajectory-v3/examples/buffett.json -o buffett.mp4
```

`page` 那条出手机预览页，在电脑上打开，点一下就能复制到公众号。

## 普通人年度轨迹

[z-year-trajectory](z-year-trajectory/README.md) 是人生轨迹的普通人版：先从 ima 知识库或本地文件夹里读出这一年的计划、数据表和文章，列成一张每条都带出处的事实表，再排成 3:4 分屏的年度动态长图。封面是年度线路图，往下有每月数据、季度节点、Flag 对照和同一年的行业大事。可以直接粘进公众号，也能录成 1080×1440 的竖屏视频。

```bash
npx skills add tjxj/z-skills --skill z-year-trajectory
python3 z-year-trajectory/scripts/make_spec.py z-year-trajectory/templates/facts.example.json --stats z-year-trajectory/templates/stats.example.json -o ahe.json
python3 z-year-trajectory/scripts/lifeline.py build ahe.json -o ahe.svg
```

<sub>示例里的人物和数字全部虚构。</sub>

## 夯到拉排行榜

[z-hang-tierlist](z-hang-tierlist/README.md) 给任意主题做一张「夯 / 顶级 / 人上人 / NPC / 拉完了」五档梯度榜 PNG。先广泛查资料（榜单、官方数据、市场数据、评测、口碑、负面实锤），按加权维度给每个候选打分，脚本复算并自动分档，每条锐评都有出处，同时生成逐条带链接的评分依据表。默认 3:4，也支持 4:5、1:1、9:16、2:3、4:3、16:9 和任意像素，有暗金、宣纸两种风格。

<img src="z-hang-tierlist/docs/preview.jpg" width="100%">

<sub>图中的品牌、数字、来源全部虚构，只用来演示版式。</sub>

```bash
npx skills add tjxj/z-skills --skill z-hang-tierlist
pip install -r z-hang-tierlist/requirements.txt && python3 -m playwright install chromium
python3 z-hang-tierlist/scripts/tierlist.py build z-hang-tierlist/examples/demo/data.json --size 3:4,16:9 --out out
```

## 小红书 3:4 风格库

[z-xiaohongshu-cards](z-xiaohongshu-cards/README.md) 把做过的图文和视频风格沉淀成可渲染的模板。选一种风格，换文字和图片，导出 1080×1440 PNG。

<img src="z-xiaohongshu-cards/docs/styles-grid.jpg" width="100%">

```bash
npx skills add tjxj/z-skills --skill z-xiaohongshu-cards
node z-xiaohongshu-cards/scripts/render.cjs z-xiaohongshu-cards/styles/legal-pad/template.html --out output
```

## z-web-pack 与 z-video-downloader 边界

`z-web-pack` 负责网页素材包采集，包含正文、正文相关链接、图片、本地阅读地图、媒体链接清单，以及受限来源恢复说明

`z-video-downloader` 负责视频下载，包含 YouTube、Bilibili、Vimeo、X/Twitter、TikTok、抖音、Instagram、Facebook、**微信视频号**、m3u8 和常见视频直链，并支持断点续传、批量清单、字幕、封面和下载历史。视频号分享链接（`weixin.qq.com/sph/`）通过在线解析服务自动获取视频地址，无需额外安装

`z-web-pack` 发现视频时只写入 `04-media-inventory.md`。如果要把视频保存到本地，把清单中的 Source URL 交给 `z-video-downloader`

### 采集网页素材

先在所用 Python 环境安装 `requests`、`beautifulsoup4`、`readability-lxml` 等依赖，完整流程见 [z-web-pack](z-web-pack/SKILL.md)。

```bash
python3 z-web-pack/scripts/collect_web_pack.py \
  --out-root "./Clippings/Reading" \
  --title "主题名" \
  --max-depth 0 \
  --max-pages 1 \
  "https://example.com/article"
```

输出里重点看：

- `README.md`
- `00-research-brief.md`
- `01-link-inventory.md`
- `02-image-inventory.md`
- `03-reading-map.md`
- `04-media-inventory.md`

### 下载视频

需要 Python 的 `requests`，平台视频另需 `yt-dlp`，音视频合并需 `ffmpeg`。平台可用性受登录态、风控和解析服务状态影响，详细策略见 [z-video-downloader](z-video-downloader/SKILL.md)。

```bash
python3 z-video-downloader/scripts/download_video.py \
  --out-root "./Video/Downloads" \
  --title "主题名" \
  "https://www.bilibili.com/video/BV..."
```

如果视频链接来自网页素材包，使用 `04-media-inventory.md` 里的 Source URL

也可以直接读取媒体清单：

```bash
python3 z-video-downloader/scripts/download_video.py \
  --inventory "/path/to/04-media-inventory.md"
```

## Qwen Audio Next 全景音频 Skill

`z-qwen-audio-studio` 调用阿里云百炼 `qwen-audio-3.1-tts-next`，支持：

- 单人叙事、商业广告、双人或多人播客、广播剧
- 环境声、动作音效和背景音乐
- 最多 3 条参考音频，通过 `@voice1`、`@voice2`、`@voice3` 引用
- WAV、MP3、PCM 输出，最高 48kHz 双声道
- 下载后自动执行 ffprobe 和 ffmpeg 完整解码验收
- API Key、Workspace ID、参考音频 Base64 和接口域名脱敏

首次使用前需准备：

1. 在阿里云百炼华北 2（北京）地域开通 `qwen-audio-3.1-tts-next`
2. 创建该地域可用的 API Key
3. 获取 API Key 所在业务空间的 Workspace ID
4. 安装 Python 3.9+、`requests`、`ffmpeg` 和 `ffprobe`
5. 在私有终端会话设置环境变量

```bash
export DASHSCOPE_API_KEY="your-api-key"
export SFM_WORKSPACE_ID="your-workspace-id"
python3 z-qwen-audio-studio/scripts/qwen_audio_studio.py doctor
```

`doctor` 只显示依赖和环境变量是否已配置，不显示凭据内容。完整准备流程见 [环境准备说明](z-qwen-audio-studio/references/setup.md)。

## Markdown 转 Word Skill

`z-md-to-word` 用来把本地 Markdown 文章转换成 Word 文档，适合公众号文章、Obsidian 笔记、商单稿件和需要交付 `.doc` / `.docx` 的场景。

它会自动处理几个常见问题：

- 保留 Markdown 标题、作者和日期
- 写入远程图片和本地图片
- 跳过空上传占位符
- 修正常见列表识别问题
- 生成后检查文档是否能打开和渲染

默认输出：

```text
output/doc/<原文件名>.docx
output/doc/<原文件名>.doc
```

## 诗词与技术文章成书

[z-poetry-book](z-poetry-book/README.md) 将诗词、古籍资料、Markdown 技术文章和课程讲义制作成有出处、可重建的 LaTeX PDF，保留来源清单、图片、构建文件、校验报告与预览图。

| 主题 ID | 名称 | 风格 |
| --- | --- | --- |
| `song-mist` | 烟雨留白 | 米白、淡墨、远山、江面与朱印；默认主题 |
| `celadon` | 青瓷天青 | 青灰纸色、天青层山 |
| `ink-zen` | 墨禅寂照 | 灰白、墨山、圆相与墨评 |
| `cinnabar-seal` | 朱砂印谱 | 米纸、朱砂、鉴藏印章 |
| `moon-river` | 月夜赤壁 | 蓝灰、明月、江水与夜航 |
| `bamboo` | 竹影清风 | 淡青绿、疏竹与叶影 |

![Poetry Book 六套主题预览](z-poetry-book/docs/images/theme-gallery.png)

默认简体中文横排。诗词书稿使用带来源的结构化 JSON；技术文章可直接读取受支持的 Markdown 结构。

专用安装器默认安装到 `~/.agents/skills/poetry-book/`：

```bash
# 在仓库根目录运行
python3 z-poetry-book/scripts/install.py
```

先按 [环境要求](z-poetry-book/README.md#环境要求) 配置 `latexmk`、LuaLaTeX、Ghostscript、中文字体和 Python 依赖，再从仓库根目录构建：

```bash
# 诗词或文集：使用仓库自带示例
python3 z-poetry-book/scripts/render_book.py \
  --input "z-poetry-book/examples/book.json" \
  --theme song-mist \
  --output "./output/poetry-demo"

# 技术文章：替换为你的 Markdown 文件
python3 z-poetry-book/scripts/render_article.py \
  --input "/absolute/path/article.md" \
  --theme celadon \
  --title "文章主标题" \
  --author "作者或栏目名" \
  --output "./output/article-demo"
```

输出目录须为空或不存在。交付前应确认 `validation-report.json` 的 `passed` 为 `true`，并查看封面和代表页面。当前 Markdown 模式的范围与限制、离线重建和完整案例见 [详细说明](z-poetry-book/README.md)。

## docx 格式刷 Skill

`z-docx-format-brush` 用来把一份模板 docx 的格式"刷"到另一份 docx 上，核心思想是格式参数从模板实测提取、收敛到唯一出口应用

典型场景：

- 修复 pandoc / 大模型产出的格式混乱 docx（字体混排、标题带蓝色、表格无边框、引号反向）
- 参照模板从零生成格式一致的公文类文档
- 诊断两份 docx 的格式差异

三步工作流：

```bash
# 1. 解剖模板 → 格式指纹 JSON
python3 z-docx-format-brush/scripts/extract_fingerprint.py 模板.docx --json fp.json

# 2A. 从零新建：结构化内容统一经过格式工厂
python3 z-docx-format-brush/scripts/gen_from_template.py content.json --config fp.json --out 新文档.docx

# 2B. 修复已有文档：五层格式刷（样式/段落/封面/表格/文字）
python3 z-docx-format-brush/scripts/apply_format.py 目标.docx --config fp.json

# 3. 执行基础格式检查；模板一致性还需结合格式指纹和渲染结果复核
python3 z-docx-format-brush/scripts/verify_format.py 目标.docx
```

详细方法论和踩坑记录见 [docx 格式刷说明](z-docx-format-brush/README.md)

## 熊猫四格漫画 Skill

`z-xkcd-panda-comic` 用来把文章或主题变成一张 2x2 四格漫画，默认风格是：

- 黑白手绘漫画
- 金馆长熊猫表情味 / 金教授熊猫脸
- 中文短对白
- xkcd 式冷幽默节奏
- 适合插入公众号、Obsidian、Markdown 文章

它会先提炼文章核心观点，再设计四格节奏：

1. 设定痛点或误会
2. 普通办法暴露荒诞
3. 熊猫角色给出解决动作
4. 用一句话收束核心观点

目录内包含一张参考风格图：

```text
z-xkcd-panda-comic/assets/reference-codex-computer-housekeeper-panda-comic.png
```

## z-life-hub 家庭生活管理后台

[`z-life-hub/`](z-life-hub/README.md) 是一组生活类 Skill，在 WorkBuddy 上实测，数据全部存进腾讯文档「生活后台」文件夹，手机上随时能看能记：`personal-diary`（日记）、`family-ledger`（记账）、`reading-notes`（读书笔记）、`family-health-archive`（健康档案）、`voucher-vault`（各种凭证）、`mac-butler`（电脑管理）

```bash
npx skills add tjxj/z-skills --skill personal-diary
```

## 使用建议

部分 Skill 保留了作者本机的路径和外部能力约定。首次使用时，应把 `/Users/zz/...` 等路径替换为自己的工作区、Python 环境与输出目录；被引用的外部 Skill 或服务需另行准备。本仓库没有统一的一键依赖安装脚本。

- 每个 skill 都以自己的 `SKILL.md` 为准
- 有脚本的 skill 优先使用脚本，避免手工重复操作
- 处理外部文件、邮件、视频和网页时，先确认路径、链接和权限
- 生成文章或图片后，尽量做一次实际查看或运行验证
- 网页素材采集和视频下载分开维护，降低单个 skill 的复杂度
- 视频平台风控、cookie、画质、播放列表等逻辑统一放在 `z-video-downloader`
- `z-web-pack` 的媒体清单只做发现和转交提示，避免采集资料时意外下载大文件
- 单篇新闻默认使用保守采集模式；遇到付费墙或验证码时保留受限说明，再补公开来源
- 视频下载支持 `.part` 续传；输入无效时会在创建空目录前停止

## 目录结构

```text
z-skills/
  docs/
    index.html
    paper-showcase.jpg
  z-poetry-book/
    SKILL.md
    README.md
    assets/
    scripts/
    examples/
    tests/
    docs/
  z-interactive-ppt/
    SKILL.md
    agents/
    assets/
    references/
    scripts/
  z-wanghong-handwritten-ppt/
    SKILL.md
    templates/
    assets/
    examples/
    references/
    scripts/
    evals/
    tests/
  z-wanghong-handwritten-video/
    SKILL.md
    scripts/
    examples/
    references/
    tests/
    evals/
  z-handwriting-font/
    SKILL.md
    README.md
    scripts/
    assets/
    tests/
  z-hang-tierlist/
    SKILL.md
    README.md
    scripts/
    assets/
    references/
    examples/
    docs/
  z-writing-editor/
    SKILL.md
    README.md
    agents/
    references/
    scripts/
  z-life-trajectory/
    SKILL.md
    README.md
    scripts/
    references/
    examples/
    docs/
  z-life-trajectory-v2/
    SKILL.md
    README.md
    scripts/
    references/
    examples/
    docs/
  z-life-trajectory-v3/
    SKILL.md
    README.md
    scripts/
    references/
    examples/
    docs/
  z-year-trajectory/
    SKILL.md
    README.md
    scripts/
    references/
    templates/
  z-xiaohongshu-cards/
    SKILL.md
    README.md
    styles/
    scripts/
    references/
    docs/
  z-xhs-visual-kit/
    SKILL.md
    README.md
    references/
  z-xkcd-panda-comic/
    SKILL.md
    assets/
    evals/
  z-docx-format-brush/
    SKILL.md
    README.md
    scripts/
  z-md-to-word/
    SKILL.md
    README.md
    scripts/
    evals/
  z-video-downloader/
    SKILL.md
    scripts/
    tests/
  z-video-study-webpage-qwen/
    SKILL.md
    scripts/
    tests/
  z-qwen-audio-studio/
    SKILL.md
    agents/
    references/
    scripts/
    tests/
    evals/
  z-grounded-source-qa/
    SKILL.md
    README.md
    scripts/
    references/
    tests/
    evals/
  z-expense-policy-qa/
    SKILL.md
    references/
    scripts/
    examples/
    tests/
    evals/
  ...
```

## 维护方式

新增 skill 时建议包含：

- `SKILL.md`：触发词、执行流程、输出规范
- `scripts/`：可复用脚本
- `assets/`：参考图、模板或固定素材
- `evals/`：示例输入和评估用例
- `README.md`：复杂 skill 可单独补充说明

更新 Skill 时，同步核对本页的目录入口、用途、安装示例与依赖说明；命令示例使用可替换路径，避免把个人凭据或本机配置写入公开文档。

保持触发词清楚、流程可执行、输出可验证，是这个库的核心原则。
