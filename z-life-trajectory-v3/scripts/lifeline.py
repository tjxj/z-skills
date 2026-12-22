#!/usr/bin/env python3
"""人生地铁线 v3（互动版）：把一个人的一生做成一张能点着玩的长 SVG，每屏 750×1000（3:4），可以直接粘进公众号。

    python3 lifeline.py build spec.json -o out.svg --strict   # 生成并自检，有提醒也算失败
    python3 lifeline.py lint out.svg --forbid 词1,词2          # 只查公众号兼容和字号
    python3 lifeline.py embed out.svg 文章.md                  # 放进文章里的 <!-- lifeline --> 标记
    python3 lifeline.py page out.svg -o out.html --names 某某   # 手机预览页，也能一键复制进公众号
    python3 lifeline.py icons icons.svg                       # 看看有哪些会动的小图标
"""
import argparse
import contextlib
import importlib.util
import json
import os
import re
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import icons as ICONS  # noqa: E402
from core import *  # noqa: E402,F401,F403
from core import CONTENT_BOTTOM, CONTENT_TOP, LED_Y, MIN_FONT, THEMES, TL, Ctx, Meter, phase_at, phase_by  # noqa: E402
import blocks as B  # noqa: E402
import page as PG  # noqa: E402
import play as P  # noqa: E402
import screens as S  # noqa: E402

FORBIDDEN_MARKUP = [
    (r'\sid=', '出现 id 属性，公众号会剥掉'), (r'url\(#', '引用了 url(#…)'), (r'href="#', '引用了 href=#'),
    (r'<style', '出现 <style> 元素'), (r'<script', '出现 <script>'), (r'<defs', '出现 <defs>'),
    (r'<filter', '出现滤镜'), (r'Gradient', '出现渐变'), (r'<use\b', '出现 <use>'), (r'<mpath', '出现 <mpath>'),
    (r'<clipPath', '出现 clipPath'), (r'<mask', '出现 mask'), (r'foreignObject', '出现 foreignObject'),
    (r'<image', '出现 <image>'), (r'@keyframes', '出现 CSS 动画'), (r'。', 'SVG 里出现全角句号'),
    (r'<animateMotion|keyPoints', '用了 animateMotion/keyPoints，编辑器可能过滤，改用 TL.ride'),
]
# 公众号保留的动画属性。微信没有公开名单，这是第三方编辑器长期实测的结果
ANIMATABLE = {'x', 'y', 'width', 'height', 'opacity', 'stroke-width', 'stroke-linecap', 'stroke-dashoffset', 'fill', 'visibility', 'transform'}
SHAKY = {'d', 'points'}


def lint(svg, forbid=()):
    errs, warns = [], []
    for pat, msg in FORBIDDEN_MARKUP:
        if re.search(pat, svg):
            errs.append(msg)
    if re.search(r'\n\s*\n', svg):
        errs.append('SVG 里有空行，粘进公众号会断开')
    for w in forbid or []:
        if w and w in svg:
            errs.append(f'出现禁用词「{w}」')
    small = sorted({float(x) for x in re.findall(r'font-size="([\d.]+)"', svg) if float(x) < MIN_FONT})
    if small:
        errs.append(f'TINY 有小于 {MIN_FONT} 的字号 {small}，手机上看不清')
    attrs = set(re.findall(r'<(?:animate|animateTransform|set)\b[^>]*attributeName="([^"]+)"', svg))
    if attrs - ANIMATABLE - SHAKY:
        errs.append(f'动画用了公众号会过滤的属性 {sorted(attrs - ANIMATABLE - SHAKY)}，半径和坐标改用 animateTransform')
    if attrs & SHAKY:
        warns.append(f'动画用了 {sorted(attrs & SHAKY)}，公众号里时灵时不灵')
    for tag in re.findall(r'<(?:animate|animateTransform|set)\b[^>]*>', svg):
        if 'begin="click' in tag:
            if 'fill="freeze"' not in tag:
                warns.append('点击动画没写 fill="freeze"，演完会弹回去')
                break
        elif 'repeatCount="indefinite"' not in tag:
            warns.append('有动画没写 repeatCount="indefinite"，播一次就停')
            break
    for w, h, tag in re.findall(r'<rect[^>]*?width="([\d.]+)" height="([\d.]+)"[^>]*data-tap="([^"]+)"', svg):
        if min(float(w), float(h)) < 92:
            warns.append(f'热区 {tag} 只有 {w}×{h}，手机上点不准，宽高都要 92 以上')
    bad = re.search(r'="[^"]*\b(?:nan|inf|None)\b[^"]*"', svg)
    if bad:
        errs.append(f'有属性算坏了：{bad.group(0)[:80]}')
    kb = len(svg.encode('utf-8')) / 1024
    if kb > 400:
        warns.append(f'体积 {kb:.0f}KB，超过 400KB，公众号编辑器可能变卡')
    return errs, warns


