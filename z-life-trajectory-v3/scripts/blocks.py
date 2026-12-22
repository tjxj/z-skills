"""站点屏里的内容块。每个块是 blk_xxx(c, top, b) -> 高度，先量高再画，字号都按手机上看得清来定。

年份 27、标题 34、正文 26，最小 18。块之间的间距由 layout() 按剩余空间分配。
"""
import math
import random

from core import *  # noqa: F401,F403
from core import INF  # noqa: F401
from props import bust, cloud, moon, palm, pill, pine, plane, stars, tag, tree, waves  # noqa: F401
from screens import count_seq, digits, life_grid

BLOCKS = {}
PLAIN = {'stop', 'text', 'chips', 'spacer', 'card'}   # 只有字的块，用来判断「连着几屏全是字」


def block(name):
    def deco(fn):
        BLOCKS[name] = fn
        return fn
    return deco


# ---------------------------------------------------------------- 文字类
@block('stop')
def blk_stop(c, top, b):
    """一站：年份 + 标题 + 一两行说明。side = {num, unit, label} 在右边放一个大数字，icon 在右边放小图标。"""
    x, y, right = TX, top, RX
    side = b.get('side')
    if side:
        uw = c.tw(side.get('unit', ''), 26, 900) + (6 if side.get('unit') else 0)
        size = side.get('size', 66)
        nw = c.tw(side['num'], size, 900, -1)
        sw = max(nw + uw, c.tw(side.get('label', ''), 23, 700))
        right = RX - sw - 26
    elif b.get('icon'):
        sc = b.get('icon_scale', 0.92)
        right = RX - 160 * sc - 14
    if b.get('year'):
        c.add(c.text(x, y + 23, b['year'], 27, c.pt, 800, ls=0.5, limit=right))
        y += 33
    for s in c.lines_of(b.get('title'), 34, 900, right - x):
        c.add(c.text(x, y + 34, s, 34, c.fg, 900, limit=right + 4))
        y += 45
    y += 1
    for it in b.get('lines', []):
        s, col, wt = c.styled(it)
        for ln in c.wrap(s, 26, wt, right - x):
            c.add(c.text(x, y + 27, ln, 26, col, wt, limit=right + 4))
            y += 37
    h = y - top
    if side:
        cy = top + h / 2 + (0 if side.get('label') else 18)
        c.add(c.text(RX - uw, cy + 10, side['num'], size, c.acc, 900, anchor='end', ls=-1))
        if side.get('unit'):
            c.add(c.text(RX, cy + 9, side['unit'], 26, c.acc, 900, anchor='end'))
        if side.get('label'):
            c.add(c.text(RX, cy + 44, side['label'], 23, c.muted, 700, anchor='end'))
        h = max(h, 104)
    elif b.get('icon'):
        c.icon(b['icon'], RX - 80 * sc, top + max(h, 124 * sc) / 2, sc)
        h = max(h, 124 * sc)
    if b.get('kind') != 'none':
        c.marker(SPINE, top + (14 if b.get('year') else 23), b.get('kind', 'stop'))
    return h


@block('text')
def blk_text(c, top, b):
    size = b.get('size', 27)
    y = top
    for it in ([b['text']] if 'text' in b else b.get('lines', [])):
        s, col, wt = c.styled(it)
        for ln in c.wrap(s, size, wt, RX - TX):
            x, an = (RX, 'end') if b.get('align') == 'end' else (((TX + RX) / 2, 'middle') if b.get('align') == 'middle' else (TX, None))
            c.add(c.text(x, y + size, ln, size, col, wt, anchor=an))
            y += size * 1.45
    return y - top


@block('chips')
def blk_chips(c, top, b):
    """一排小标签，放不下自动换行。"""
    x, y = TX, top
    for i, s in enumerate(b['items']):
        w = c.tw(s, 25, 800) + 32
        if x + w > RX and x > TX:
            x, y = TX, y + 54
        c.add(rect(x, y, w, 42, c.card_fill, 21, stroke=c.pc if not c.dark else c.card_stroke, sw=2.5))
        c.add(c.text(x + w / 2, y + 30, s, 25, c.fg, 800, anchor='middle'))
        x += w + 14
    return y + 42 - top


