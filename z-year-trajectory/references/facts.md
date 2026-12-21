# 事实表 facts.json

`make_spec.py` 只认这张表。每条事实都要带 `source`（出处），缺了就报错退出。

## 顶层

| 字段 | 说明 |
|---|---|
| `person` | 图上显示的名字，用昵称或笔名 |
| `year` | 年份，数字 |
| `theme` | 配色：terra（陶土橙，默认）/ indigo / jade / crimson |
| `forbid` | 不许出现在图里的词，比如真名、单位名，build 时会检查 |
| `sources` | 封底一行总出处，40 字以内，比如「ima 知识库「阿禾的2026」」 |
| `cover` | 封面 |
| `metric` | 每月数据屏 |
| `chapters` | 章节屏，按时间排 |
| `flags` | Flag 对照屏 |
| `industry` | 行业对照屏 |
| `peak` | 深色大数字屏（全片只用一次） |
| `ending` | 收尾屏 |
| `order` | 可选，默认 `["chapters","flags","industry","peak","ending"]` |

## cover

| 字段 | 说明 |
|---|---|
| `news` | `{"date": "2026.12", "text": "一句由头"}` |
| `kicker` | 大数字上面的小字 |
| `big` / `big_unit` | 封面大数字和单位，比如 1243 / 公里 |
| `subtitle` | 默认「的 2026 年度轨迹」 |
| `route` | 一行路线，用 → 连起来，比如「5 公里 → 半马 → 全马」 |
| `hint` | 封面底部提示 |
| `stops` | 可选；不写就从 chapters 里带 `stop` 的条目自动生成，最多 15 站 |

## metric

| 字段 | 说明 |
|---|---|
| `title` / `sub` / `era` | 屏标题、副标题、左上角时期 |
| `field` | 取 stats.json 每月的哪个值，默认 `sum` |
| `divisor` / `digits` / `unit` | 柱子数值除以多少、保留几位、单位（比如 10000 / 1 / 万） |
| `months` | 可选，不用 stats.json 时手写 `[{"month": 1, "value": 62}]` |
| `event` | `{"month": 4, "lines": ["两行以内"]}` 标在柱子上方的高光，位置自动避开柱子和数字；想手动放就加 `"level": 150`（距底部的高度） |
| `inset` | `{"value": "1243", "unit": "公里", "lines": ["全年合计"]}` 柱状图左上角小结；最高的柱子靠左时会被挡住，改用 `total` |
| `total` | 同 inset 的写法，渲染成柱子上方的大数字，柱子高度自动降到 400 |
| `notes` | 柱子下面的几行说明，列表 |
| `note` / `source` | 柱子下面一行说明和出处 |

## chapters[]

```json
{
  "era": "1—3 月", "title": "屏标题 12 字内", "sub": "副标题 24 字内",
  "items": [
    {"date": "03-18", "title": "节点标题", "lines": ["一行说明"],
     "source": "文件名或文章标题", "stop": "封面站名",
     "major": true, "style": "station", "icon": "chip"}
  ],
  "quote": {"lead": "引语前的提示", "lines": ["原话，最多三行"], "cite": "出处"},
  "blocks_after": [ /* spec 原生块，比如 hbars、bigstat */ ]
}
```

- `style`：station（默认，一行说明 + 出处行）、compact（只留出处行）、card（带图标的卡片，出处写在 note）
- `stop`：写了就上封面线路图
- `major`：粗一号的节点，封面上也会突出
- 一屏放 3–4 个节点加一句引语正好；再多就拆屏
- `date` 写事情真正发生的日期。文件名里的日期常常是草稿日期，数据表里有发布日期就以数据表为准

## flags

```json
{
  "planned": 6, "done": 3,
  "left_sub": "写在年度计划里", "right_sub": "另有 1 个做了一半",
  "done_items": [{"date": "10 月", "text": "跑完一个全马", "source": "…"}],
  "missed_items": ["没做成的 1", "没做成的 2"],
  "unplanned": [{"date": "计划外", "text": "带同事一起跑了 3 次", "source": "…"}],
  "source": "年度计划文件名"
}
```

## industry

```json
{
  "era": "同一年", "title": "行业在发生什么", "sub": "…", "per_screen": 4,
  "pairs": [{"date": "08-28", "world": "行业事件", "me": "我在做什么", "source": "…", "major": true}]
}
```

超过 `per_screen` 条自动拆成两屏。只写当年的事件，日期要能在公域库原文里查到；查不到具体日期的不写。

## peak

`{"value": "42.195", "unit": "公里", "lines": ["两三行说明"], "source": "…"}`，渲染成深色屏。

## ending

```json
{
  "era": "12 月", "title": "收尾屏标题",
  "items": [ /* 同 chapters.items */ ],
  "terminus": {"date": "12-31", "title": "终点标题", "lines": ["一行"], "source": "…", "stop": "封面终点"},
  "lifebar": {"title": "这一年的几段", "start": 1, "end": 13,
              "segments": [{"from": 1, "to": 4, "label": "5 公里"}, {"from": 4, "to": 13, "label": "全马", "accent": true}]}
}
```

`lifebar` 的刻度默认是 1、4、7、10 月和年底（13 代表年底）。