def hanzi(body):
    return sum(len(re.findall(r'[㐀-鿿]', t)) for a, t in re.findall(r'<text([^>]*)>([^<]*)', body) if 'stroke=' not in a)


def load_plugins(spec, base_dir):
    """插画插件：导出 BLOCKS = {名字: 块函数} 和/或 SCREENS = {名字: 整屏函数}。"""
    bl, sc = {}, {}
    for p in spec.get('plugins', []):
        full = os.path.join(base_dir, p)
        sp = importlib.util.spec_from_file_location('plugin_' + re.sub(r'\W', '_', p), full)
        m = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(m)
        bl.update(getattr(m, 'BLOCKS', {}))
        sc.update(getattr(m, 'SCREENS', {}))
    return bl, sc


def prepare(spec):
    """补全阶段、站号、年龄、下一站这些能算出来的字段。"""
    line, screens = spec['line'], spec['screens']
    ph = line['phases']
    for i, p in enumerate(ph):
        p.setdefault('from', line['born'] if i == 0 else ph[i - 1]['to'])
        p.setdefault('to', line['end'])
        p.setdefault('id', f'p{i + 1}')
    names = []
    for scr in screens:
        t = scr.setdefault('type', 'station')
        p = phase_by(line, scr['phase']) if scr.get('phase') else phase_at(line, scr.get('at', line['end']))
        scr['_ph'] = p
        gap = ' ' if p['name'][-1].isascii() else ''
        scr['_line'] = f'{p["name"]}{gap}线'
        if t == 'chapter':
            scr.setdefault('at', p['from'])
            names.append((scr.get('led_label', '换乘'), scr.get('led', scr['_line'])))
        elif t in P.LED:
            names.append(P.LED[t])
        else:
            names.append(('下一站', scr.get('led') or scr.get('title') or scr.get('lead') or ''))
    for i, scr in enumerate(screens, 1):
        scr['_i'], scr['_no'] = i, f'{i:02d}'
        nx = scr.get('next')
        scr['_next'] = (scr.get('next_label', '下一站'), nx) if nx else (names[i] if i < len(screens) else ('', ''))
        scr['_prev'] = screens[i - 2]['_ph'] if i > 1 else ph[0]
        scr['_change'], scr['_first'] = scr['_prev'] is not scr['_ph'], scr['_ph'] is ph[0]
    for k, scr in enumerate(s for s in screens if s['type'] == 'fork'):
        scr['_k'] = k
    first = names[0]
    spec['cover']['_next'] = (spec['cover'].get('next_label', '起点站' if screens[0]['type'] == 'chapter' else first[0]), spec['cover'].get('next', first[1]))
    return spec


