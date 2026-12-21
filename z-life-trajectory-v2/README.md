# z-life-trajectory-v2 人生轨迹长图 v2

把一位人物的一生做成一条会动的地铁线。封面自动发车，一屏一站，换阶段就换线换色，屏底报「下一站」，终点收成一张人生车票。成品是一张超长动态 SVG，每屏 750×1000（3:4），可以直接粘进公众号；也能录成 1080×1440 的竖屏视频。

<img src="docs/preview.jpg" width="100%">

```bash
npx skills add tjxj/z-skills --skill z-life-trajectory-v2
pip install Pillow playwright && python3 -m playwright install chromium
```

然后对 Agent 说「用人生轨迹 v2 做一张 XX 的一生」。完整流程见 [SKILL.md](SKILL.md)。

## 和 v1 比，换了什么

| | [v1](../z-life-trajectory/) | v2 |
|---|---|---|
| 结构 | 一屏一个时期，往下翻 | 一条地铁线贯穿全片，有换乘、停运、终点 |
| 字号 | 最小 13 | 最小 18，按手机宽度定，每屏汉字 110 以内 |
| 封面 | 线路图，小车循环跑 | 自动发车，年份和年数跟着车一起涨 |
| 节奏 | 站点屏为主 | 章节、站点、引语、整屏动画、终点五种屏型 |
| 新图块 | | 人生格子、数量级阶梯、翻牌数字、撕日历、并行的另一条线 |
| 结尾 | 进度条 | 人生车票，一根条码是一年 |
| 检查 | 按字体文件估字宽 | 再加一道：真浏览器里逐字量，压字、出界都报出来 |
| 视频 | 每屏停一会，再滑到下一屏 | 停多久按字数和动画长度算，附封面图、卡点表、手机版 |

v1 还在，想要安静一点的长图可以继续用它。

## 看看示例

用浏览器打开就能看动画：

- [`examples/jensen-huang.svg`](examples/jensen-huang.svg)：黄仁勋，21 屏，291KB。还在路上的人，沿线跑的是列车
- [`examples/buffett.svg`](examples/buffett.svg)：巴菲特，22 屏，367KB。已经走完的一生，沿线滚的是越来越大的雪球

自己跑一遍：

```bash
cd z-life-trajectory-v2
python3 scripts/lifeline.py build examples/buffett.json -o buffett.svg --strict -v
python3 scripts/check.py buffett.svg
python3 scripts/preview.py buffett.svg -o preview -t 9
python3 scripts/record.py examples/buffett.json -o buffett.mp4
```

每份示例由两个文件组成：一份 JSON 写事实和排版，一份 `*_art.py` 画这个人专属的插画。换个人，照着这两个文件改就行。

## 依赖

- Python 3，`pip install -r requirements.txt`
- Playwright 的 Chromium（检查、截图、录屏）
- ffmpeg（只有录视频要用）
- 字体：默认用思源宋体量字宽，没有就依次找 Noto Serif CJK、宋体；也可以用 `--font` 或环境变量 `LIFELINE_FONT` 指定

## 局限

- 引擎管排版和动画，事实靠查资料。生成前按 [`references/research.md`](references/research.md) 核对每个日期和数字
- 好看与否，一大半在专属插画上。每个人要写 5~12 个插画块，Agent 写得慢一些，这一步省不得
- 读者手机上没有宋体时会换成别的字体，用 `check.py --font "PingFang SC"` 多查一遍
- 每屏动画各自循环，读者滑到时可能正演到一半，所以演完会多停几秒
