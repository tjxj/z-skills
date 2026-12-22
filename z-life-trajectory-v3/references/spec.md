# spec 字段

一份 spec 是一个 JSON 文件：一条线（`line`）、一个封面（`cover`）、一串内容屏（`screens`）。完整例子见 `examples/jensen-huang.json` 和 `examples/buffett.json`。

所有时间都写成带小数的年份，月份折算成小数：1993 年 4 月写 `1993.27`，2026 年 12 月写 `2026.92`。

## 最小能跑的例子

封面、年龄、一站、三个岔路口、一个猜数字、车票，八屏都能点。换掉文字就是一张新的。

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
    "route": ["老家", "省城", "北京"],
    "button": "检票上车，陪他走一遍"
  },
  "screens": [
    {"type": "ages", "at": 1960.5, "phase": "kid", "cells": [
      ["他 12 岁", "第一次见到电脑", "全校只有一台"], ["他 18 岁", "考上大学", "带着一箱书"],
      ["他 25 岁", "进了研究所", "天天写程序"], ["他 30 岁", "第一次出国", "带回两本书"],
      ["他 35 岁", "辞掉铁饭碗", "家里都反对"], ["他 39 岁", "开了公司", "三个人一间屋"],
      ["他 50 岁", "公司上市", "他没去敲钟"], ["他 66 岁", "还在写代码", "每天两小时"]]},
    {"at": 1972.5, "era": "1972", "title": "第一次见到电脑", "blocks": [
      {"type": "stop", "year": "1972", "title": "学校来了一台新机器", "lines": ["全校只有这一台"], "icon": "computer"},
      {"type": "months", "from": 1960.2, "to": 1972.5, "label": "人生走到这里", "note": "一格一个月，已经走了 {n} 格"},
      {"type": "stop", "year": "1973", "title": "抄下整本说明书", "lines": ["白天排队上机", "晚上在纸上写程序"], "icon": "book"}
    ]},
    {"type": "fork", "at": 1978.8, "phase": "work", "title": "去省城还是留下？", "short": "去省城念书",
      "ask": ["录取通知书到了，学费要借", "镇上的工厂也给你留了位置", "你去不去？"], "he": 0,
      "options": [{"icon": "book", "text": "去念书", "sub": "借钱也去", "mark": "去念书"},
                  {"icon": "house", "text": "进工厂", "sub": "当月就有工资", "mark": "进工厂"}],
      "fact": ["他借了 200 元去省城", "第二年就还清了"]},
    {"at": 1999.5, "era": "1999", "title": "三个人一间屋", "blocks": [
      {"type": "stop", "year": "1999", "title": "租下一间民房", "lines": ["白天开会，晚上写代码"], "icon": "house"},
      {"type": "guess", "seal": "幸存", "ask": ["同一年开的 40 家公司，十年后剩几家？"], "options": ["20 家", "9 家", "3 家"], "answer": 2,
        "say": ["猜高了", "猜高了", "猜对了"], "field": {"n": 40, "keep": 3, "cols": 14, "pitch": 34},
        "result": {"num": "3 家", "lines": ["他的公司是其中一家"]}}
    ]},
    {"type": "fork", "at": 2004.5, "title": "卖不卖公司？", "short": "没卖公司",
      "ask": ["大公司出价买你的公司", "钱够你花一辈子", "你卖不卖？"], "he": 1,
      "options": [{"icon": "money", "text": "卖掉", "sub": "退休去钓鱼", "mark": "卖掉"},
                  {"icon": "rocket", "text": "不卖", "sub": "接着往下做", "mark": "不卖"}],
      "fact": ["他把报价信锁进抽屉", "六年后公司上市"]},
    {"type": "fork", "at": 2020.5, "title": "要不要退休？", "short": "留下写代码",
      "ask": ["你 60 岁，公司已经交给别人", "办公室还给你留着", "还去不去？"], "he": 0,
      "options": [{"icon": "computer", "text": "接着写", "sub": "每天两小时", "mark": "接着写"},
                  {"icon": "coffee", "text": "回老家", "sub": "喝茶看书", "mark": "回老家"}],
      "fact": ["他每天上午还去写代码", "工牌一直没换"]},
    {"type": "yours", "at": 2026.9, "phase": "work", "train": "某某 1960 次", "closing": "他还在开，你也在路上"}
  ]
}
```

## 顶层

| 字段 | 说明 |
|---|---|
| `person` | 人物名，只做记录 |
| `pronoun` | 引擎自带句子里的人称，默认「他」，女性写「她」 |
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
| `stops[]` | 封面线路图的站，最多 15 个，11 个以上版面才饱满：`at`、`year`、`label`（5 字左右）、`kind`（`start` / `stop` / `major` / `end` / `now`）。`"gap_after": true` 表示这站到下一站停运，画成虚线 |
| `companions[]` | 并行的另一条线：`name`、`from`、`to`、`color`，可选 `dx`（离主线多远，默认 15）、`w`（线宽，默认 7） |

## 封面 `cover`

静止时是一张画好的线路图，读者点「检票」，列车从出生站重新开一遍。

| 字段 | 说明 |
|---|---|
| `news` | 顶部新闻条 `{date, text}` |
| `name` / `subtitle` | 大字人名和下面一行 |
| `count` | 右上角的年数 `{kicker, from, to, unit}`，检票后从 0 跟着车一起涨 |
| `route` | 走过的地方，数组 |
| `vehicle` | 默认跟着 `line.marker` 走；只想改封面时写 `train` 或 `ball` |
| `button` | 黄按钮上的字，默认「检票上车，陪他走一遍」 |
| `how` | 按钮上面的一行提示，默认「看到黄色就点一下」 |
| `stamp` / `seal` | 检票后盖在封面上的章，默认「已检票」；终点车票上那枚的名字，默认「检票」 |

## 内容屏 `screens[]`

所有屏都能写：

| 字段 | 说明 |
|---|---|
| `type` | 能点的：`ages` / `fork` / `yours`；其他：`station`（默认）/ `chapter` / `quote` / `custom` / `final` |
| `at` | 这一屏讲到哪年，决定年龄、阶段颜色、进度条走到哪 |
| `phase` | 手动指定阶段 id，通常不用写 |
| `dark` | 深色底 |
| `next` / `next_label` | 改写灯牌，默认取下一屏标题 |
| `led` / `led_label` | 别人报到我时叫什么，默认是我的标题；章节屏默认「换乘　××线」 |
| `led_show` | `false` 不画灯牌 |
| `dur` | 这一屏动画多长一轮，默认 9 秒，终点屏 16 秒 |
| `hold` | 只影响视频，这屏停几秒 |
| `auto` | 只影响视频，手指点哪几个热区，如 `["fork0-1"]`；`[]` 表示不点 |
| `seal` | 整屏插画能点的，章名写在 `data.seal` 里 |
| `companion` | `false` 这一屏不画并行线 |

**`ages` 你今年多大**：八张黄牌，读者点自己的年龄段，全部翻开，自己那张加黄框。

| 字段 | 说明 |
|---|---|
| `cells` | 正好 8 项，每项 `["他 30 岁", "第一行", "第二行"]`，每行 9 个字以内。八段依次是 18 岁以下、18—22、23—27、28—32、33—37、38—45、46—55、55 岁以上 |
| `title` / `sub` | 默认「你今年多大？」「点一下你的年龄，看看他在你这个岁数」 |
| `seal` | 默认「年龄」 |

**`fork` 岔路口**：整屏铺满阶段色，读者替他选一次。放 3~5 个，阶段变了会自动画成换乘。

| 字段 | 说明 |
|---|---|
| `title` | 问句，9 个字以内 |
| `ask` | 处境，最多 3 行，每行 19 字以内，最后一行自动加粗 |
| `options` | 正好两项 `{icon, text, sub, mark}`：图标名、选项（5 字以内）、一行小字、车票上记的短名（4 字以内） |
| `he` | 他当年选的是第几个，`0` 或 `1` |
| `fact` | 揭晓的两行；同路和岔开想说不同的话，写成 `[[同路两行], [岔开两行]]` |
| `short` | 车票上这一行的名字，8 字以内，写他做了什么；不写就用 `title` |
| `same` / `diff` | 默认「你和他上了同一班」「你走了另一条路」 |
| `hint` / `age` | 改提示语；手动指定年龄 |

**`yours` 你的车票**：放最后一屏。岔路口、年龄、印章自动从前面收集，不用手填。

| 字段 | 说明 |
|---|---|
| `train` | 右上角的车次，如「黄仁勋 1963 次」 |
| `closing` | 票下面一句话：还在路上的写「他还在开，你也在路上」，离世的写「他到站了，你还在路上」 |
| `verdicts` | 四句评语，从全中到全不中，默认「坐进了驾驶室」「和他同一节车厢」「中途换乘」「自己开了一条线」，前面的盏数按岔路口个数自动算 |
| `title` / `ask` / `share` | 改票头、问句、最后一行小字 |

车票上放得下 3~5 个岔路口、14 枚章。

**`station` 站点屏**：`era`（年代）、`title`（10 字左右）、`age`（不写就按出生年月算）、`blocks`。`spine` 可以改主线：`{"to": 520}` 画到一半就停，`{"color": "#999"}` 换颜色。

**`chapter` 章节屏**：`phase`、`lines`（两行，每行 17 字以内）。人生格子、起止年份、岁数自动算；`kicker`、`ages`、`grid_note` 可以改写。

**`quote` 引语屏**：`lead`（谁、哪年、在哪说的）、`lead2`、`lines`（最后一行用强调色）、`size`（46~66）、`note`、`blocks`。

**`custom` 整屏动画**：`draw` 写插件里的函数名，`data` 随便放数据。写法见 `custom-blocks.md`。

**`final` 他的车票**：放在 `yours` 前面，先看他的，再看自己的。

| 字段 | 说明 |
|---|---|
| `stop` | 最后一站 `{title, text}` |
| `ticket` | 车票：`name`、`no`、`from{place,date}`、`to{place,date}`、`via`（途经，最多 3 个）、`marks`（线路图上要写名字的站，填 `stops` 的序号，从 0 数）、`short`（站名太长时的短名）、`stats`（最多 4 个 `{num,unit,label}`）、`bars_note` |
| `stamp` | 右上角的章，两个字，如「在途」 |
| `closing` | 落款两行：一句话和出处。写了它就不画灯牌，适合已经离世的人 |
| `next` | 灯牌，适合还在路上的人 |
| `sources` | 资料来源，一行 |

## 内容块 `blocks[]`

从上往下排，间距自动分。每个块都能写 `gap`（和上一块最少隔多远，默认 26）、`stick`（`true` 时紧贴上一块）；能点的块写 `seal`（两个字），点完在终点车票上盖一枚章。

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
| `guess` | 猜一猜，三选一，能点 | `ask`（1~2 行）、`options`（3 个）、`answer`（第几个对，从 0 数）、`say`（每个选项的判词，如「猜高了」；不写就统一用「没猜中」）、`result{num, lines}`（`num` 带单位，会占一整行时说明自动换行）、`seal`；可选 `field{n, keep, cols, pitch}`：上面一片圆点，猜完灭到只剩 `keep` 颗；`hint` |
| `curve` | 走势 | `points[[x,y]]`、`marks[{i,text,dy,color}]`、`title`、`height`、`log`、`min`、`max` |
| `people` | 几个人并排 | `items[{name,look}]`，`look` 可选 east / curl / suit / boy / old / woman |
| `voyage` | 航线 | `from{name,sub,prop}`、`to{…}`、`note`、`vehicle`（`ship` 坐船）、`night`；`prop` 可选 palm / pine / tree，`"mountain": true` 加一座山 |
| `icons` | 一排小图标 | `items[{icon,label}]` |
| `raw` | 直接塞一段 SVG | `svg`、`h` |
| `spacer` | 空一段 | `h` |

带动画的图表块还能写 `dur`（一轮多长）和 `until`（几秒演完）。
