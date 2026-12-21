---
name: z-year-trajectory
description: 普通人年度轨迹——把一个普通人一年里的资料（年度计划、每月数据表、写过的文章、做过的项目、说过的话）从 ima 知识库里读出来，排成一张句句有出处的年度动态长图（每屏 750×1000，3:4，可直接粘进公众号），再录成 3:4 竖屏视频，最后把成果存回 ima。封面是「年度线路图」，往下依次是每月数据曲线、按季度展开的节点、年初 Flag 和年底兑现的对照、同一年行业大事件对照、深色大数字屏和年度进度条。每个节点下面印一行浅灰色的「出处：…」，出处来自 ima 知识库里的原文件。自带按月汇总表格数据的脚本（xls/xlsx/csv 都行）、把事实表排成长图的脚本、排版自检和录屏脚本。触发词：年度轨迹、普通人年度轨迹、年度复盘长图、年终总结长图、个人年度总结图、我的 2026、一张图看完我的一年、年度轨迹视频、年度复盘视频。
---

# 普通人年度轨迹

名人的生平靠百科就能写；普通人的一年，资料散在计划文档、数据后台导出的表格、自己写过的文章和聊天记录里。这个 Skill 先把这些资料读出来，整理成一张「事实表」，每条事实都记下它出自哪个文件，再用 z-life-trajectory 的渲染引擎排成长图。

资料默认放在 ima 知识库：私域库放自己的东西，公域库订阅一个行业库，用来写「同一年，行业在发生什么」。

## 目录

```
z-year-trajectory/
├── SKILL.md
├── scripts/
│   ├── monthly_stats.py   按月汇总表格数据 → stats.json
│   ├── make_spec.py       事实表 facts.json（+ stats.json）→ spec.json
│   ├── lifeline.py        渲染引擎：build / embed / lint（与 z-life-trajectory 同一套）
│   ├── icons.py           50 个会动的小图标
│   ├── preview.py         逐屏截图
│   └── record.py          录 3:4 竖屏视频
├── references/
│   ├── facts.md           事实表字段说明
│   ├── ima.md             用 ima 连接器读库、回存的调用顺序
│   ├── spec.md            spec 全部内容块（高级定制时看）
│   ├── icons.md           图标清单
│   └── video.md           录屏参数
└── templates/
    ├── facts.example.json 一份虚构的完整例子（业余跑者阿禾）
    └── stats.example.json 配套的虚构月度数据
```

## 流程

### 第 0 步：资料进 ima

请用户把这一年的资料拖进一个 ima 知识库（下面叫「私域库」），常见的有：

- 年初写的计划、Flag 清单
- 每月从后台导出的数据表（阅读、销量、跑步里程、读书数……任何按日期记录的表都行）
- 自己写过的文章、做过的项目说明
- 可选：订阅一个行业知识库（下面叫「公域库」），用来对照行业大事件

ima 首页 → 左侧 ima → 我的 copilot，可以一句话让它把库里的资料按类别放进不同文件夹，后面读起来更快。

### 第 1 步：读库，列事实表

调用顺序见 `references/ima.md`。核心是三件事：

1. `get_knowledge_base_list` 找到私域库和公域库的 id
2. `get_knowledge_list` 列出文件，按文件夹分组
3. 对每一类资料用 `search_knowledge_chunk_pro` 检索原文片段，拿到「这句话出自哪个文件」

把结果写进 `facts.json`（字段见 `references/facts.md`）。**每条事实都要有 `source`**，写文件名或文章标题；查不到出处的事一律不写。

原话金句（`quote`）只摘用户自己写过的句子，原样照抄，不改写。

### 第 2 步：按月汇总数据

表格类资料先下载到本地（`fetch_media_content` 或 ima 客户端导出），再跑：

```bash
python3 scripts/monthly_stats.py 数据目录或文件... --year 2026 -o stats.json
```

脚本会在前 10 行里自动找表头，认得「发表日期 / 日期 / date」这类日期列和「阅读人数 / 金额 / 数量 / 距离 / value」这类数值列；用 `--metric 列名` 可以指定数值列；读书清单这种没有数值列的表，按每月条数算。输出每个月的条数、总和、中位数、当月最高的一条，以及全年合计。