@block('card')
def blk_card(c, top, b):
    """白底卡片：标题 + 说明 + 右边一个会动的小图标。"""
    pad = 26
    x0, right = TX + pad, RX - pad
    sc = b.get('icon_scale', 0.95)
    if b.get('icon'):
        right = RX - 160 * sc - 18
    tl = c.lines_of(b.get('title'), 32, 900, right - x0)
    ls = []
    for it in b.get('lines', []):
        s, col, wt = c.styled(it)
        ls += [(ln, col, wt) for ln in c.wrap(s, 25, wt, right - x0)]
    h = pad + (32 if b.get('kicker') else 0) + 43 * len(tl) + (4 if ls else 0) + 36 * len(ls) + pad - 8
    h = max(h, 124 * sc + 24 if b.get('icon') else 0)
    c.card(TX, top, RX - TX, h)
    c.stub(top + h / 2)
    y = top + (h - (32 if b.get('kicker') else 0) - 43 * len(tl) - (4 if ls else 0) - 36 * len(ls)) / 2
    if b.get('kicker'):
        c.add(c.text(x0, y + 22, b['kicker'], 24, c.pt, 800))
        y += 32
    for s in tl:
        c.add(c.text(x0, y + 32, s, 32, c.fg, 900, limit=right + 6))
        y += 43
    y += 4
    for s, col, wt in ls:
        c.add(c.text(x0, y + 25, s, 25, col, wt, limit=right + 6))
        y += 36
    if b.get('icon'):
        c.icon(b['icon'], RX - 80 * sc - 12, top + h / 2, sc)
    return h


@block('quote')
def blk_quote(c, top, b):
    """站点屏里的小段引语。"""
    size = b.get('size', 34)
    ls = c.lines_of(b['text'], size, 900, RX - TX - 86)
    h = 30 + size * 1.42 * len(ls) + (38 if b.get('by') else 0) + 20
    c.add(rect(TX, top, RX - TX, h, c.T['ACCENT_P'] if not c.dark else c.T['DCARD'], 16), rect(TX, top + 18, 7, h - 36, c.acc, 3))
    c.add(c.text(TX + 24, top + 84, '“', 96, c.acc, 900, opacity=0.5))
    y = top + 26
    for s in ls:
        c.add(c.text(TX + 72, y + size, s, size, c.fg, 900))
        y += size * 1.42
    if b.get('by'):
        c.add(c.text(RX - 24, y + 28, b['by'], 24, c.muted, 700, anchor='end'))
    return h


# ---------------------------------------------------------------- 数字类
@block('flap')
def blk_flap(c, top, b):
    """车站翻牌：大数字一路翻到目标值。value 是整数，from 是起点，prefix/unit 是单位，label 在上，sub 在下。"""
    v, frm = int(b['value']), int(b.get('from', 0))
    tl = c.timeline(b.get('dur', 9))
    y = top
    if b.get('label'):
        c.add(c.text(TX, y + 28, b['label'], 29, c.fg, 800))
        y += 48
    s = f'{v:,}'
    size = b.get('size', 104)
    pre, unit = b.get('prefix', ''), b.get('unit', '')

    def layout(sz):
        tw_, gap, comma = sz * 0.74, sz * 0.07, sz * 0.3
        w = sum(comma if ch == ',' else tw_ + gap for ch in s) - gap
        w += (c.tw(pre, sz * 0.7, 900) + 10) if pre else 0
        w += (c.tw(unit, sz * 0.42, 900) + 14) if unit else 0
        return w, tw_, gap, comma
    while layout(size)[0] > RX - TX and size > 40:
        size -= 1
    w, tw_, gap, comma = layout(size)
    h = size * 1.24
    x = TX
    tile, edge = ('#0A0E16', '#3A4252') if c.dark else (c.T['INK'], c.T['INK'])
    if pre:
        c.add(c.text(x, y + h * 0.76, pre, size * 0.7, c.acc, 900))
        x += c.tw(pre, size * 0.7, 900) + 10
    centers = []
    for ch in s:
        if ch == ',':
            c.add(c.text(x - gap * 0.4, y + h * 0.86, ',', size * 0.82, c.fg, 900))
            x += comma
            continue
        c.add(rect(x, y, tw_, h, tile, 9, stroke=edge, sw=2))
        centers.append(x + tw_ / 2)
        x += tw_ + gap
    seq = count_seq(frm, v, 0.5, b.get('until', 3.6), b.get('steps', 22))
    c.add(digits(c, tl, 0, y + h * 0.5 + size * 0.36, size, '#FFD98A', seq, centers=centers[::-1]))
    line = ''.join(f'M{n(cx - tw_ / 2)},{n(y + h / 2)} h{n(tw_)} ' for cx in centers)
    c.add(path(line.strip(), tile, 3.5), path(''.join(f'M{n(cx - tw_ / 2 - 1)},{n(y + h / 2 - 6)} v12 M{n(cx + tw_ / 2 + 1)},{n(y + h / 2 - 6)} v12 ' for cx in centers).strip(), c.faint, 3))
    if unit:
        c.add(c.text(x - gap + 14, y + h * 0.8, unit, size * 0.42, c.fg, 900, limit=RX + 8))
    c.story(b.get('until', 3.6) + 1.2)
    y += h
    if b.get('sub'):
        for ln in c.wrap_lines(b['sub'], 26, 500, RX - TX):
            c.add(c.text(TX, y + 38, ln, 26, c.muted, 500))
            y += 37
        y += 8
    return y - top


