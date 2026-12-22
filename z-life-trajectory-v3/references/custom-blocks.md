# 给这个人画插画

通用块能讲清数字，讲不出这个人。每位人物挑 8~12 个只属于他的场景，画成会动的插画，其中 5~8 个让读者动手：在 Denny's 洗碗、把弹珠机搬进理发店、推三把雪球。

这份讲静态部分和自动播的动画，点击部分在 `play.md`。

现成的例子：

- `examples/jensen_art.py`：能点的有翻单词卡、乒乓球扣杀、洗五个盘子、方块塞三角洞、CPU 和 GPU 赛跑、让 AlexNet 认图；自动播的有宿舍、贪吃蛇、芯片，整屏 `diner`、`suspended`
- `examples/buffett_art.py`：能点的有卖六瓶可乐、弹珠机发球、开巧克力盒、三扇门、雪球化雪花，整屏 `knock` 敲门、`slope` 推雪球；自动播的有按指纹、遇见芒格、空椅子、归于安静、复利曲线

## 文件和加载

在 spec 同目录建一个 .py，spec 里写 `"plugins": ["someone_art.py"]`：

```python
from core import EASE, OUT, RX, SPINE, TX, Track, circ, group, path, rect
from props import bust, cloud, floor, tree

CW = RX - TX          # 584，内容宽


def bookshelf(c, top, b):
    """内容块：返回这块占多高。b 就是 JSON 里的这一项，字段随你定。"""
    H = b.get('height', 320)
    tl = c.timeline(8)                                   # 一轮 8 秒，引擎会再加几秒停留
    a = [rect(0, 0, CW, H, '#EFE6D6', 18), floor(CW, H - 60, H, '#C9AE84')]
    for i in range(6):                                   # 六本书一本本放上去
        t = 0.5 + 0.4 * i
        a.append(tl.pop(120 + 60 * i, H - 130, t, rect(-20, -70, 40, 140, c.pc, 4)))
    a.append(c.label(CW / 2, 52, b['title'], 30, c.fg, 900))
    c.story(3.4)                                         # 几秒演完，录视频时按它算停多久
    c.add(group(''.join(a), TX, top))
    return H


def arrival(c, y0, scr, tl):
    """整屏动画：自己画主线、站牌、灯牌。"""
    from screens import board, led, spine
    spine(c, y0, y0 + 1000, c.pc)
    board(c, y0, scr)
    led(c, y0 + 918, scr['_next'][1], scr['_next'][0])


BLOCKS = {'bookshelf': bookshelf}
SCREENS = {'arrival': arrival}
```

JSON 里这样用：`{"type": "bookshelf", "title": "十年读完一千本"}`；整屏用 `{"type": "custom", "draw": "arrival", "at": 1999.5, "title": "…", "data": {…}}`。

每个内容块会被调用两次：先量高度，再真正画。所以高度只能由 `b` 决定，要随机就用固定种子。

图画在哪里：`c.add` 放底图和自动播的动画，`c.over` 放按钮、热区和点了才出现的东西。

## 时间轴 `tl`

所有时刻都写秒。元素的基础属性写最终状态，动画负责从头演一遍再停在最终状态。

| 写法 | 效果 |
|---|---|
| `tl.anim('opacity', [(0, 0), (1, 0), (1.3, 1)])` | 改一个属性，每项是 (秒, 值[, 缓动]) |
| `tl.move('translate', [(0, '-80 0'), (2, '0 0', OUT)])` | 平移、旋转、缩放 |
| `tl.show(t, 内容)` | 第 t 秒淡入 |
| `tl.pop(x, y, t, 内容)` | 第 t 秒弹出来，内容以 (0,0) 为中心画 |
| `path(d, 颜色, 粗, dash=f'{ln} {ln+4}', inner=tl.grow(t0, t1, ln))` | 一笔画出来，ln 是路径长度 |
| `tl.ride(Track(d), [(0, 0), (3, 长度, EASE)], 终点坐标, 内容)` | 沿一条线走，会转向 |
| `loop('cy', '0;-8;0', 2.4)` | 小循环，比如呼吸、摇晃 |
| `tl.end` | 这一轮的最后一刻，收尾动画用它算，别写死秒数 |

缓动：`EASE` 先快后慢，`OUT` 冲出去再停，`IN` 慢慢起步。

## 画笔 `c`

| 写法 | 用来 |
|---|---|
| `c.add(…)` | 输出，可以一次给好几段 |
| `c.text(x, y, 字, 字号, 颜色, 粗细, anchor=, limit=)` | 写字，返回一段 SVG；`limit` 是右边界，超了会提醒 |
| `c.label(x, y, 字, 字号, 颜色, 粗细)` | 居中写字，用在插画里 |
| `c.fit(字, 字号, 粗细, 宽)` | 放不下就缩，返回合适的字号 |
| `c.tw(字, 字号, 粗细)` / `c.wrap(…)` | 量宽 / 自动换行 |
| `c.icon(名字, cx, cy, scale)` | 50 个现成小图标 |
| `c.marker(SPINE, y, 'major')` | 在主线上点一站 |
| `c.T['ACCENT']`、`c.pc`、`c.pt`、`c.fg`、`c.muted`、`c.acc` | 主题色、阶段色、阶段文字色、正文色、灰、强调色，深色屏会自动换 |

图形：`rect(x, y, 宽, 高, 填充, 圆角)`、`circ(x, y, 半径, 填充)`、`path(d, 描边, 粗)`、`group(内容, x, y)`。常用零件在 `scripts/props.py`：`bust` 人物半身、`mug` 杯子、`steam` 热气、`cloud`、`moon`、`stars`、`tree`、`pine`、`palm`、`waves`、`plane`、`coin`、`envelope`、`rays`。

## 容易踩的坑

- **没有裁切**。动的东西一直留在卡片范围里：要么停在边上淡出，要么用同色块盖住
- 卡片底边用 `floor()`，直接画矩形会露出直角
- `tl.move` 会覆盖同一个元素上的 `transform`。先用外层 `group` 定位，动画放里层
- 要绕着自己转，先把图形画在 (0,0) 周围，再定位
- 一屏只讲一个动作，3~5 秒演完，剩下的时间停住让人看
- 字号 18 起步，插画里的字建议 22 以上；字和边框至少留 12 像素
- 会动的属性只能是 x、y、width、height、opacity、fill、stroke-width、stroke-dashoffset、visibility 和 transform。`r`、`cx`、`cy`、`stroke` 会被公众号过滤，圆想变大就用 `tl.move('scale', …)` 或 `tl.ripple(…)`
- 不用 id、渐变、滤镜、clipPath、mask、animateMotion，`build` 会直接报错

## 画完检查

```bash
python3 "$SK/scripts/preview.py" person.svg -o preview -t 0.5,2,4,9 --screens 5
```

看四个时刻：刚开始、演到一半、快演完、停住。人物和物件拿给没看过的人，应该一眼认得出是什么。
