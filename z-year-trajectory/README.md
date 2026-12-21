# z-year-trajectory 普通人年度轨迹

把一个人这一年的资料（年度计划、每月数据表、写过的文章、做过的项目）排成一张会动的年度长图：封面是「年度线路图」，往下是每月数据、按季度展开的节点、年初 Flag 和年底兑现的对照、同一年的行业大事、一个大数字，最后收在年度进度条。每屏 750×1000（3:4），可以直接粘进公众号；也能录成 1080×1440 的竖屏视频。

它是 [z-life-trajectory](../z-life-trajectory/README.md) 的普通人版。名人的生平查百科就能写，普通人的一年散在自己的文件里，所以这一版先读资料、列事实表，再排版。节点下面会印一行「出处：…」，查不到出处的条目直接报错。

```bash
npx skills add tjxj/z-skills --skill z-year-trajectory
pip install -r requirements.txt && python3 -m playwright install chromium
```

## 怎么用

1. 把这一年的资料放进一个 ima 知识库，在 WorkBuddy 里给 Agent 授权 ima；资料放在本地文件夹也行
2. 对 Agent 说「用年度轨迹这个 Skill，把我的 2026 排成一张长图」
3. 排版前先核对一遍事实表里的日期和数字

完整流程见 [SKILL.md](SKILL.md)，事实表字段见 [references/facts.md](references/facts.md)，ima 的读库和回存顺序见 [references/ima.md](references/ima.md)。

## 脚本

| 脚本 | 作用 |
| --- | --- |
| `monthly_stats.py` | 把 xls / xlsx / csv 明细表按月汇总，阅读数据、跑步记录、账单、书单都行 |
| `make_spec.py` | 把事实表排成版面，缺出处就报错退出 |
| `lifeline.py` | 渲染长图，检查文字出界、过挤、过空和公众号兼容 |
| `preview.py` | 逐屏截图，再拼一张总览 |
| `record.py` | 录 3:4 竖屏视频，不带音轨，配乐在剪辑软件里加 |

## 跑一遍示例

`templates/` 里是一份虚构的例子：业余跑者阿禾的一年。

```bash
cd z-year-trajectory
python3 scripts/make_spec.py templates/facts.example.json --stats templates/stats.example.json -o ahe.json
python3 scripts/lifeline.py build ahe.json -o ahe.svg
python3 scripts/preview.py ahe.svg -o preview -t 4
```

`ahe.svg` 用浏览器打开就能看动画。例子每屏只放了一两条，会提示几屏过空（SPARSE），真实资料每屏放 3 条左右就好。

## 依赖

- Python 3，`pip install -r requirements.txt`
- Playwright 的 Chromium（截图、录屏）
- ffmpeg（录屏）
- 字体：默认用思源宋体量字宽，没有就依次找 Noto Serif CJK、宋体；也可以用 `--font` 或环境变量 `LIFELINE_FONT` 指定

## 注意

- 要公开发的图，把真名、单位这类词写进 `facts.json` 的 `forbid`，图里出现就报错
- 数字以原表为准，按月汇总后抽查两三个月再排版
- ima 目前不收视频格式，mp4 留在本地
- 字宽按本机字体量，读者手机上的字体不一样时，个别长行可能比预期宽一点