@block('bigstat')
def blk_bigstat(c, top, b):
    """一两个大数字并排：items = [{num, unit, label}]。"""
    its = b['items']
    cw = (RX - TX) / len(its)
    size = b.get('size', 92 if len(its) < 3 else 64)
    for i, it in enumerate(its):
        x = TX + cw * i
        uw = c.tw(it.get('unit', ''), 30, 900) + 8 if it.get('unit') else 0
        sz = c.fit(it['num'], size, 900, cw - uw - 14, lo=36, ls=-2)
        col = c.acc if i == b.get('focus', len(its) - 1) else c.fg
        c.add(c.text(x, top + size * 0.86, it['num'], sz, col, 900, ls=-2))
        if uw:
            c.add(c.text(x + c.tw(it['num'], sz, 900, -2) + 8, top + size * 0.86 - 2, it['unit'], 30, col, 900))
        for j, ln in enumerate(c.wrap(it.get('label', ''), 25, 600, cw - 16)):
            c.add(c.text(x, top + size * 0.86 + 42 + 34 * j, ln, 25, c.muted, 600))
    rows = max(len(c.wrap(it.get('label', ''), 25, 600, cw - 16)) for it in its)
    return size * 0.86 + 20 + 34 * rows


@block('calendar')
def blk_calendar(c, top, b):
    """撕日历：total 天，一天一天划掉。last 写最后一格发生的事。start 给起始日期时格子里写日期。"""
    total, cols = b['total'], b.get('cols', 10)
    gap = 10
    cw = (RX - TX - gap * (cols - 1)) / cols
    ch = b.get('cell_h', min(cw, 58))
    tl = c.timeline(b.get('dur', 9))
    y = top
    if b.get('label'):
        c.add(c.text(TX, y + 28, b['label'], 28, c.fg, 800))
        y += 48
    t0, t1 = 0.6, b.get('until', 4.4)
    names = b.get('names') or [str(i + 1) for i in range(total)]
    red = b.get('color') or (c.T['DACCENT'] if c.dark else c.T['ACCENT'])
    for i in range(total):
        r, k = divmod(i, cols)
        x, yy = TX + (cw + gap) * k, y + (ch + gap) * r
        last = i == total - 1 and b.get('last')
        t = t0 + (t1 - t0) * i / max(1, total - 1)
        size = c.fit(names[i], b.get('size', 26), 800, cw - 8, lo=18)
        if last:
            c.add(rect(x, yy, cw, ch, c.card_fill, 8, stroke=red, sw=2.5))
            c.add(rect(x, yy, cw, ch, red, 8, tl.anim('opacity', [(0, 0), (t, 0), (t + 0.15, 1), (tl.end - 0.4, 1), (tl.end - 0.1, 0)])))
            tx = c.text(x + cw / 2, yy + ch / 2 + size * 0.36, names[i], size, '#FFFFFF', 900, anchor='middle')
            c.add(put(tx, tl.anim('fill', [(0, c.muted), (t, c.muted), (t + 0.1, '#FFFFFF'), (tl.end - 0.4, '#FFFFFF'), (tl.end - 0.1, c.muted)])))
        else:
            c.add(rect(x, yy, cw, ch, c.card_fill, 8, stroke=c.card_stroke, sw=2))
            c.add(c.text(x + cw / 2, yy + ch / 2 + size * 0.36, names[i], size, c.muted, 800, anchor='middle'))
            m = 9
            d = f'M{n(x + m)},{n(yy + m)} L{n(x + cw - m)},{n(yy + ch - m)}'
            ln = math.hypot(cw - 2 * m, ch - 2 * m)
            c.add(path(d, red, 5, cap='round', dash=f'{ln:.0f} {ln + 9:.0f}', op=0.92,
                       inner=tl.anim('stroke-dashoffset', [(0, round(ln + 6)), (t, round(ln + 6)), (t + 0.16, 0), (tl.end - 0.4, 0), (tl.end - 0.1, round(ln + 6))])))
    rows = math.ceil(total / cols)
    c.story(t1 + 1.2)
    return y + rows * (ch + gap) - gap - top