def ground(T, y, h, dark):
    base, dot = (T['DARK'], T['DDOT']) if dark else (T['PAPER'], T['DOT'])
    rows = ''.join(f'M15 {v}H750' for v in range(y + 15, y + h, 30))
    return [f'<rect y="{y}" width="{W}" height="{h}" fill="{base}"/>',
            f'<path d="{rows}" fill="none" stroke="{dot}" stroke-width="2.4" stroke-linecap="round" stroke-dasharray="0 30"/>']


def draw(c, y0, scr, reg, custom):
    """画一屏，返回内容占比。"""
    t = scr['type']
    if t in P.SCREENS:
        P.SCREENS[t](c, y0, scr)
        return 1
    if t == 'chapter':
        S.chapter(c, y0, scr, c.timeline(scr.get('dur', 9)))
        return 1
    if t == 'final':
        S.final(c, y0, scr, c.timeline(scr.get('dur', 16)))
        return 1
    if t == 'custom':
        fn = custom.get(scr['draw'])
        if not fn:
            raise SystemExit(f'插件里没有整屏函数 {scr["draw"]}')
        fn(c, y0, scr, c.timeline(scr.get('dur', 9)))
        return 1
    sp = scr.get('spine', {})
    w = c.ph.get('width', 10)
    top, bottom = y0, y0 + SH
    spine_color = sp.get('color') or c.pc
    S.spine(c, top, y0 + sp.get('to', SH), spine_color, w)
    for cp in S.active_companions(c.line, scr):
        S.spine(c, top, bottom, cp['color'], cp.get('w', 7), x=SPINE + cp.get('dx', 15), flow=False)
    if t == 'quote':
        y = S.quote_screen(c, y0, scr, c.timeline(scr.get('dur', 9)))
        fill = B.layout(c, reg, scr.get('blocks', []), y0 + y + 16, y0 + CONTENT_BOTTOM)
    else:
        S.board(c, y0, scr)
        fill = B.layout(c, reg, scr.get('blocks', []), y0 + CONTENT_TOP, y0 + CONTENT_BOTTOM)
    if scr['_next'][1] and scr.get('led_show', True):
        S.led(c, y0 + LED_Y, scr['_next'][1], scr['_next'][0])
    return fill


@contextlib.contextmanager
def checking(where):
    """漏写必填字段时，说清楚是哪一屏、哪个字段、哪行代码要用。"""
    try:
        yield
    except KeyError as e:
        f = traceback.extract_tb(e.__traceback__)[-1]
        raise SystemExit(f'{where}缺字段 {e}（{os.path.basename(f.filename)}:{f.lineno} 要用）') from None


