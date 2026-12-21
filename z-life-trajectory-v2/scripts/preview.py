#!/usr/bin/env python3
"""把长 SVG 在指定时刻定格，切成一屏一张 PNG，再拼一张总览图，方便逐屏检查。

    python3 preview.py out.svg -o 预览/               # 默认定格在第 5 秒
    python3 preview.py out.svg -o 预览/ -t 1,5,9      # 多个时刻，各出一套
    python3 preview.py out.svg -o 预览/ --phone       # 按手机正文宽度 358px 出图，看字够不够大
    python3 preview.py out.svg -o 预览/ --screens 3,7 --scale 2

依赖 playwright（pip install playwright && python3 -m playwright install chromium）。
"""
import argparse
import os
import re

from playwright.sync_api import sync_playwright

PAGE = ('<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0;padding:0;background:#fff}'
        'svg{display:block}</style></head><body>%s</body></html>')


def load_svg(path):
    s = open(path, encoding='utf-8').read()
    return re.search(r'<svg.*?</svg>', s, re.S).group(0) if path.endswith('.md') else s


def render(svg_path, out_dir, times=(5.0,), screens=None, scale=1.0, sheet=True, phone=False, cols=6, prefix=''):
    svg = load_svg(svg_path)
    h = float(re.search(r'viewBox="0 0 [\d.]+ ([\d.]+)"', svg).group(1))
    ns = max(1, round(h / 1000))
    cw = 358 if phone else 750
    ch = 1000 * cw / 750
    os.makedirs(out_dir, exist_ok=True)
    idx = [i for i in (screens if screens is not None else range(ns)) if i < ns]
    outs = []
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--disable-gpu'])
        pg = br.new_page(viewport={'width': cw, 'height': int(ch) + 1}, device_scale_factor=3 if phone else scale)
        pg.set_content(PAGE % svg, wait_until='load')
        pg.evaluate('document.fonts.ready.then(()=>1)')
        pg.evaluate('document.querySelector("svg").pauseAnimations()')
        for t in times:
            pg.evaluate(f'document.querySelector("svg").setCurrentTime({t})')
            tag = f'{prefix}t{t:g}'.replace('.', '_') + ('_phone' if phone else '')
            shots = []
            for i in idx:
                path = os.path.join(out_dir, f'{tag}_s{i:02d}.png')
                pg.evaluate(f'window.scrollTo(0,{i * ch})')
                pg.screenshot(path=path, clip={'x': 0, 'y': i * ch, 'width': cw, 'height': ch}, full_page=True)
                shots.append(path)
            outs += shots
            if sheet and len(shots) > 1:
                outs.append(contact_sheet(shots, os.path.join(out_dir, f'{tag}_sheet.jpg'), cols))
        br.close()
    return outs


def contact_sheet(paths, out, cols=6, thumb_w=360):
    from PIL import Image
    ims = [Image.open(p).convert('RGB') for p in paths]
    th = int(ims[0].size[1] * thumb_w / ims[0].size[0])
    rows, pad = (len(ims) + cols - 1) // cols, 14
    sheet = Image.new('RGB', (cols * (thumb_w + pad) + pad, rows * (th + pad) + pad), '#CFC8B8')
    for k, im in enumerate(ims):
        sheet.paste(im.resize((thumb_w, th), Image.LANCZOS), (pad + k % cols * (thumb_w + pad), pad + k // cols * (th + pad)))
    sheet.save(out, quality=88)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('svg', help='.svg 文件，或含内联 SVG 的 .md（取第一张）')
    ap.add_argument('-o', '--out', default='preview')
    ap.add_argument('-t', '--times', default='5', help='逗号分隔的秒数')
    ap.add_argument('--screens', help='只出这几屏，逗号分隔（从 0 数，0 是封面）')
    ap.add_argument('--scale', type=float, default=1.0)
    ap.add_argument('--cols', type=int, default=6, help='总览图一行放几屏')
    ap.add_argument('--phone', action='store_true', help='按公众号正文在手机上的宽度出图（358px，3 倍屏）')
    ap.add_argument('--no-sheet', action='store_true')
    a = ap.parse_args()
    times = [float(x) for x in a.times.split(',') if x]
    screens = [int(x) for x in a.screens.split(',')] if a.screens else None
    for p in render(a.svg, a.out, times, screens, a.scale, not a.no_sheet, a.phone, a.cols):
        print(p)


if __name__ == '__main__':
    main()