@block('months')
def blk_months(c, top, b):
    """人生格子：一格一个月，把 from—to 这段点亮。"""
    tl = c.timeline(b.get('dur', 9))
    y = top
    if b.get('label'):
        c.add(c.text(TX, y + 27, b['label'], 28, c.fg, 800))
        y += 44
    h, total, lit = life_grid(c, tl, TX, y, RX - TX, b['from'], b['to'], (c.faint, 0.55), (b.get('color', c.acc), 1), (c.faint, 0.22), cols=b.get('cols', 48))
    y += h
    if b.get('note'):
        c.add(c.text(TX, y + 34, b['note'].replace('{n}', str(lit)).replace('{total}', str(total)), 25, c.muted, 600))
        y += 40
    return y - top


@block('dots')
def blk_dots(c, top, b):
    """幸存者点阵：total 个里只剩 keep 个。"""
    total, keep, cols = b['total'], b['keep'], b.get('cols', 14)
    tl = c.timeline(b.get('dur', 9))
    pitch = (RX - TX) / cols
    r = pitch * 0.3
    y = top
    if b.get('label'):
        c.add(c.text(TX, y + 28, b['label'], 28, c.fg, 800))
        y += 46
    rnd = random.Random(b.get('seed', 5))
    pick = b.get('keep_at') or sorted(rnd.sample(range(total), keep))
    rest = [i for i in range(total) if i not in pick]
    rnd.shuffle(rest)

    def at(i):
        rr, k = divmod(i, cols)
        return TX + pitch * (k + 0.5), y + pitch * (rr + 0.5)
    sq = b.get('shape') == 'chip'
    waves_n = 9
    ghost = ''.join((f'M{n(at(i)[0] - r)},{n(at(i)[1])} h{n(2 * r)} ' if sq else f'M{n(at(i)[0])},{n(at(i)[1])} h0.1 ') for i in rest)
    c.add(path(ghost.strip(), c.faint, 2 * r, cap=None if sq else 'round', op=0.22))
    for w in range(waves_n):
        g = rest[w::waves_n]
        d = ''.join((f'M{n(at(i)[0] - r)},{n(at(i)[1])} h{n(2 * r)} ' if sq else f'M{n(at(i)[0])},{n(at(i)[1])} h0.1 ') for i in g)
        t = 0.8 + 0.34 * w
        c.add(path(d.strip(), c.muted, 2 * r, cap=None if sq else 'round', op=0,
                   inner=tl.anim('opacity', [(0, 1), (t, 1), (t + 0.3, 0), (tl.end - 0.3, 0), (tl.end, 1)])))
    names = b.get('names', [])
    for j, i in enumerate(pick):
        x, yy = at(i)
        c.add(c.pulse(x, yy, c.acc, r, r * 2.4, 2.0, j * 0.4), rect(x - r, yy - r, 2 * r, 2 * r, c.acc, 5 if sq else r))
        if j < len(names):
            c.add(tl.show(4.2, tag(c, x, yy + r + 26, names[j], c.acc, anchor='middle'), 0.3))
    c.story(5.2)
    return y + pitch * math.ceil(total / cols) - top


