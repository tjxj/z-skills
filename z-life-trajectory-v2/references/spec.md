# spec 字段

一份 spec 是一个 JSON 文件：一条线（`line`）、一个封面（`cover`）、一串内容屏（`screens`）。完整例子见 `examples/jensen-huang.json` 和 `examples/buffett.json`。

所有时间都写成带小数的年份，月份折算成小数：1993 年 4 月写 `1993.27`，2026 年 12 月写 `2026.92`。

## 最小能跑的例子

```json
{
  "person": "某某", "theme": "terra",
  "line": {
    "born": 1960.2, "end": 2026.9, "ongoing": true, "marker": "train",
    "phases": [
      {"id": "kid", "name": "少年", "code": "少", "to": 1978.7, "color": "#D4A24C", "ink": "#1E2430", "text": "#8A6414"},
      {"id": "work", "name": "工程师", "code": "工", "to": 2026.9, "color": "#2C6E6A"}
    ],
    "stops": [
      {"at": 1960.2, "year": "1960", "label": "出生", "kind": "start"},
      {"at": 1978.7, "year": "1978", "label": "上大学"},
      {"at": 1999.5, "year": "1999", "label": "创业", "kind": "major"},
      {"at": 2026.9, "year": "2026", "label": "现在", "kind": "now"}
    ]
  },
  "cover": {
    "news": {"date": "2026.12.01", "text": "由头写在这里"},
    "name": "某某", "subtitle": "的人生轨迹",
    "count": {"kicker": "写代码", "from": 1978.7, "to": 2026.9, "unit": "年"},
    "route": ["老家", "省城", "北京"]
  },
  "screens": [
    {"type": "chapter", "phase": "kid", "lines": ["在小镇长大", "十二岁第一次见到电脑"]},
    {"at": 1972.5, "era": "1972", "title": "第一次见到电脑", "blocks": [
      {"type": "stop", "year": "1972", "title": "学校来了一台新机器", "lines": ["全校只有这一台"], "icon": "computer"},
      {"type": "months", "from": 1960.2, "to": 1972.5, "label": "人生走到这里", "note": "一格一个月，已经走了 {n} 格"},
      {"type": "stop", "year": "1973", "title": "抄下整本说明书", "lines": ["白天排队上机", "晚上在纸上写程序"], "icon": "book"}
    ]},
    {"type": "final", "at": 2026.9, "era": "2026.12", "title": "还在路上",
      "stop": {"title": "这一站之后", "text": "列车继续往前开"},
      "ticket": {"name": "人生车票", "no": "NO.19600301",
        "from": {"place": "老家", "date": "1960.03"}, "to": {"place": "北京", "date": "2026.12"},
        "marks": [0, 1, 2, 3], "stats": [{"num": "66", "unit": "年", "label": "已行驶"}]},
      "next": "下一个十年"}
  ]
}
```

## 顶层

| 字段 | 说明 |
|---|---|
| `person` | 人物名，只做记录 |
| `theme` | `terra`（默认）/ `ledger` / `indigo` / `jade` / `crimson` |
| `colors` | 覆盖主题颜色，如 `{"ACCENT": "#B5452F"}`，键名见 `scripts/core.py` 的 `THEMES` |
| `plugins` | 插画 .py 文件，路径相对 spec 所在目录 |
| `forbid` | 禁用词，出现在 SVG 里就报错 |
| `font` | 量字宽用的字体文件，默认依次找思源宋体、Noto Serif CJK、宋体 |
| `max_hanzi` | 每屏汉字上限，默认 115 |

## 线 `line`

| 字段 | 说明 |
|---|---|
| `born` / `end` | 起点和终点的时间 |
| `ongoing` | `true` 还在路上；`false` 已经走完，终点屏的主线停在横杠上 |
| `marker` | `train` 列车；`ball` 越滚越大的雪球 |
| `phases[]` | 人生阶段：`id`、`name`、`code`（站号圆圈里的一个字）、`to`（到哪年为止）、`color`；可选 `ink`（浅色底上的深字色）、`text`（小字用的加深色）、`short`（车票上的短名）、`width`（线宽，默认 10） |
| `stops[]` | 封面线路图的站，最多 15 个：`at`、`year`、`label`（5 字左右）、`kind`（`start` / `stop` / `major` / `end` / `now`）。`"gap_after": true` 表示这站到下一站停运，画成虚线 |
| `companions[]` | 并行的另一条线：`name`、`from`、`to`、`color`，可选 `dx`（离主线多远，默认 15）、`w`（线宽，默认 7） |

## 封面 `cover`

| 字段 | 说明 |
|---|---|
| `news` | 顶部新闻条 `{date, text}` |
| `name` / `subtitle` | 大字人名和下面一行 |
| `count` | 右上角滚动的年数 `{kicker, from, to, unit}`，跟着车一起涨 |
| `route` | 走过的地方，数组 |
| `vehicle` | 默认跟着 `line.marker` 走；只想改封面时写 `train` 或 `ball` |
| `next` / `next_label` | 屏底灯牌，默认「起点站　××线」 |