def build(spec, base_dir='.', font=None, video=None):
    """返回 dict(svg, errs, warns, screens)。screens 里是每屏的汉字数和故事时长。

    video = dict(begin=[每屏开演的秒数], lead=开演后先静止多久, hold=[每屏停留]) 时，
    长动画会等镜头到了再从头演，停留期间不会重播。
    """
    raw = json.dumps(spec, ensure_ascii=False)
    with checking('spec '):
        spec = prepare(json.loads(raw))
    T = dict(THEMES[spec.get('theme', 'terra')])
    T.update(spec.get('colors', {}))
    line = spec['line']
    if not line.get('stops'):
        raise SystemExit('line.stops 不能为空')
    c = Ctx(T, Meter(font or spec.get('font')), line)
    bl, custom = load_plugins(spec, base_dir)
    reg = {**B.BLOCKS, **P.BLOCKS, **bl}
    ns = 1 + len(spec['screens'])
    c.goal, c.ta = P.goal(spec), spec.get('pronoun', '他')
    if 'pronoun' not in spec and raw.count('她') > raw.count('他') - raw.count('其他'):
        c.warns.append('正文里「她」比「他」多：人物是女性，顶层加 "pronoun": "她"；是男性，写 "pronoun": "他" 就不再提醒')
    out, info, plain = [], [], 0
    for i in range(ns):
        c.screen, c.y0, c.story_end = i, i * SH, 0.0
        if video:
            c.begin, c.lead, c.min_T = video['begin'][i], video['lead'] if i else video.get('lead0', 0.0), video['hold'][i] + video['glide'] + 1.2
        mark = len(c.buf)
        if i == 0:
            c.dark, c.ph = False, line['phases'][0]
            out += ground(T, 0, SH, False)
            with checking('封面 cover '):
                P.cover(c, 0, spec)
        else:
            scr = spec['screens'][i - 1]
            c.dark, c.ph = bool(scr.get('dark')), scr['_ph']
            if scr['type'] not in ('chapter', 'fork'):
                out += ground(T, i * SH, SH, c.dark)
            with checking(f'屏 {i:02d}（{scr["type"]}）'):
                draw(c, i * SH, scr, reg, custom)
            kinds = {b['type'] for b in scr.get('blocks', [])}
            plain = plain + 1 if scr['type'] == 'station' and kinds <= B.PLAIN else 0
            if plain == 2:
                c.warn('MONOTONE 连着两屏只有文字，中间换一屏带图或带数字的')
        body = ''.join(c.buf[mark:])
        hz = hanzi(body)
        if i and i < ns - 1 and scr['type'] not in ('ages', 'yours', 'final') and hz > spec.get('max_hanzi', 115):
            c.warn(f'DENSE 这一屏有 {hz} 个汉字，手机上读着累，删到 110 以内')
        info.append(dict(hanzi=hz, story=c.story_end, title='封面' if not i else spec['screens'][i - 1].get('title') or spec['screens'][i - 1]['_ph']['name'],
                         kb=len(body.encode()) / 1024))
        out += c.buf[mark:]
        del c.buf[mark:]
    out += c.over
    H = ns * SH
    style = f'display:block;max-width:750px;margin:0 auto;overflow:hidden;-webkit-tap-highlight-color:transparent;font-family:{SERIF}'
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" style="{style}">\n'
           + '\n'.join(s for s in out if s.strip()) + '\n</svg>')
    errs, warns = lint(svg, spec.get('forbid', []))
    return dict(svg=svg, errs=errs, warns=c.warns + warns, screens=info)


# ---------------------------------------------------------------- 命令行
def _cmd_build(a):
    spec = json.load(open(a.spec, encoding='utf-8'))
    r = build(spec, os.path.dirname(os.path.abspath(a.spec)), a.font)
    out = a.out or os.path.splitext(a.spec)[0] + '.svg'
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(r['svg'])
    ns = len(r['screens'])
    print(f'written {out}  {ns} 屏（750x{ns * SH}）  {len(r["svg"].encode()) / 1024:.0f}KB  {r["svg"].count("<animate")} 个动画')
    if a.verbose:
        for i, s in enumerate(r['screens']):
            print(f'  {i:02d} {s["title"]}  汉字 {s["hanzi"]}  {s["kb"]:.1f}KB  故事 {s["story"]:.1f}s')
    for w in r['warns']:
        print('  [提醒] ' + w)
    for e in r['errs']:
        print('  [错误] ' + e)
    if r['errs'] or (a.strict and r['warns']):
        sys.exit(1)


def _cmd_lint(a):
    text = open(a.file, encoding='utf-8').read()
    svgs = re.findall(r'<svg.*?</svg>', text, re.S) if a.file.endswith('.md') else [text]
    forbid = [w for w in (a.forbid or '').split(',') if w]
    ok = True
    for k, s in enumerate(svgs, 1):
        errs, warns = lint(s, forbid)
        print(('✗ ' if errs else '✓ ') + f'{a.file} #{k}  {len(s.encode()) / 1024:.0f}KB')
        for m, lst in (('错误', errs), ('提醒', warns)):
            for e in lst:
                print(f'   [{m}] {e}')
        ok &= not errs
    sys.exit(0 if ok else 1)


SLOT = re.compile(r'<!-- lifeline:start -->.*?<!-- lifeline:end -->|<!-- lifeline -->', re.S)