# ---------------------------------------------------------------- 图表类
@block('bars')
def blk_bars(c, top, b):
    """竖柱：items = [{label, value, text, note, color}]，从地面长上去。"""
    its = b['items']
    tl = c.timeline(b.get('dur', 9))
    y = top
    if b.get('title'):
        c.add(c.text(TX, y + 28, b['title'], 28, c.fg, 800))
        y += 44
    if b.get('sub'):
        c.add(c.text(TX, y + 24, b['sub'], 24, c.muted, 600))
        y += 34
    H = b.get('height', 300)
    base = y + 34 + H
    cw = (RX - TX) / len(its)
    bw = min(cw * 0.62, 92)
    mx = max(it['value'] for it in its) or 1
    for i, it in enumerate(its):
        x = TX + cw * (i + 0.5)
        h = max(4, H * it['value'] / mx)
        col = it.get('color') or (c.acc if i == len(its) - 1 else (c.pc if not c.dark else c.T['ACCENT_L']))
        t = 0.5 + 0.55 * i
        c.add(rect(x - bw / 2, base - H, bw, H, c.card_fill if c.dark else c.T['CARD2'], 6))
        c.add(path(f'M{n(x)},{n(base)} V{n(base - h)}', col, bw, dash=f'{h:.1f} {h + 4:.1f}', inner=tl.grow(t, t + 0.6, h, OUT)))
        c.add(tl.show(t + 0.4, c.text(x, base - h - 12, it['text'], c.fit(it['text'], 27, 900, cw - 4, lo=20), c.fg, 900, anchor='middle'), 0.2))
        c.add(c.text(x, base + 32, it['label'], 24, c.muted, 700, anchor='middle'))
        if it.get('note'):
            c.add(tl.show(t + 0.5, c.text(x, base + 62, it['note'], 22, c.acc, 800, anchor='middle'), 0.2))
    c.add(path(f'M{TX},{n(base)} H{RX}', c.fg, 3.5, cap='round'))
    c.story(0.5 + 0.55 * len(its) + 1.4)
    return base + (72 if any(it.get('note') for it in its) else 40 if any(it.get('label') for it in its) else 10) - top


@block('hbars')
def blk_hbars(c, top, b):
    """横条对比：items = [{label, value, text, color}]。"""
    its = b['items']
    tl = c.timeline(b.get('dur', 8))
    y = top
    if b.get('title'):
        c.add(c.text(TX, y + 28, b['title'], 28, c.fg, 800))
        y += 46
    mx = b.get('max') or max(it['value'] for it in its) or 1
    bh = b.get('bar', 46)
    tws = max(c.tw(it['text'], 34, 900) for it in its) + 16
    W1 = RX - TX - tws
    for i, it in enumerate(its):
        c.add(c.text(TX, y + 25, it['label'], 26, c.fg, 800))
        ln = max(6, W1 * it['value'] / mx)
        t = 0.4 + 0.7 * i
        col = it.get('color') or (c.acc if i == b.get('focus', 0) else c.faint)
        yy = y + 38 + bh / 2
        c.add(rect(TX, y + 38, W1, bh, c.card_fill if c.dark else c.T['CARD2'], 8))
        c.add(path(f'M{TX},{n(yy)} h{n(ln)}', col, bh, dash=f'{ln:.1f} {ln + 4:.1f}', inner=tl.grow(t, t + 0.9, ln, OUT)))
        c.add(tl.show(t + 0.7, c.text(TX + ln + 14, yy + 12, it['text'], 34, col if it.get('color') or i == b.get('focus', 0) else c.fg, 900, limit=RX + 6), 0.25))
        y += 38 + bh + 24
    c.story(0.4 + 0.7 * len(its) + 1.4)
    return y - 24 - top