## 内容屏 `screens[]`

所有屏都能写：

| 字段 | 说明 |
|---|---|
| `type` | `station`（默认）/ `chapter` / `quote` / `custom` / `final` |
| `at` | 这一屏讲到哪年，决定年龄、阶段颜色、进度条走到哪 |
| `phase` | 手动指定阶段 id，通常不用写 |
| `dark` | 深色底 |
| `next` / `next_label` | 改写灯牌，默认取下一屏标题 |
| `led` / `led_label` | 别人报到我时叫什么，默认是我的标题；章节屏默认「换乘　××线」 |
| `led_show` | `false` 不画灯牌 |
| `dur` | 这一屏动画多长一轮，默认 9 秒，终点屏 16 秒 |
| `hold` | 只影响视频，这屏停几秒 |
| `companion` | `false` 这一屏不画并行线 |

**`station` 站点屏**：`era`（年代）、`title`（10 字左右）、`age`（不写就按出生年月算）、`blocks`。`spine` 可以改主线：`{"to": 520}` 画到一半就停，`{"color": "#999"}` 换颜色。

**`chapter` 章节屏**：`phase`、`lines`（两行，每行 17 字以内）。人生格子、起止年份、岁数自动算；`kicker`、`ages`、`grid_note` 可以改写。

**`quote` 引语屏**：`lead`（谁、哪年、在哪说的）、`lead2`、`lines`（最后一行用强调色）、`size`（46~66）、`note`、`blocks`。

**`custom` 整屏动画**：`draw` 写插件里的函数名，`data` 随便放数据。写法见 `custom-blocks.md`。

**`final` 终点屏**：

| 字段 | 说明 |
|---|---|
| `stop` | 最后一站 `{title, text}` |
| `ticket` | 车票：`name`、`no`、`from{place,date}`、`to{place,date}`、`via`（途经，最多 3 个）、`marks`（线路图上要写名字的站，填 `stops` 的序号，从 0 数）、`short`（站名太长时的短名）、`stats`（最多 4 个 `{num,unit,label}`）、`bars_note` |
| `stamp` | 右上角的章，两个字，如「在途」 |
| `closing` | 落款两行：一句话和出处。写了它就不画灯牌，适合已经离世的人 |
| `next` | 灯牌，适合还在路上的人 |
| `sources` | 资料来源，一行 |

## 内容块 `blocks[]`

从上往下排，间距自动分。每个块都能写 `gap`（和上一块最少隔多远，默认 26）、`stick`（`true` 时紧贴上一块）。

文字行（`lines` 里的每一项）可以是字符串，也可以是 `{"text": "…", "style": "bold"}`，`style` 可选 `bold`、`accent`、`faint`、`second`、`phase`。

| 块 | 用来 | 主要字段 |
|---|---|---|
| `stop` | 一站：年份、标题、说明 | `year`、`title`、`lines`、`kind`（`stop` / `major` / `end` / `none`）；右边可放 `side{num,unit,label,size}` 或 `icon` |
| `card` | 白底卡片 | `kicker`、`title`、`lines`、`icon` |
| `text` | 几行字 | `text` 或 `lines`、`size`、`align` |
| `quote` | 小引语 | `text`、`by`、`size` |
| `chips` | 一排标签 | `items` |
| `flap` | 翻牌数字，从小滚到大 | `value`、`from`、`prefix`、`unit`、`label`、`sub`、`size` |
| `bigstat` | 一两个大数字 | `items[{num,unit,label}]`、`focus` |
| `calendar` | 撕日历，一天天划掉 | `total`、`cols`、`label`、`names`、`last`（`true` 时最后一格点亮） |
| `months` | 人生格子，一格一个月 | `from`、`to`、`label`、`note`（可用 `{n}`、`{total}`）、`cols` |
| `dots` | 一群里剩下几个 | `total`、`keep`、`cols`、`label`、`names`、`keep_at`、`shape` |
| `bars` | 竖柱 | `items[{label,value,text,note,color}]`、`title`、`sub`、`height` |
| `hbars` | 横条对比 | `items[{label,value,text,color}]`、`title`、`max`、`focus` |
| `magnitude` | 数量级阶梯，每格 10 倍 | `items[{label,value,text}]`、`title`、`min`、`max`、`note` |
| `curve` | 走势 | `points[[x,y]]`、`marks[{i,text,dy,color}]`、`title`、`height`、`log`、`min`、`max` |
| `people` | 几个人并排 | `items[{name,look}]`，`look` 可选 east / curl / suit / boy / old / woman |
| `voyage` | 航线 | `from{name,sub,prop}`、`to{…}`、`note`、`vehicle`（`ship` 坐船）、`night`；`prop` 可选 palm / pine / tree，`"mountain": true` 加一座山 |
| `icons` | 一排小图标 | `items[{icon,label}]` |
| `raw` | 直接塞一段 SVG | `svg`、`h` |
| `spacer` | 空一段 | `h` |

带动画的图表块还能写 `dur`（一轮多长）和 `until`（几秒演完）。
