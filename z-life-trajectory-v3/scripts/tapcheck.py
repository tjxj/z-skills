#!/usr/bin/env python3
"""用手机尺寸的触屏浏览器把每个热区真的点一遍，点不中或者点了没反应就报错。

    python3 tapcheck.py out.svg                         # 全部热区
    python3 tapcheck.py out.svg --only fork,age         # 名字以这些开头的
    python3 tapcheck.py out.svg --play cover,age-3,fork0-0 -o 截图/   # 按顺序点，每点一下截一张

每个位置都重新打开页面再点，所以几选一的每个选项都能点到；叠在同一个位置的几层（比如五个盘子）会接着点完。
有问题的热区会把点之前、点之后两张截图存进 -o 目录。
"""
import argparse
import io
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from preview import PAGE, load_svg

VW, VH = 375, 760
SPOTS = """() => [...document.querySelectorAll('[data-tap]')].map(e => {
  const r = e.getBoundingClientRect(), s = 750 / innerWidth;
  return [e.dataset.tap, (r.x + r.width / 2) * s, (r.y + r.height / 2 + scrollY) * s]})"""
WATCH = """() => { window.hits = [];
  document.addEventListener('click', e => { const t = e.target.closest('[data-tap]'); hits.push(t ? t.dataset.tap : ''); }, true); }"""
NOW = "() => document.querySelector('svg').getCurrentTime()"
RAN = """t => [...document.querySelectorAll('animate,set,animateTransform')].filter(a => {
  if (!(a.getAttribute('begin') || '').includes('click')) return false;
  try { return a.getStartTime() >= t - 0.05 } catch (e) { return false } }).length"""


def open_page(p, svg):
    br = p.chromium.launch(args=['--disable-gpu'])
    pg = br.new_context(viewport={'width': VW, 'height': VH}, device_scale_factor=2, has_touch=True, is_mobile=True).new_page()
    pg.set_content(PAGE.replace('<head>', '<head><meta name="viewport" content="width=device-width,initial-scale=1">') % svg, wait_until='load')
    pg.evaluate(WATCH)
    return br, pg


def tap(pg, x, y):
    """x、y 是整张图的坐标。先滚到屏幕中间，再用手指点。"""
    s = VW / 750
    pg.evaluate(f'window.scrollTo(0,{y * s - VH / 2})')
    pg.wait_for_timeout(100)
    pg.touchscreen.tap(x * s, y * s - pg.evaluate('window.scrollY'))


def shot(pg, y, path=None):
    """截下 y 所在的那一屏，给了 path 就顺便存盘。"""
    s, i = VW / 750, int(y // 1000)
    pg.evaluate(f'window.scrollTo(0,{i * 1000 * s})')
    pg.wait_for_timeout(60)
    return pg.screenshot(path=path, clip={'x': 0, 'y': i * 1000 * s - pg.evaluate('window.scrollY'), 'width': VW, 'height': 500})


def one_round(args):
    """一个浏览器里依次试几个位置，它们各在不同的屏，互不影响。"""
    svg, spots, wait, out = args
    bad = []
    with sync_playwright() as p:
        br, pg = open_page(p, svg)
        for tags, x, y in spots:
            left = set(tags)
            for k in range(len(tags)):
                a = shot(pg, y)
                t, had = pg.evaluate(NOW), pg.evaluate('hits.length')
                tap(pg, x, y)
                pg.wait_for_timeout(int(wait * 1000))
                hit = pg.evaluate(f'hits.slice({had})[0]')
                ran = pg.evaluate(RAN, t)
                b = shot(pg, y)
                d = ImageChops.difference(*(Image.open(io.BytesIO(v)).convert('L') for v in (a, b))).point(lambda v: 255 if v > 40 else 0)
                why = ''
                if hit not in left:
                    why = f'{tags[0]} 第 {k + 1} 下点到了 {hit or "空白处"}'
                elif not ran:
                    why = f'{hit} 点中了，没有动画启动'
                elif d.histogram()[255] < 300:
                    why = f'{hit} 点中了，画面没变化'
                if why:
                    bad.append(why)
                    os.makedirs(out, exist_ok=True)
                    for v, png in (('before', a), ('after', b)):
                        with open(os.path.join(out, f'{tags[0]}_{k + 1}_{v}.png'), 'wb') as f:
                            f.write(png)
                left.discard(hit)
        br.close()
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('svg')
    ap.add_argument('--only', default='')
    ap.add_argument('--play', default='', help='按顺序点这些热区')
    ap.add_argument('--wait', type=float, default=1.5, help='每点一下等几秒')
    ap.add_argument('-o', '--out', default='tapcheck')
    a = ap.parse_args()
    svg = load_svg(a.svg)
    with sync_playwright() as p:
        br, pg = open_page(p, svg)
        bs = pg.evaluate(SPOTS)
        if a.play:
            os.makedirs(a.out, exist_ok=True)
            where = {t: (x, y) for t, x, y in bs}
            for i, t in enumerate(a.play.split(',')):
                x, y = where[t]
                tap(pg, x, y)
                pg.wait_for_timeout(int(a.wait * 1000))
                shot(pg, y, os.path.join(a.out, f'{i:02d}_{t}.png'))
            print('依次点中', ' '.join(pg.evaluate('hits')))
            shot(pg, float(re.search(r'viewBox="0 0 750 ([\d.]+)"', svg).group(1)) - 500, os.path.join(a.out, 'end.png'))
            br.close()
            return 0
        br.close()
    spots = {}
    for t, x, y in bs:
        if not a.only or t.startswith(tuple(a.only.split(','))):
            spots.setdefault((round(x / 6), round(y / 6)), ([], x, y))[0].append(t)
    rounds, seen = [], {}
    for s in spots.values():
        r = seen[int(s[2] // 1000)] = seen.get(int(s[2] // 1000), -1) + 1
        while len(rounds) <= r:
            rounds.append([])
        rounds[r].append(s)
    with ThreadPoolExecutor(4) as ex:
        bad = [t for v in ex.map(one_round, [(svg, s, a.wait, a.out) for s in rounds]) for t in v]
    total = sum(len(s[0]) for s in spots.values())
    print(f'{total} 个热区，' + ('全部点得到、有反应' if not bad else f'{len(bad)} 处有问题'))
    for t in bad:
        print('  [错误]', t)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
