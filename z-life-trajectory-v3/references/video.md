# 录视频

`scripts/record.py` 把长图录成 3:4 竖屏视频：镜头停稳，这一屏才开演；一根手指伸进来，把这屏能点的点完；再缓动滑到下一屏。视频无声，配乐和配音在剪辑软件里加。

## 依赖

```bash
pip install playwright && python3 -m playwright install chromium
brew install ffmpeg            # Linux 用 apt install ffmpeg
```

## 命令

```bash
python3 "$SK/scripts/record.py" person.json --plan                     # 只看时间表
python3 "$SK/scripts/record.py" person.json -o person.mp4 --test 3,9,40 # 只截这几个时刻，存到 person_test/
python3 "$SK/scripts/record.py" person.json -o person.mp4              # 正式录
```

| 参数 | 说明 |
|---|---|
| `--glide` | 每次切屏滑几秒，默认 1.4 |
| `--jobs` | 几路一起渲染，默认取一半核心、最多 6 路 |
| `--crf` | 画质，默认 16，越小越清晰 |
| `--phone-mb` | 原画超过这个体积就再压一份手机版，默认 30，0 表示不压 |
| `--fps` / `--width` | 默认 30 / 1080，高度按 3:4 算 |

## 得到什么

| 文件 | 内容 |
|---|---|
| `person.mp4` | 原画，1080×1440，H.264，无声 |
| `person-phone.mp4` | 同尺寸，两遍编码压到 30MB 以内，方便传到手机。原画本来就小时不生成 |
| `person-cover.jpg` | 封面，取自视频第一屏跑完的那一刻 |
| `person-beats.txt` | 卡点表，每屏的到达、离开、停留时刻和每次点按的时刻，配乐、加点击音效时照着对 |

20 屏的巴菲特示例录出来 3 分 20 秒，原画 44MB，手机版 27MB；12 核电脑开 6 路，67 秒录完。

## 手指点哪里

默认把每屏能点的地方从上到下、从左到右点一遍，叠在同一处的几下连着点完。几选一的规则：

| 屏 | 手指选 |
|---|---|
| 你今年多大 | 28—32 岁 |
| 岔路口 | 跟着主人公选。等观众读完处境才点 |
| 猜一猜 | 先猜错一个，揭晓时才有落差 |

想换就在那一屏写 `"auto": ["fork0-1"]`，按顺序列热区名，名字用 `preview.py --list-taps` 看；写 `"auto": []` 就不点。

## 每屏停多久

- 章节屏：动画演完再停 1 秒，最少 3.6 秒
- 其他屏：取「读完字」和「演完动画再停 1.5 秒」里更长的那个，最少 4.6 秒，最多 12.5 秒
- 有点按的屏：最后一下演完再停 1.7 秒，岔路口停 3 秒，留时间读揭晓
- 最后一屏多停 1.8 秒

想手动指定，在那一屏写 `"hold": 秒数`，封面写在 `cover` 里。动画多久演完，由块里的 `c.story(秒)` 告诉引擎。

## 检查

```bash
ffprobe -v error -show_entries format=duration:stream=width,height,color_space -of compact person.mp4
ffmpeg -v error -ss 50 -i person.mp4 -frames:v 1 -y check_50s.jpg
```

抽几帧：开头、某次切屏中间、深色屏、最后一屏。

| 现象 | 处理 |
|---|---|
| 太长 | 给信息少的屏写更小的 `hold`，或把 `--glide` 调到 1.2 |
| 某屏读不完就切走 | 给那一屏写更大的 `hold` |
| 自动播的动画没演完就切走 | 插画里补上 `c.story(演完的秒数)` |
| 手指挡住关键的字 | 手指的落点跟着按钮上那只小手走，把小手往旁边挪；没有小手的热区点正中间 |
