#!/usr/bin/env python3
"""在真浏览器里量每个字：压字、太挤、出界、字太小、字宽估错，都按屏号列出来。

    python3 check.py out.svg                    # 在几个时刻各查一遍
    python3 check.py out.svg -t 0,4,9,20        # 自己指定时刻
    python3 check.py out.svg --font "PingFang SC"   # 读者手机没有宋体时会换成别的字，再查一遍

有压字、出界或小于 18 的字就返回 1。依赖 playwright。
"""
import argparse
import re
import sys

from playwright.sync_api import sync_playwright

from core import MIN_FONT, Meter
from preview import PAGE, load_svg

JS = '''()=>{const r=[],s=document.querySelector("svg");
for(const e of s.querySelectorAll("text")){
 let o=1,p=e;while(p&&p!==s){o*=parseFloat(getComputedStyle(p).opacity);p=p.parentNode;}
 if(o<=0.05)continue;
 const b=e.getBoundingClientRect(),m=e.getScreenCTM(),f=parseFloat(e.getAttribute("font-size"));
 const k=Math.hypot(m.b,m.a),tilt=Math.abs(Math.atan2(m.b,m.a))>0.03;
 const g=e.querySelector("tspan");
 r.push({s:e.textContent,o,x:b.left+scrollX,y:b.top+scrollY,w:b.width,h:b.height,f:f*k,raw:f,tilt,mix:!!g,
  len:e.getComputedTextLength(),wt:+(e.getAttribute("font-weight")||400),ls:parseFloat(e.getAttribute("letter-spacing")||0),
  mono:!!e.getAttribute("font-family"),ghost:o<0.3||!!e.getAttribute("stroke")});}
return r;}'''


UNIT = re.compile(r'^(岁|年|天|个月|月|个|家|人|次|倍|%|万|亿|万亿|万片|万美元|亿美元)$')   # 数字后面的单位本来就贴着


def box(q):
    """行盒上下各有余白，按字号收紧到字面。"""
    pad = max(0, (q['h'] - q['f'] * 0.9) / 2)
    return q['x'], q['y'] + pad, q['x'] + q['w'], q['y'] + q['h'] - pad


def scan(svg, times, font=None):
    if font:
        svg = re.sub(r'font-family:[^";]*', f"font-family:'{font}',sans-serif", svg, count=1)
    m = Meter()
    found = {}

    def hit(kind, scr, msg, t):
        found.setdefault((kind, scr, msg), []).append(t)

    with sync_playwright() as p:
        br = p.chromium.launch(args=['--disable-gpu'])
        pg = br.new_page(viewport={'width': 750, 'height': 1000})
        pg.set_content(PAGE % svg, wait_until='load')
        pg.evaluate('document.fonts.ready.then(()=>1)')
        pg.evaluate('document.querySelector("svg").pauseAnimations()')
        for i, t in enumerate(times):
            pg.evaluate(f'document.querySelector("svg").setCurrentTime({t})')
            rs = pg.evaluate(JS)
            for r in rs:
                scr = int((r['y'] + r['h'] / 2) // 1000)
                if r['f'] < MIN_FONT - 0.2 and not r['ghost'] and r['f'] > 6 and not r['tilt']:
                    if r['f'] > r['raw'] * 0.97 or r['raw'] < MIN_FONT:
                        hit('字太小', scr, f'{r["s"]!r} 实际 {r["f"]:.0f} 号', t)
                if i == 0 and not font and not r['mono'] and not r['mix']:
                    est = m.width(r['s'], r['raw'], r['wt']) + r['ls'] * len(r['s'])
                    if r['len'] - est > max(3, 0.03 * est) or est - r['len'] > max(16, 0.1 * est):
                        hit('字宽偏差', scr, f'{r["s"]!r} 估 {est:.0f} 实 {r["len"]:.0f}', t)
            vis = [r for r in rs if not r['ghost']]
            for r in vis:
                if r['x'] < 12 or r['x'] + r['w'] > 738:
                    hit('出界', int(r['y'] // 1000), f'{r["s"]!r} {r["x"]:.0f}—{r["x"] + r["w"]:.0f}', t)
            vis.sort(key=lambda r: r['y'])
            for a in range(len(vis)):
                u = vis[a]
                A = box(u)
                for v in vis[a + 1:]:
                    if v['y'] > u['y'] + u['h']:
                        break
                    if u['s'] == v['s'] or (u['s'].isdigit() and v['s'].isdigit() and u['f'] == v['f']):
                        continue
                    B = box(v)
                    ox, oy = min(A[2], B[2]) - max(A[0], B[0]), min(A[3], B[3]) - max(A[1], B[1])
                    scr = int((v['y'] + v['h'] / 2) // 1000)
                    if ox > 1 and oy > 1:
                        hit('压字', scr, f'{u["s"]!r} × {v["s"]!r} {ox:.0f}×{oy:.0f}', t)
                    elif oy > 8 and -6 < ox <= (1 if max(len(u['s']), len(v['s'])) > 2 else -3) and not (u['mix'] or v['mix']) and not (UNIT.match(u['s']) or UNIT.match(v['s'])):
                        hit('太挤', scr, f'{u["s"]!r} | {v["s"]!r} 间距 {-ox:.0f}', t)
        br.close()
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('svg')
    ap.add_argument('-t', '--times', default='0,1.6,3.2,4.8,6.6,8.4,11,14')
    ap.add_argument('--font', help='强制换成某个字体再查')
    a = ap.parse_args()
    times = [float(x) for x in a.times.split(',') if x]
    found = scan(load_svg(a.svg), times, a.font)
    bad = 0
    for (kind, scr, msg), ts in sorted(found.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        print(f'  [屏 {scr:02d}] {kind}  {msg}  t={",".join(f"{t:g}" for t in ts[:4])}{"…" if len(ts) > 4 else ""}')
        bad += kind in ('压字', '出界', '字太小')
    print(f'{len(times)} 个时刻，{bad} 处要改，{len(found) - bad} 处提醒')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