把 stats.json 里的数字和原表抽查两三个月，对得上再往下走。

### 第 3 步：排版

```bash
python3 scripts/make_spec.py facts.json --stats stats.json -o spec.json
python3 scripts/lifeline.py build spec.json -o year.svg --strict
python3 scripts/preview.py year.svg -o preview -t 1,4
```

- `make_spec.py` 发现没有出处的事实会直接报错退出，按提示补上
- `--strict` 下有溢出、过挤、过空都会报错，按提示删字或调 `gap`
- 逐屏看 preview 里的截图，确认每一屏都讲清了一件事

先拿例子试跑一遍，确认环境没问题：

```bash
python3 scripts/make_spec.py templates/facts.example.json --stats templates/stats.example.json -o /tmp/ex.json
python3 scripts/lifeline.py build /tmp/ex.json -o /tmp/ex.svg
```

例子每屏只放了一两条，加 `--strict` 会报 SPARSE（过空）；真实数据每屏放 3 条左右，或在 `blocks_after` 里补一个 hbars、dots 之类的块。

默认版面（12 屏左右）：

| 屏 | 内容 | 来自 |
|---|---|---|
| 封面 | 年度线路图，最多 15 站 | chapters 里标了 `stop` 的条目 |
| 每月数据 | 柱状图 + 全年合计 + 一个高光事件 | metric + stats.json |
| 章节 × 4–6 | 每季度或每个阶段一屏，站点 + 一句原话 | chapters |
| Flag 对照 | 年初几个 → 年底兑现几个，没做成的列出来，计划外的收获单列 | flags |
| 行业对照 | 同月份的行业大事件 + 我在做什么 | industry（公域库） |
| 深色屏 | 全年最能代表这一年的一个数字 | peak |
| 收尾 | 年末节点 + 终点 + 12 个月进度条 | ending |

想加内容块（hbars、ring、dots、compare……）时，在章节的 `blocks_after` 里直接写 spec 原生块，字段见 `references/spec.md`。

### 第 4 步：录视频（可选）

```bash
python3 scripts/record.py spec.json --plan            # 先看每屏停多久
python3 scripts/record.py spec.json -o year.mp4 --test 1,4   # 抽两屏试录
python3 scripts/record.py spec.json -o year.mp4       # 正式录，1080×1440 无声
```

### 第 5 步：存回 ima

1. 长图：`create_media` 申请上传 → 按返回的地址上传文件 → `add_knowledge` 加进私域库的「年度复盘」文件夹（没有就先 `create_knowledge_base_folder`）。视频格式 ima 暂不收，mp4 留在本地
2. 一篇年度复盘笔记：`create_note` 写一份 Markdown，正文按屏列出每条事实和出处，再 `add_note_to_knowledge_base` 放进同一个库

下一年开头，这份笔记就是新一年的起点。

## 规则

- **只写有出处的事**：出处是 ima 里的文件名或文章标题；数字以原表为准，自己复算
- **原话照抄**：quote 里的句子必须能在原文里搜到
- **日期核两遍**：先看年份是不是这一年，再看它是草稿日期还是发布日期；同一件事在图里只能有一个日期
- **排名自己复算**：「阅读前几名」「哪篇带来的关注多」这类结论，从原表里重新排一遍再写，文章标题和数字要对得上
- **隐私**：真名、工作单位、本职工作内容、合同、健康信息、家人信息不进图；用户没明确同意的，一律用昵称或泛称
- **品牌**：要公开发布时，行业对照屏只写有公开出处的事件，不评价别的公司和产品
- **公众号兼容**：引擎会自动检查；不要手动往 SVG 里加 `<style>`、滤镜、渐变、外链图片
- **封面 15 站以内**：多了挑 `major` 的留下

## 依赖

```bash
pip install -r requirements.txt            # pandas、xlrd（读 .xls）、openpyxl、Pillow、playwright
python3 -m playwright install chromium     # 预览和录屏要用
```

录屏还需要 ffmpeg（`brew install ffmpeg` 或 `apt install ffmpeg`）。
