---
name: z-life-trajectory-v3
description: 人生轨迹长图第三版（互动版）——把一位人物的一生做成一张能点着玩的长图：检票发车、点自己的年龄看他当年在干什么、在人生岔路口替他做选择、猜数字、亲手洗碗扣杀推雪球，每点一次都记在最后那张「你的车票」上，读者截图就能和朋友比谁和他同路更多。成品是一张超长动态 SVG（每屏 750×1000，3:4），点击只用公众号保留的写法，可直接粘进公众号；也能录成 1080×1440 竖屏视频，由一根手指自动点完。自带公众号兼容检查、真浏览器压字检查、逐个热区点按测试、手机尺寸预览。适合人物去世、退休、辞职、获奖、周年等由头的生平回顾。触发词：人生轨迹v3、人生轨迹 v3、互动版人生轨迹、能点的人生轨迹、人生轨迹互动长图、互动长图、人生岔路口、替他选一次、能点着玩的人生长图。
---

# 人生轨迹长图 v3（互动版）

输入一个人名，最好再加一个新闻由头。输出：

- 一张能点的超长动态 SVG：封面加 17~19 屏，每屏 750×1000，公众号里一边滑一边点
- 一段 3:4 竖屏视频（1080×1440，无声）：一根手指替观众点完全程，附封面图和卡点表

`$SK` 指这个 skill 所在的目录。

## 读者怎么参与

| 互动 | 读者做什么 | 得到什么 | 写法 |
|---|---|---|---|
| 检票 | 点封面按钮 | 列车从出生站重新开一遍，盖第一枚章 | `cover` 自带 |
| 你今年多大 | 点自己的年龄段 | 翻开一张牌：他在你这个岁数在干什么 | `ages` 屏 |
| 岔路口 | 替他选一次 | 同路或岔开，揭晓他当年选了什么、后来怎样 | `fork` 屏，3~5 个 |
| 猜一猜 | 三选一猜数字 | 答案，和自己差多远 | `guess` 块，1~2 个 |
| 亲手做 | 洗碗、扣杀、敲门、推雪球 | 那件事真的在手指底下发生 | 专属插画，5~8 个 |
| 你的车票 | 截图带走 | 年龄、每次选择、每枚章都记在上面 | `yours` 屏，放最后 |

所有点击汇到一个地方：最后那张车票。读者点得越多，票面越满，截图才有的比。

## 工作流（照做，不要跳步）

### 1. 定由头和主线

- 由头：为什么是现在？去世、退休、辞职、获奖、周年。写进封面 `cover.news`
- 主线：一句话说出这个人的一生，封面右上角的大数字从这句话里来，比如「执掌伯克希尔 60 年」

### 2. 查资料，做事实表

读 `references/research.md`。先搜最近 30 天的新闻，人物现状以最新公告为准。数字至少两处对得上，对不上就写「约」。

岔路口要多查一层：当时摆在他面前的另一条路是什么，他为什么没走。没有出处的「另一条路」不能写。

### 3. 划阶段，排站，挑互动点

读 `references/story.md` 和 `references/play.md` 的前半部分。

- 3~5 个人生阶段，换阶段就换线换色
- 先挑 3~5 个岔路口，再挑 5~8 件能用手指做的事，最后把其余内容填进去
- 连续两屏没东西可点，读者就会忘了能点；停运、离世、告别这几屏例外，安静放着

### 4. 写 spec（JSON）

照 `references/spec.md` 写。最快的办法是复制一份示例来改：

- `examples/jensen-huang.json`：还在路上的人（`ongoing: true`，沿线跑列车）
- `examples/buffett.json`：已经离世的人（`ongoing: false`，沿线滚雪球，有两屏安静的告别）

引擎自带的句子（「他选的」「他 18 岁」这些）默认用「他」，人物是女性就在顶层写 `"pronoun": "她"`。

### 5. 给这个人画能点的插画

每位人物写 8~12 个插画块，其中 5~8 个能点，放在 spec 同目录的 .py 里，用 `plugins` 加载。静态部分读 `references/custom-blocks.md`，点击部分读 `references/play.md`，参考 `examples/jensen_art.py`、`examples/buffett_art.py`。

### 6. 生成，修到没有提醒

```bash
python3 "$SK/scripts/lifeline.py" build person.json -o person.svg --strict -v
```

| 提醒 | 意思 | 怎么改 |
|---|---|---|
| `OVERFLOW` | 某行字超出右边界 | 缩短，或拆成两行 |
| `CROWDED` | 这屏内容比可用高度多 | 删一两行，或拆成两屏 |
| `SPARSE` | 只占了不到七成高 | 加一张图，或把图块调高 |
| `DENSE` | 一屏超过 115 个汉字 | 删到 110 以内 |
| `MONOTONE` | 连着两屏只有文字 | 中间换一屏带图或带数字的 |
| `TINY` | 有小于 18 的字 | 放大；手机上 18 号字约等于 8.6 像素，是底线 |
| 按钮放不下 | 黄按钮的字比按钮宽 | 改短，或加宽到提醒里写的数 |
| 热区只有 …×… | 手指点不准 | 热区宽高都放大到 92 以上 |