@block('magnitude')
def blk_magnitude(c, top, b):
    """数量级阶梯：横轴每一格是 10 倍，items = [{label, value, text}] 一行行往右爬。"""
    its = b['items']
    tl = c.timeline(b.get('dur', 10))
    y = top
    if b.get('title'):
        c.add(c.text(TX, y + 28, b['title'], 28, c.fg, 800))
        y += 44
    if min(it['value'] for it in its) <= 0:
        raise ValueError('magnitude 每格 10 倍，value 都要大于 0')
    lo = math.floor(math.log10(b.get('min', min(it['value'] for it in its))))
    hi = math.ceil(math.log10(b.get('max', max(it['value'] for it in its))) + 0.001)
    lw = max(c.tw(it['label'], 25, 800) for it in its) + 18
    x0, x1 = TX + lw, RX
    step = (x1 - x0) / (hi - lo)
    rh = b.get('row', 62)
    H = rh * len(its)
    c.add(path(''.join(f'M{n(x0 + step * i)},{n(y)} V{n(y + H)} ' for i in range(hi - lo + 1)).strip(), c.card_stroke, 2, dash='3 6'))
    prev = None
    for i, it in enumerate(its):
        yy = y + rh * (i + 0.5)
        ln = (math.log10(it['value']) - lo) * step
        t = 0.5 + 0.7 * i
        col = it.get('color') or (c.acc if i == len(its) - 1 else c.pc if not c.dark else c.T['ACCENT_L'])
        c.add(c.text(TX, yy + 9, it['label'], 25, c.fg, 800))
        c.add(path(f'M{n(x0)},{n(yy)} h{n(ln)}', col, 20, dash=f'{ln:.1f} {ln + 4:.1f}', inner=tl.grow(t, t + 0.6, ln, OUT)))
        tw_ = c.tw(it['text'], 27, 900)
        inside = x0 + ln + 12 + tw_ > RX
        tx = x0 + ln - 6 if inside else x0 + ln + 12
        ty = yy - 18 if inside else yy + 10
        c.add(tl.show(t + 0.45, c.text(tx, ty, it['text'], 27, c.fg, 900, anchor='end' if inside else None, limit=RX + 6), 0.2))
        prev = ln
    c.story(0.5 + 0.7 * len(its) + 1.4)
    y += H
    c.add(c.text(RX, y + 30, b.get('note', '每往右一格，是 10 倍'), 23, c.muted, 600, anchor='end'))
    return y + 36 - top


@block('curve')
def blk_curve(c, top, b):
    """折线走势：points = [[x, y]…]，marks = [{i, text, dy}] 标在第 i 个点上，圆点沿线走一遍。"""
    H = b.get('height', 300)
    tl = c.timeline(b.get('dur', 10))
    y = top
    if b.get('title'):
        c.add(c.text(TX, y + 28, b['title'], 28, c.fg, 800))
        y += 46
    ps = b['points']
    xs, ys = [p[0] for p in ps], [p[1] for p in ps]
    f = (lambda v: math.log10(v)) if b.get('log') else (lambda v: v)
    if b.get('log') and min(ys) <= 0:
        raise ValueError('curve 用 log 时，数值都要大于 0')
    lo, hi = f(b.get('min', min(ys))), f(b.get('max', max(ys)))
    if hi == lo:                                   # 数值没变过：画成居中的一条横线
        lo, hi = lo - 0.5, hi + 0.5
    X = lambda v: TX + 24 + (RX - TX - 48) * (v - min(xs)) / ((max(xs) - min(xs)) or 1)  # noqa: E731
    Yv = lambda v: y + H - 24 - (H - 60) * (f(v) - lo) / (hi - lo)  # noqa: E731
    c.add(rect(TX, y, RX - TX, H, c.card_fill, 16, stroke=c.card_stroke, sw=2))
    pts = [(X(a), Yv(v)) for a, v in ps]
    d = 'M' + ' L'.join(f'{n(a)},{n(v)}' for a, v in pts)
    tr = Track(d)
    ln = tr.total
    t0, t1 = 0.6, b.get('until', 5.0)
    c.add(path(d, c.acc, 6, cap='round', join='round', dash=f'{ln:.0f} {ln + 9:.0f}', inner=tl.grow(t0, t1, ln, (0, 0, 1, 1))))
    for m in b.get('marks', []):
        a, v = pts[m['i']]
        t = t0 + (t1 - t0) * tr.cum[m['i']] / ln
        w = c.tw(m['text'], 24, 800)
        lx = min(max(a, TX + 16 + w / 2), RX - 16 - w / 2)
        c.add(tl.show(t, circ(a, v, 9, c.bg, stroke=c.fg, sw=4) + c.text(lx, v + m.get('dy', -22), m['text'], 24, m.get('color', c.fg), 800, anchor='middle'), 0.2))
    c.add(tl.ride(tr, [(0, 0.0), (t0, 0.0), (t1, ln)], pts[-1], circ(0, 0, 10, c.acc, stroke='#FFFFFF', sw=4), turn=False))
    c.story(t1 + 1.2)
    return y + H - top


