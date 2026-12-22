# z-life-trajectory-v3 人生轨迹长图 v3（互动版）

把一位人物的一生做成一张能点着玩的长图。读者检票上车，点自己的年龄看他当年在干什么，在人生岔路口替他做选择，亲手洗碗、扣杀、推雪球；每点一次，都记在最后那张「你的车票」上，截个图就能和朋友比谁和他同路更多。

成品是一张超长动态 SVG，每屏 750×1000（3:4），点击只用公众号保留的写法，可以直接粘进公众号；也能录成 1080×1440 的竖屏视频，由一根手指自动点完。

<img src="docs/preview.jpg" width="100%">

```bash
npx skills add tjxj/z-skills --skill z-life-trajectory-v3
pip install Pillow playwright && python3 -m playwright install chromium
```

然后对 Agent 说「用人生轨迹 v3 做一张 XX 的一生」。完整流程见 [SKILL.md](SKILL.md)。

## 能玩什么

| 互动 | 读者做什么 | 得到什么 |
|---|---|---|
| 检票 | 点封面按钮 | 列车从出生站重新开一遍 |
| 你今年多大 | 点自己的年龄段 | 他在你这个岁数在干什么 |
| 岔路口 | 替他选一次 | 同路还是岔开，他当年选了什么、后来怎样 |
| 猜一猜 | 三选一猜数字 | 答案，和自己差多远 |
| 亲手做 | 洗碗、扣杀、敲门、推雪球 | 那件事在手指底下发生 |
| 你的车票 | 截图带走 | 年龄、每次选择、每枚章 |

不点也能看：每屏静止时都是一张完整的图。

## 和 v1、v2 比

| | [v1](../z-life-trajectory/) | [v2](../z-life-trajectory-v2/) | v3 |
|---|---|---|---|
| 读者 | 看 | 看 | 点 |
| 结构 | 一屏一个时期 | 一条地铁线，有换乘、终点 | 地铁线上多了岔路口，读者替他选 |
| 封面 | 线路图，小车循环跑 | 自动发车 | 检票才发车 |
| 结尾 | 进度条 | 他的车票 | 他的车票，加一张你的车票 |
| 检查 | 按字体文件估字宽 | 真浏览器里量每个字 | 再加逐个热区点按测试，点过之后的画面也查 |
| 视频 | 一屏一屏滑 | 停多久按字数和动画算 | 一根手指替观众点完 |

三版都在，想要安静一点的长图可以用 v2 或 v1。

## 看看示例

下载后用浏览器打开就能点，手机上效果最好：

- [`examples/jensen-huang.svg`](examples/jensen-huang.svg)：黄仁勋，20 屏，40 个能点的地方，362KB
- [`examples/buffett.svg`](examples/buffett.svg)：巴菲特，20 屏，37 个能点的地方，388KB

自己跑一遍：

```bash
cd z-life-trajectory-v3
python3 scripts/lifeline.py build examples/buffett.json -o buffett.svg --strict -v
python3 scripts/check.py buffett.svg
python3 scripts/tapcheck.py buffett.svg -o taps
python3 scripts/preview.py buffett.svg -o preview -t 9 --tap cover,age-3,fork0-0
python3 scripts/lifeline.py page buffett.svg -o buffett.html --names 巴菲特   # 手机预览页
python3 scripts/record.py examples/buffett.json -o buffett.mp4
```

放进公众号：电脑上打开 `buffett.html`，点「复制到公众号」，到后台正文里粘贴，再发预览到手机上点一遍。

每份示例由两个文件组成：一份 JSON 写事实、处境和选项，一份 `*_art.py` 画这个人专属的插画和手上动作。换个人，照着这两个文件改就行。点击插画怎么写，见 [`references/play.md`](references/play.md)。

## 依赖

- Python 3，`pip install -r requirements.txt`
- Playwright 的 Chromium（检查、点按测试、截图、录屏）
- ffmpeg（只有录视频要用）
- 字体：默认用思源宋体量字宽，没有就依次找 Noto Serif CJK、宋体；也可以用 `--font` 或环境变量 `LIFELINE_FONT` 指定

## 局限

- 微信没有公开 SVG 支持哪些写法，兼容名单来自第三方长期实测。群发前先预览到自己手机上，把黄按钮点一遍
- SVG 里没法计数、没法存东西：车票上亮了几盏灯要读者自己数，刷新页面就从头来
- 引擎管排版、动画和点击，事实靠查资料。岔路口的另一条路也要有出处，按 [`references/research.md`](references/research.md) 核对
- 每个人要写 8~12 个插画块，Agent 写得慢一些，这一步省不得
- 一篇文章放一张最顺；放两张时，配置低的手机上动画会变慢