### 7. 看图，点一遍（必须）

```bash
python3 "$SK/scripts/check.py" person.svg                       # 点之前、点之后都查压字、出界、被挡住
python3 "$SK/scripts/check.py" person.svg --font "PingFang SC"  # 读者手机没有宋体时再查一遍
python3 "$SK/scripts/tapcheck.py" person.svg -o taps            # 触屏浏览器里把每个热区真的点一遍
python3 "$SK/scripts/preview.py" person.svg -o preview -t 9     # 没点过的样子，每屏一张，加一张总览
python3 "$SK/scripts/preview.py" person.svg --list-taps         # 列出全部热区名
python3 "$SK/scripts/preview.py" person.svg -o preview -t 9 --tap cover,age-3,fork0-1   # 点过之后的样子
python3 "$SK/scripts/preview.py" person.svg -o preview -t 9 --phone   # 按手机宽度出图
```

```bash
python3 "$SK/scripts/lifeline.py" page person.svg -o person.html --names 某某   # 手机预览页，自带「重来一遍」
```

`person.html` 发给用户在手机上点一遍，互动好不好玩只有手指知道。

先看总览，再一屏一屏打开。看五件事：没点过时是一张完整的图；点完停住时也是一张完整的图；揭晓的字没压到别的东西；人物和物件认得出来；手机宽度下最小的字读得清。

### 8. 放进公众号（可选）

单独发一张图：电脑上打开 `person.html`，点「复制到公众号」，到后台正文里粘贴。

放进 Markdown 文章：在文章里想放长图的地方单独起一行写 `<!-- lifeline -->`，然后：

```bash
python3 "$SK/scripts/lifeline.py" embed person.svg 文章.md
```

一篇文章放几张，就写几个标记，按顺序各执行一次。改完图重新执行时，用 `--slot 2` 指定更新第几张。

哪种放法都一样，群发前先发预览到自己手机上，把每个黄按钮点一遍。

### 9. 录视频（可选）

读 `references/video.md`。

```bash
python3 "$SK/scripts/record.py" person.json --plan                    # 每屏停多久、第几秒点哪里
python3 "$SK/scripts/record.py" person.json -o person.mp4 --test 3,9  # 抽几帧看
python3 "$SK/scripts/record.py" person.json -o person.mp4             # 正式录
```

## 硬规矩

- 每屏 750×1000（3:4），最小字号 18；视频 1080×1440，无声
- **黄色 `#F2B705` 只给两样东西**：能点的，和点亮的。读者看完封面就知道「黄的能点」，别处用了这个黄就全乱了
- 不点也读得完：每屏静止时是一张完整的图，史实在静态文字里也讲到；只有猜数字、开盒子这类答案可以点了才给
- 不编数据：没有后台，不写「83% 的人和你选的一样」这类话
- 停运、离世、空椅子这些屏不加互动
- 公众号兼容：不用 id、defs、style 元素、script、滤镜、渐变、url(#)、use、clipPath、mask、image、animateMotion；动画只用 SMIL，自动播的写 `repeatCount="indefinite"`，点击的写 `begin="click" fill="freeze"`；会动的属性限于 x、y、width、height、opacity、fill、stroke-width、stroke-dashoffset、visibility 和 transform；SVG 里没有空行和全角句号「。」；体积 400KB 以内。`lint` 会查
- 没有裁切：公众号不认 clipPath，画出框就是真的出框，所有插画都画在卡片范围内
- 事实：每个日期和数字都有出处；敏感事件只写可归因的事实，措辞中性，不写无关私人个体的姓名
- 标题不用夸张词；不加署名框、二维码、水印

## 文件

```
scripts/lifeline.py   build 生成长图，lint 查兼容，embed 放进文章，page 出手机预览页，icons 出图标总览
scripts/play.py       封面检票、你今年多大、岔路口、猜一猜、你的车票
scripts/tap.py        点击动画的零件：热区、各种层、连点、可重播、时间钟、按钮、印章
scripts/core.py       主题色、字宽测量、时间轴 TL、沿线运动 Track、画笔 Ctx
scripts/screens.py    站牌、灯牌、章节、引语、他的车票
scripts/blocks.py     19 种内容块和自动排版
scripts/props.py      插画零件：人物、杯子、云、树、海浪、飞机
scripts/icons.py      50 个会动的小图标
scripts/check.py      真浏览器压字检查，点之前和点之后都查
scripts/tapcheck.py   触屏浏览器逐个热区点按测试
scripts/page.py       手机预览页，带重来和复制
scripts/preview.py    逐屏截图、总览、点过之后的样子、手机尺寸
scripts/record.py     录竖屏视频，自动点按
references/play.md          互动怎么设计、点击插画怎么写
references/story.md         划阶段、排站、写字、版面坐标
references/spec.md          spec 字段、屏型、内容块
references/custom-blocks.md 写插画和整屏动画
references/research.md      查资料和事实核对
references/icons.md         图标清单
references/video.md         录视频
examples/             黄仁勋、巴菲特两份完整示例：spec、插画、成品 SVG
```