# ---------------------------------------------------------------- 画面类
@block('people')
def blk_people(c, top, b):
    """几个人并排坐在窗后：items = [{name, role, look, …}]，look 见 props.LOOKS，也可以直接写颜色。"""
    its = b['items']
    H = b.get('height', 236)
    c.add(rect(TX, top, RX - TX, H, b.get('bg', c.T['WATER'] if not c.dark else c.T['DCARD']), 18))
    cw = (RX - TX) / len(its)
    y = top + H - 48
    for i, it in enumerate(its):
        x = TX + cw * (i + 0.5)
        over = {k: v for k, v in it.items() if k in ('cloth', 'cloth_d', 'skin', 'skin_d', 'hair', 'style', 'collar', 'glasses')}
        c.add(bust(x, y, it.get('look', 'east'), dur=3.6 + 0.7 * i, s=(H - 70) / 160, **over))
    c.add(path(f'M{TX},{n(y)} H{RX} V{n(top + H - 18)} q0,18 -18,18 H{TX + 18} q-18,0 -18,-18 Z', fill=c.T['INK'] if not c.dark else '#0E131D'))
    for i, it in enumerate(its):
        x = TX + cw * (i + 0.5)
        c.add(c.text(x, y + 33, it['name'], c.fit(it['name'], 25, 800, cw - 10), '#FFFFFF', 800, anchor='middle'))
    return H


@block('voyage')
def blk_voyage(c, top, b):
    """跨海航线：from/to = {name, sub, prop}，prop 可选 palm、pine、tree、city，飞机或船沿弧线过去。"""
    H = b.get('height', 380)
    w = RX - TX
    tl = c.timeline(b.get('dur', 9))
    night = b.get('night', False)
    sky, far, mid, near = ('#22304A', '#2E4364', '#294A66', '#1F3B55') if night else ('#DDEBE6', '#A9CDC6', '#6FA8A3', '#3F7F7C')
    a = [rect(0, 0, w, H, sky, 18)]
    if night:
        a += [moon(w - 88, 66, 26), stars([(60, 44), (150, 28), (250, 60), (340, 30), (420, 74), (200, 96), (92, 110)])]
    else:
        a += [circ(w - 96, 74, 32, '#F2C46B'), circ(w - 96, 74, 46, '#F2C46B', op=0.25), cloud(150, 70, 0.9), cloud(392, 126, 0.7, op=0.85)]
    sea = H - 150
    a.append(rect(0, sea, w, 60, far))
    a.append(waves(0, w, sea + 26, 60, mid, 5.2, 6))
    land = '#E3CFA0' if not night else '#3A4A44'
    for side, p in (('l', b['from']), ('r', b['to'])):
        x = 100 if side == 'l' else w - 100
        a.append(path(f'M{n(x - 92)},{n(sea + 62)} Q{n(x - 60)},{n(sea + 4)} {n(x)},{n(sea)} Q{n(x + 60)},{n(sea + 4)} {n(x + 92)},{n(sea + 62)} Z', fill=land))
        if p.get('mountain'):
            a.append(path(f'M{n(x - 96)},{n(sea + 8)} L{n(x - 14)},{n(sea - 118)} L{n(x + 78)},{n(sea + 8)} Z', fill='#7C93A6') + path(f'M{n(x - 14)},{n(sea - 118)} L{n(x + 13)},{n(sea - 79)} l-12,10 l-12,-9 l-13,12 l-13,-8 Z', fill='#FFFFFF'))
        pr = p.get('prop', 'tree')
        fn = {'palm': palm, 'pine': pine, 'tree': tree}.get(pr, tree)
        a.append(fn(x - 26, sea + 16, 0.95) + fn(x + 24, sea + 12, 0.72))
    a.append(waves(0, w, sea + 56, 94, near, 3.8, 6, 52, r=18, begin=0.6))
    # 飞线
    x0, x1, yy = 118, w - 116, sea - 46
    d = f'M{x0},{n(yy)} Q{n(w / 2)},{n(yy - b.get("arc", 190))} {x1},{n(yy)}'
    tr = Track(d)
    a.append(path(d, '#FFFFFF' if night else c.T['INK'], 4, cap='round', dash='0.1 13', op=0.75))
    ship = b.get('vehicle') == 'ship'
    t1 = b.get('until', 4.6)
    body = plane(0.95, '#FFFFFF', c.T['INK'])
    if ship:
        d2 = f'M{x0},{n(sea + 60)} H{x1}'
        tr = Track(d2)
        body = path('M-46,0 H46 L34,24 H-34 Z', c.T['INK'], 3, fill='#FFFFFF') + rect(-24, -20, 44, 20, c.acc, 3) + rect(-6, -40, 14, 20, c.T['INK'], 2)
    a.append(tl.ride(tr, [(0, 0.0), (0.6, 0.0), (t1, tr.total * (0.97 if not ship else 1), EASE)], tr.at(tr.total * (0.97 if not ship else 1))[:2], body, turn=not ship))
    for side, p in (('l', b['from']), ('r', b['to'])):
        x, an = (22, None) if side == 'l' else (w - 22, 'end')
        a.append(c.label(x, H - 48, p['name'], 32, '#FFFFFF', 900, anchor=an))
        a.append(c.label(x, H - 18, p.get('sub', ''), 23, '#E8F2EF', 600, anchor=an))
    if b.get('note'):
        a.append(tl.show(t1 - 0.4, pill(c, w / 2, H - 40, b['note'], c.acc, 24), 0.3))
    c.add(group(''.join(a) + rect(1, 1, w - 2, H - 2, 'none', 18, stroke=c.fg if not c.dark else c.card_stroke, sw=3), TX, top))
    c.story(t1 + 1.0)
    return H