def embed(svg, md, slot=None):
    """把 SVG 放进 Markdown，返回 (新文章, 放在第几个位置)。

    先填还空着的 <!-- lifeline --> 标记；标记都填满了就更新已有的那张。
    文章里有好几张时，slot 指定第几张，从 1 数。
    """
    block = f'<!-- lifeline:start -->\n\n{svg.strip()}\n\n<!-- lifeline:end -->'
    found = list(SLOT.finditer(md))
    if not found:
        raise ValueError('文章里没有 <!-- lifeline --> 标记：先在想放长图的地方单独起一行写上它')
    if slot is None:
        empty = [i for i, m in enumerate(found) if m.group(0) == '<!-- lifeline -->']
        if not empty and len(found) > 1:
            raise ValueError(f'文章里已经有 {len(found)} 张长图，用 --slot 指定更新第几张')
        slot = (empty[0] if empty else 0) + 1
    if not 1 <= slot <= len(found):
        raise ValueError(f'文章里只有 {len(found)} 个位置，没有第 {slot} 个')
    m = found[slot - 1]
    return md[:m.start()] + block + md[m.end():], slot


def _cmd_embed(a):
    svg, md = open(a.svg, encoding='utf-8').read(), open(a.md, encoding='utf-8').read()
    try:
        out, slot = embed(svg, md, a.slot)
    except ValueError as e:
        sys.exit(str(e))
    open(a.md, 'w', encoding='utf-8').write(out)
    print(f'embedded {a.svg} -> {a.md} 第 {slot} 张  {len(svg.encode()) / 1024:.0f}KB')


def _cmd_page(a):
    names = a.names.split(',') if a.names else [os.path.splitext(os.path.basename(p))[0] for p in a.svg]
    if len(names) != len(a.svg):
        sys.exit(f'--names 写了 {len(names)} 个名字，图有 {len(a.svg)} 张')
    out = PG.page([open(p, encoding='utf-8').read() for p in a.svg], names, PG.page_ids(a.svg), a.title)
    open(a.out, 'w', encoding='utf-8').write(out)
    print(f'written {a.out}  {len(a.svg)} 张图  {len(out.encode()) / 1024:.0f}KB')


def _cmd_icons(a):
    open(a.out, 'w', encoding='utf-8').write(ICONS.gallery(THEMES[a.theme]))
    print('written', a.out, len(ICONS.ICONS), 'icons')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build')
    b.add_argument('spec')
    b.add_argument('-o', '--out')
    b.add_argument('--font', help='用来量字宽的字体文件（默认找思源宋体）')
    b.add_argument('--strict', action='store_true', help='有提醒也算失败')
    b.add_argument('-v', '--verbose', action='store_true', help='逐屏列出字数、体积、故事时长')
    b.set_defaults(fn=_cmd_build)
    p = sub.add_parser('lint')
    p.add_argument('file')
    p.add_argument('--forbid', help='逗号分隔的禁用词')
    p.set_defaults(fn=_cmd_lint)
    g = sub.add_parser('icons')
    g.add_argument('out')
    g.add_argument('--theme', default='terra', choices=sorted(THEMES))
    g.set_defaults(fn=_cmd_icons)
    e = sub.add_parser('embed')
    e.add_argument('svg')
    e.add_argument('md')
    e.add_argument('--slot', type=int, help='文章里有好几张长图时，更新第几张（从 1 数）')
    e.set_defaults(fn=_cmd_embed)
    w = sub.add_parser('page')
    w.add_argument('svg', nargs='+')
    w.add_argument('-o', '--out', required=True)
    w.add_argument('--names', help='标签上的名字，逗号分隔，默认用文件名')
    w.add_argument('--title', help='网页标题')
    w.set_defaults(fn=_cmd_page)
    a = ap.parse_args()
    a.fn(a)


if __name__ == '__main__':
    main()