@block('icons')
def blk_icons(c, top, b):
    """一排会动的小图标，下面配字。"""
    its = b['items']
    cw = (RX - TX) / len(its)
    sc = b.get('scale', min(1.05, cw / 168))
    for i, it in enumerate(its):
        x = TX + cw * (i + 0.5)
        c.icon(it['icon'], x, top + 66 * sc, sc)
        c.add(c.text(x, top + 132 * sc + 30, it['label'], c.fit(it['label'], 25, 800, cw - 8), c.fg, 800, anchor='middle'))
    return 132 * sc + 38


@block('raw')
def blk_raw(c, top, b):
    c.add(group(b['svg'], b.get('x', TX), top))
    return b['h']


@block('spacer')
def blk_spacer(c, top, b):
    return b.get('h', 20)


# ---------------------------------------------------------------- 排版
def run(c, reg, b, top, dry):
    fn = reg.get(b['type'])
    if not fn:
        raise SystemExit(f'没有这种块：{b["type"]}（可用：{"、".join(sorted(reg))}）')
    keep, kept, c.measuring = len(c.buf), len(c.over), dry
    st = c.story_end
    h = fn(c, top, b) or 0
    c.measuring = False
    if dry:
        del c.buf[keep:], c.over[kept:]
        c.story_end = st
    return h


def layout(c, reg, blocks, y0, y1):
    """把块从 y0 排到 y1：先放最小间距，剩下的空间平均分进去。"""
    if not blocks:
        return 0
    hs = [run(c, reg, b, y0, True) for b in blocks]
    gaps = [b.get('gap', 26) for b in blocks[1:]]
    used, room = sum(hs) + sum(gaps), y1 - y0
    free = room - used
    if free < -1:
        c.warn(f'CROWDED 内容超出 {-free:.0f}px，删一两行或者拆成两屏')
    fill = sum(hs) / room
    if fill < 0.7:
        c.warn(f'SPARSE 只占了 {fill * 100:.0f}% 的高度，加一张图或者把图块调高')
    flex = [i for i, b in enumerate(blocks[1:]) if not b.get('stick')]
    add = min(30, max(0, free) / (len(flex) + 1.2)) if flex else 0
    y = y0 + max(0, free - add * len(flex)) * 0.42
    for i, b in enumerate(blocks):
        run(c, reg, b, y, False)
        y += hs[i]
        if i < len(gaps):
            y += gaps[i] + (add if i in flex else 0)
    return fill
