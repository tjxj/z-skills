"""五种屏：封面、章节开篇、站点屏、引语屏、终点屏，以及它们共用的站牌、报站屏、列车、滚动数字。"""
import math
import random
import re

from core import *  # noqa: F401,F403
from core import _bez  # noqa: F401


# ---------------------------------------------------------------- 滚动数字
def digits(c, tl, xr, y, size, color, seq, weight=900, ls=0.0, limit=None, extra='', centers=None):
    """右对齐在 xr 的跳动整数。seq = [(秒, 整数)…]，按位拆开，每一位只有 0—9 十个字，数再多体积也不涨。
    centers 给出每一位的中心 x（从个位数起），翻牌用。"""
    dw = c.tw('0', size, weight) + ls
    out = []
    for p in range(max(len(str(v)) for _, v in seq)):
        runs = []
        for t, v in seq:
            s = str(v)
            ch = s[-1 - p] if p < len(s) else ''
            if runs and runs[-1][0] == ch:
                continue
            if runs:
                runs[-1][2] = t
            runs.append([ch, t, None])
        for d in sorted({r[0] for r in runs} - {''}):
            on = [r for r in runs if r[0] == d]
            last = on[-1][2] is None
            pts = [(0, 0)] if on[0][1] > 0 else []
            for r in on:
                pts.append((r[1], 1))
                if r[2] is not None:
                    pts.append((r[2], 0))
            t = c.text(centers[p] if centers else xr - dw * p, y, d, size, color, weight, anchor='middle' if centers else 'end', opacity=None if last else 0,
                       limit=limit or 9999, left=-9999, extra=extra)
            out.append(put(t, tl.anim('opacity', pts, 'discrete')) if len(runs) > 1 else t)
    return ''.join(out)


def count_seq(a, b, t0, t1, steps=24, ease=OUT):
    """从 a 数到 b 的 (秒, 整数) 序列，越到后面越慢。"""
    out = []
    for i in range(steps + 1):
        v = round(a + (b - a) * bez_prog(i / steps, ease))
        if not out or out[-1][1] != v:
            out.append((t0 + (t1 - t0) * i / steps, v))
    out[0] = (0, out[0][1])
    return out


# ---------------------------------------------------------------- 线路、站牌、报站
def spine(c, y1, y2, color, w=10, x=SPINE, flow=True, cap='butt', flow_color=None):
    c.add(path(f'M{n(x)},{n(y1)} V{n(y2)}', color, w, cap=cap))
    if flow:
        c.add(path(f'M{n(x)},{n(y1)} V{n(y2)}', flow_color or c.T['FLOW'], float(w) * 0.34, cap='round', dash='22 218',
                   inner=loop('stroke-dashoffset', '0;-240', 2.2)))


def bullseye(c, x, y, color, code, no='', r=31, stroke=9):
    """站号圆牌：线色环，上面线路代号，下面站号。"""
    c.add(circ(x, y, r, '#FFFFFF', stroke=color, sw=stroke))
    if no:
        c.add(c.text(x, y - 4, code, 18 if len(code) > 1 else 22, c.T['INK'], 900, anchor='middle'))
        c.add(c.text(x, y + 19, no, 25, c.T['INK'], 900, anchor='middle'))
    else:
        s = c.fit(code, r * 1.1, 900, r * 1.45)
        c.add(c.text(x, y + s * 0.36, code, s, c.T['INK'], 900, anchor='middle'))


def board(c, y0, scr):
    """站牌屏头：站号圆牌 + 年份 + 站名 + 年龄，底边一条全程进度线。"""
    T, line = c.T, c.line
    y, h = y0 + 34, 172
    c.add(rect(PX0 + 6, y + 7, PX1 - PX0, h, T['DSHADE'] if c.dark else T['RULE2'], 16))
    c.add(rect(PX0, y, PX1 - PX0, h, '#FFFFFF', 16, stroke=T['INK'], sw=3))
    by, bh, x0, x1 = y + h - 34, 13, PX0 + 1.5, PX1 - 1.5
    span = line['end'] - line['born']

    def px(at):
        return x0 + (x1 - x0) * (at - line['born']) / span
    c.add(rect(x0, by, x1 - x0, bh, T['TRACK']))
    for p in line['phases']:
        a, b = px(p['from']), px(min(p['to'], scr['at']))
        if b > a + 0.5:
            c.add(rect(a, by, b - a, bh, p['color']))
    mx = max(x0 + 24, min(px(scr['at']), x1 - 24))
    if line.get('marker') == 'ball':
        br = 9 + 12 * (scr['at'] - line['born']) / span
        c.add(circ(mx, by + bh / 2, br, '#FFFFFF', stroke=T['INK'], sw=3.5))
        c.add(circ(mx, by + bh / 2, br * 0.45, c.pc, loop('opacity', '1;0.25;1', 1.6)))
    else:
        c.add(rect(mx - 14, by + bh / 2 - 14, 28, 28, '#FFFFFF', 5, stroke=T['INK'], sw=3.5))
        c.add(rect(mx - 6, by + bh / 2 - 6, 12, 12, c.pc, 2, loop('opacity', '1;0.2;1', 1.6)))
    bullseye(c, SPINE, y + 66, c.pc, c.ph.get('code', ''), scr['_no'])
    era_col = c.ph.get('text', c.pc)
    c.add(c.text(130, y + 48, scr.get('era', ''), 27, era_col, 800, limit=575, ls=0.5))
    aw = c.tw('岁', 26, 700)
    age = scr.get('age', years_between(line['born'], scr['at']))
    c.add(c.text(PX1 - 24, y + 51, '岁', 26, T['INK'], 700, anchor='end', limit=PX1))
    c.add(c.text(PX1 - 24 - aw - 5, y + 52, age, 46, T['INK'], 900, anchor='end', limit=PX1))
    ts = c.fit(scr['title'], 52, 900, PX1 - 22 - 130, lo=38)
    c.add(c.text(129, y + 112, scr['title'], ts, T['INK'], 900, limit=PX1 - 14))


LED_BG, LED_ON = '#16110C', '#FFC457'


def led(c, y, name, label='下一站', x=TX, w=RX - TX, h=56, arrows=True):
    """报站屏：黑底上铺满没点亮的灯珠，字是点亮的琥珀色，箭头轮流闪。"""
    c.add(rect(x, y, w, h, LED_BG, 10, stroke='#4A3F31', sw=3))
    rows = ''.join(f'M{n(x + 10)},{n(y + 8 + 5 * i)}H{n(x + w - 8)}' for i in range(9))
    c.add(path(rows, '#4B3A22', 2.2, cap='round', dash='0 5'))
    lx = x + 22
    lw = c.tw(label, 24, 900) + 20 if label else 0
    end = x + w - (74 if arrows else 16)
    ns = c.fit(name, 29, 900, end - lx - lw, lo=22)

    def lit(tx, s, size, fill):
        halo = c.text(tx, y + 38, s, size, LED_BG, 900, limit=end + 4, extra=f' stroke="{LED_BG}" stroke-width="9" stroke-linejoin="round"')
        return halo + c.text(tx, y + 38, s, size, fill, 900, limit=end + 4)
    if label:
        c.add(lit(lx, label, 24, '#F08A3C'))
    c.add(lit(lx + lw, name, ns, LED_ON))
    if arrows:
        ax = x + w - 70
        c.add(rect(ax - 6, y + 6, 66, h - 12, LED_BG))
        for i in range(3):
            c.add(path(f'M{n(ax + i * 17)},{n(y + 18)} l10,10 l-10,10', LED_ON, 5,
                       inner=loop('opacity', '0.2;1;0.2;0.2', 1.5, i * 0.2, '0;0.2;0.5;1'), op=0.9))


# ---------------------------------------------------------------- 站点和车
def stop_dot(c, x, y, kind='stop', s=1.0):
    T = c.T
    if kind in ('major', 'now'):
        return circ(x, y, 16 * s, T['INK']) + circ(x, y, 6.5 * s, T['ACCENT_L'])
    if kind in ('start', 'end'):
        return rect(x - 6 * s, y - 22 * s, 12 * s, 44 * s, T['INK'], 3)
    return circ(x, y, 10.5 * s, T['PAPER'], stroke=T['INK'], sw=4 * s)


def ghost_dot(c, x, y, kind='stop', s=1.0):
    g = c.T['GHOST']
    if kind in ('start', 'end'):
        return rect(x - 6 * s, y - 22 * s, 12 * s, 44 * s, g, 3)
    return circ(x, y, (14 if kind in ('major', 'now') else 10.5) * s, c.T['PAPER'], stroke=g, sw=4 * s)


def train(c, tl, d, pts, s=1.0, park=30.0):
    """两节小列车（俯视，掉头也不会翻过来），停在终点前 park 处。pts = [(秒, 走过的长度, 缓动)…]。"""
    T, track, gap = c.T, Track(d), 47 * s
    pts = list(pts)
    last = pts[-1]
    pts[-1] = (last[0], track.total - park * s, *last[2:])
    t_end = last[0]

    def car(back, front):
        body = (rect(-21 * s, -11 * s, 42 * s, 22 * s, T['INK'], 8 * s, stroke='#FFFFFF', sw=2.4 * s)
                + rect(-13 * s, -4.5 * s, 17 * s, 9 * s, T['PAPER'], 3 * s, op=0.9))
        if front:
            body = (path(f'M{n(18 * s)},{n(-7 * s)} L{n(62 * s)},{n(-20 * s)} V{n(20 * s)} L{n(18 * s)},{n(7 * s)} Z', fill='#FFD98A', op=0,
                         inner=tl.anim('opacity', [(0, 0.5), (t_end, 0.5), (t_end + 0.35, 0)])) + body
                    + rect(10 * s, -7.5 * s, 6 * s, 15 * s, T['ACCENT_L'], 2.5 * s))
        keys = [(p[0], max(0.0, p[1] - back), *p[2:]) for p in pts]
        return tl.ride(track, keys, track.at(keys[-1][1])[:2], body)
    return car(gap, False) + car(0, True)


def snowball(c, r):
    """雪球本体，圆心 (0,0)。"""
    T = c.T
    return (circ(0, 0, r, '#FFFFFF', stroke=T['INK'], sw=max(2.4, r * 0.12))
            + path(f'M{n(-r * 0.5)},{n(-r * 0.25)} q{n(r * 0.3)},{n(-r * 0.35)} {n(r * 0.62)},{n(-r * 0.18)} M{n(-r * 0.1)},{n(r * 0.5)} q{n(r * 0.35)},{n(r * 0.06)} {n(r * 0.55)},{n(-r * 0.3)}',
                   T['GHOST'], max(1.6, r * 0.1), cap='round')
            + circ(-r * 0.42, r * 0.3, max(1.2, r * 0.09), T['GHOST']))


def ball(c, tl, d, pts, r0=9.0, r1=25.0):
    """越滚越大的雪球，滚到终点停住。"""
    track = Track(d)
    t_end = pts[-1][0]
    grow = [(p[0], num(r0 / r1 + (1 - r0 / r1) * p[1] / track.total, 3)) for p in pts]
    grow = [v for i, v in enumerate(grow) if i % 2 == 0 or i == len(grow) - 1]
    spin = group(tl.move('rotate', [(0, '0'), (t_end, str(round(track.total / (r1 * 0.7) * 57.3 / 360) * 360), EASE)]) + snowball(c, r1))
    return tl.ride(track, pts, track.at(track.total)[:2], group(tl.move('scale', grow) + spin), turn=False)


# ---------------------------------------------------------------- 封面
def cover(c, y0, spec, tl):
    T, line, d = c.T, c.line, spec['cover']
    stops = line['stops'][:15]
    if len(line['stops']) > 15:
        c.warn('封面最多放 15 站，多出来的没画')
    k = len(stops)
    Y = lambda v: y0 + v  # noqa: E731
    # —— 线路几何：每行 5 站，来回折返
    rows = math.ceil(k / 5)
    xs = [112 + 131.5 * j for j in range(5)]
    ext, step, top = 16, (128 if rows >= 3 else 168), (546 if rows >= 3 else 592)
    ys = [Y(top + step * i) for i in range(rows)]
    r = step / 2
    pts = []
    for i in range(k):
        row, col = divmod(i, 5)
        pts.append((xs[col] if row % 2 == 0 else xs[4 - col], ys[row]))
    segs, full = [], f'M{n(pts[0][0])},{n(pts[0][1])}'
    for a, b in zip(pts, pts[1:]):
        if a[1] == b[1]:
            cmd, ln = f'H{n(b[0])}', abs(b[0] - a[0])
        else:
            right = a[0] > W / 2
            ox = a[0] + (ext if right else -ext)
            cmd = f'H{n(ox)} A{n(r)},{n(r)} 0 0 {1 if right else 0} {n(ox)},{n(b[1])} H{n(b[0])}'
            ln = math.pi * r + 2 * ext
        segs.append((f'M{n(a[0])},{n(a[1])} {cmd}', ln))
        full += ' ' + cmd
    arr, dep = run_times([s[1] for s in segs], 0.8)
    t_end, hold = arr[-1], tl.end - 1.4
    c.story(t_end + 1.6)
    cum = [0.0]
    for s in segs:
        cum.append(cum[-1] + s[1])

    def when(at):
        """某个年份对应列车走到的时刻。"""
        for i in range(k - 1):
            a, b = stops[i]['at'], stops[i + 1]['at']
            if at <= b:
                f = max(0.0, (at - a) / (b - a)) if b > a else 1.0
                return dep[i] + (arr[i + 1] - dep[i]) * bez_time(f)
        return arr[-1]

    # —— 新闻条
    nw = d.get('news')
    if nw:
        c.add(rect(PX0, Y(34), PX1 - PX0, 58, T['INK'], 29))
        c.add(circ(62, Y(63), 7.5, T['ACCENT_L'], loop('opacity', '1;0.15;1', 1.6)))
        ns = 30
        while 82 + c.tw(nw['date'], ns, 800) + 18 + c.tw(nw['text'], ns, 700) > PX1 - 26:
            ns -= 0.5
        c.add(c.text(82, Y(63) + ns * 0.35, nw['date'], ns, T['DACCENT'], 800))
        c.add(c.text(82 + c.tw(nw['date'], ns, 800) + 18, Y(63) + ns * 0.35, nw['text'], ns, T['PAPER'], 700, limit=PX1 - 16))

    # —— 人名 + 大数字
    cnt = d['count']
    uw = c.tw(cnt.get('unit', '年'), 38, 900)
    nmax = years_between(cnt['from'], cnt['to'])
    bx, by, bs = RX + 8 - uw - 6, Y(262), 132
    dw = c.tw('0', bs, 900) - 5
    room = bx - dw * len(str(nmax)) - 24 - 36
    ns = c.fit(d['name'], 158, 900, room + 6 * len(d['name']), lo=64, ls=-6)
    c.add(c.text(36, Y(262), d['name'], ns, T['INK'], 900, ls=-6, limit=560))
    c.add(c.text(RX + 8, Y(142), cnt.get('kicker', ''), 25, T['INK'], 800, anchor='end', ls=2, limit=RX + 12))
    c.add(c.text(RX + 8, Y(262), cnt.get('unit', '年'), 38, T['ACCENT'], 900, anchor='end', limit=RX + 12))
    seq = [(0, 0)] + [(when(cnt['from'] + j), j) for j in range(1, nmax + 1)]
    c.add(group(group(tl.move('scale', [(t_end, '1'), (t_end + 0.14, '1.06', OUT), (t_end + 0.5, '1', EASE)])
                      + digits(c, tl, 0, 0, bs, T['ACCENT'], seq, ls=-5)), bx, by))

    c.add(c.text(42, Y(346), d.get('subtitle', '的人生轨迹'), c.fit(d.get('subtitle', '的人生轨迹'), 64, 900, 400), T['INK'], 900, limit=446))
    ya, yb = int(line['born']), int(line['end'])
    yw = c.tw('0000', 44, 900)
    c.add(c.text(RX + 8 - yw - 6, Y(344), f'{ya}—', 44, T['GRAY3'], 900, anchor='end'))
    c.add(digits(c, tl, RX + 8, Y(344), 44, T['INK'], [(0, ya)] + [(when(float(v)), v) for v in range(ya + 1, yb + 1)]))
    x = 44
    for i, p in enumerate(d.get('route', [])):
        if i:
            c.add(path(f'M{n(x + 9)},{Y(390)} h20 m-7,-6 l7,6 l-7,6', T['ACCENT'], 3))
            x += 38
        c.add(c.text(x, Y(398), p, 25, T['GRAY'], 700))
        x += c.tw(p, 25, 700)

    # —— 人生比例尺：各阶段按真实年数分宽度
    bx0, bx1, bar, bh = 36, 714, Y(424), 44
    span = line['end'] - line['born']

    def px(at):
        return bx0 + (bx1 - bx0) * (at - line['born']) / span
    c.add(rect(bx0, bar, bx1 - bx0, bh, T['TRACK'], 6))
    for p in line['phases']:
        a, b = px(p['from']), px(p['to'])
        wd = b - a
        keys = [(dep[0], wd)]
        for i in range(1, k):
            if p['from'] < stops[i]['at'] <= p['to'] + 1e-6:
                if len(keys) == 1:
                    keys = [(dep[i - 1], wd)]
                keys.append((arr[i], round(max(0.0, b - px(stops[i]['at'])), 1), EASE))
                if i < k - 1 and stops[i]['at'] < p['to'] - 1e-6:
                    keys.append((dep[i], round(max(0.0, b - px(stops[i]['at'])), 1)))
        if len(keys) == 1:
            keys.append((arr[-1], 0, EASE))
        keys[-1] = (keys[-1][0], 0, keys[-1][2] if len(keys[-1]) > 2 else None)
        keys = [(t, round(v, 1), *rest) for t, v, *rest in keys]
        t0p, t1p = keys[0][0], keys[-1][0]
        yy = bar + bh / 2
        c.add(path(f'M{n(a)},{n(yy)} H{n(b)}', p['color'], bh, dash=f'{wd:.1f} {wd + 2:.1f}', inner=tl.anim('stroke-dashoffset', keys)))
        yrs = years_between(p['from'], p['to'])
        lab = f'{p["name"]} {yrs} 年'
        if c.tw(lab, 24, 800) > wd - 12:
            lab = p['name'] if c.tw(p['name'], 24, 800) <= wd - 8 else ''
        if lab:
            t = c.text((a + b) / 2, bar + 31, lab, 24, p.get('ink', '#FFFFFF'), 800, anchor='middle', limit=745)
            c.add(put(t, tl.anim('fill', [(t0p, T['GRAY2']), (t0p + (t1p - t0p) * 0.55, p.get('ink', '#FFFFFF'))])))
        if a > bx0 + 1:
            c.add(rect(a - 1.5, bar, 3, bh, T['PAPER']))
    mk = []
    for i in range(k):
        v = f'{px(stops[i]["at"]) - px(line["end"]):.1f} 0'
        mk.append((arr[i], v, EASE) if i else (0, v))
        if i < k - 1:
            mk.append((dep[i], v))
    c.add(group(tl.move('translate', mk) + path(f'M{bx1 - 11},{bar - 13} h22 l-11,14 Z', fill=T['INK'])
                + rect(bx1 - 2, bar - 2, 4, bh + 8, T['INK'], 2), 0, 0))

    # —— 线路底轨 + 按阶段上色的线
    c.add(path(full, T['RULE2'], 13, join='round'))
    lit = [f'<g>{tl.anim("opacity", [(0, 1), (hold, 1), (hold + 0.7, 0)])}']
    for i, (dd, ln) in enumerate(segs):
        col = phase_at(line, (stops[i]['at'] + stops[i + 1]['at']) / 2)['color']
        if stops[i].get('gap_after'):      # 停运段：只画虚线
            c.add(path(dd, T['PAPER'], 6, dash='9 11'))
            continue
        lit.append(path(dd, col, 13, dash=f'{ln:.1f} {ln + 4:.1f}',
                        inner=tl.anim('stroke-dashoffset', [(dep[i], round(ln + 1, 1)), (arr[i + 1], 0, EASE)])))
    c.add(''.join(lit) + '</g>')
    c.add(path(full, T['FLOW'], 4, cap='round', dash='20 300',
               inner=loop('stroke-dashoffset', '0;-320', 2.6)
               + tl.anim('opacity', [(0, 0), (t_end + 0.2, 0), (t_end + 0.8, 1), (hold, 1), (hold + 0.4, 0)])))
    ex, ey = pts[-1]
    if stops[-1].get('kind') == 'now':     # 还在路上：往前画虚线箭头
        sgn = 1 if (rows - 1) % 2 == 0 else -1
        c.add(path(f'M{n(ex + 24 * sgn)},{n(ey)} h{54 * sgn}', T['INK'], 5, cap='round', dash='0.1 12'))
        c.add(path(f'M{n(ex + 76 * sgn)},{n(ey - 11)} l{12 * sgn},11 l{-12 * sgn},11', T['INK'], 5, cap='round', join='round'))

    # —— 站点
    dim = T['DIM']
    for i, st in enumerate(stops):
        x, y = pts[i]
        kind = st.get('kind', 'stop')
        t = arr[i]
        big = kind in ('major', 'end', 'now')
        if i:
            c.add(ghost_dot(c, x, y, kind))
            c.add(group(tl.anim('opacity', [(0, 0), (t, 0), (t + 0.06, 1), (hold, 1), (hold + 0.7, 0)]) + stop_dot(c, x, y, kind)))
            c.add(circ(x, y, 14, 'none', tl.anim('r', [(t, 12), (t + 0.7, 46 if big else 32, OUT)])
                       + tl.anim('opacity', [(0, 0), (t, 0), (t + 0.04, 0.95), (t + 0.7, 0)]), stroke=T['ACCENT'], sw=5 if big else 3.5, op=0))
        else:
            c.add(stop_dot(c, x, y, kind))
        name_col = T['ACCENT'] if big else T['INK']
        nm = c.text(x, y + 47, st['label'], c.fit(st['label'], 25, 900, 126), name_col, 900, anchor='middle', limit=745, left=5)
        yr = c.text(x, y + 73, st['year'], 21, T['GRAY'], 600, anchor='middle', limit=745, left=5)
        if i:
            nm = put(nm, tl.anim('fill', [(0, dim), (t, dim), (t + 0.12, name_col), (hold, name_col), (hold + 0.7, dim)]))
            yr = put(yr, tl.anim('fill', [(0, dim), (t, dim), (t + 0.12, T['GRAY']), (hold, T['GRAY']), (hold + 0.7, dim)]))
        c.add(nm, yr)
    c.add(group(tl.anim('opacity', [(0, 0), (t_end + 0.6, 0), (t_end + 0.8, 1), (hold, 1), (hold + 0.3, 0)])
                + c.pulse(ex, ey, T['ACCENT'], 12, 31, 2.2)))
    tp = [(0, 0.0)]
    for i in range(k - 1):
        tp += [(dep[i], cum[i]), (arr[i + 1], cum[i + 1], EASE)]
    c.add(ball(c, tl, full, tp) if d.get('vehicle', line.get('marker')) == 'ball' else train(c, tl, full, tp))

    # —— 起点和报站
    spine(c, Y(926), Y(1000), line['phases'][0]['color'])
    c.add(rect(SPINE - 24, Y(920), 48, 12, T['INK'], 3))
    led(c, Y(LED_Y), d['_next'][1], d['_next'][0])


# ---------------------------------------------------------------- 章节开篇
def dots_path(x, y, pitch, cols, i0, i1):
    """第 i0 到 i1-1 个格子（每行 cols 个）连成一条点线路径，按行返回。"""
    out = []
    i = i0
    while i < i1:
        r, k = divmod(i, cols)
        j = min(i1, (r + 1) * cols)
        out.append(f'M{n(x + pitch * k)},{n(y + pitch * r)}h{num(pitch * (j - i - 1) + 0.4, 1)}')
        i = j
    return out


def life_grid(c, tl, x, y, w, a, b, past, now, future, cols=36, t0=0.5, dur=1.8, hold_all=False):
    """一格 = 一个月。a—b 是要点亮的年份区间，之前的格子算走过，之后的算没走到。返回 (高度, 总格数, 点亮格数)。"""
    line = c.line
    pitch = w / cols
    total = round((line['end'] - line['born']) * 12)
    m0, m1 = round((a - line['born']) * 12), min(total, round((b - line['born']) * 12))
    x, y = x + pitch / 2, y + pitch / 2
    st = dict(cap='round', dash=f'0 {num(pitch, 3)}')
    sw = pitch * 0.68
    if m1 < total:
        c.add(path(''.join(dots_path(x, y, pitch, cols, m1, total)), future[0], sw, op=future[1], **st))
    if m0 > 0:
        c.add(path(''.join(dots_path(x, y, pitch, cols, 0, m0)), past[0], sw, op=past[1], **st))
    rows = dots_path(x, y, pitch, cols, m0, m1)
    c.add(path(''.join(rows), future[0], sw, op=future[1], **st))
    for i, d in enumerate(rows):
        t = t0 + dur * i / max(1, len(rows))
        c.add(path(d, now[0], sw, op=now[1], inner=tl.anim('opacity', [(0, 0), (t, 0), (t + 0.22, now[1])] + ([] if hold_all else [(tl.end - 0.5, now[1]), (tl.end - 0.1, 0)])), **st))
    r, k = divmod(max(m1 - 1, 0), cols)
    c.add(c.pulse(x + pitch * k, y + pitch * r, now[0], sw / 2, sw * 1.5, 1.8))
    c.story(t0 + dur + 0.6)
    return pitch * math.ceil(total / cols), total, m1 - m0


def chapter(c, y0, scr, tl):
    """整屏铺满线路色的换乘站：大字阶段名、年份、年龄，下面一片人生格子。"""
    T, line, p = c.T, c.line, c.ph
    ink = p.get('ink', '#FFFFFF')
    Y = lambda v: y0 + v  # noqa: E731
    c.add(rect(0, y0, W, SH, p['color']))
    g = c.text(764, Y(382), p.get('code', p['name'][0]), 400 if len(p.get('code', '')) < 2 else 230, ink, 900, anchor='end', opacity=0.09, limit=900)
    c.add(g)
    first = scr.get('_first')
    c.add(path(f'M{SPINE},{Y(84 if first else 0)} V{Y(SH)}', ink, p.get('width', 10)))
    c.add(path(f'M{SPINE},{Y(84 if first else 0)} V{Y(SH)}', p['color'], p.get('width', 10) * 0.34, cap='round', dash='22 218',
               inner=loop('stroke-dashoffset', '0;-240', 2.2)))
    for cp in active_companions(line, scr):
        c.add(path(f'M{SPINE + cp.get("dx", 15)},{Y(0)} V{Y(SH)}', cp['color'], cp.get('w', 7)))
    if first:
        c.add(rect(SPINE - 27, Y(74), 54, 14, ink, 3))
    else:
        prev = scr['_prev']
        c.add(rect(SPINE - 22, Y(48), 44, 92, '#FFFFFF', 22, stroke=T['INK'], sw=6))
        c.add(circ(SPINE, Y(72), 9, prev['color']), circ(SPINE, Y(116), 9, p['color']))
        c.add(circ(SPINE, Y(116), 9, 'none', loop('r', '9;34', 2.0) + loop('opacity', '0.9;0', 2.0), stroke=ink, sw=3, op=0))
    c.add(c.text(TX, Y(106), scr.get('kicker') or ('起点站' if first else '换乘'), 30, ink, 800, ls=4, opacity=0.85))
    ns = c.fit(p['name'], 132, 900, 560, lo=70, ls=2)
    c.add(c.text(TX - 6, Y(256), p['name'], ns, ink, 900, ls=2, limit=740))
    a0, a1 = years_between(line['born'], p['from']), years_between(line['born'], p['to'])
    yb = '今' if (line.get('ongoing') and p is line['phases'][-1]) else str(int(p['to'] + 0.001))
    c.add(c.text(TX, Y(326), f'{int(p["from"])}—{yb}', 44, ink, 900))
    x = TX + c.tw(f'{int(p["from"])}—{yb}', 44, 900) + 26
    c.add(c.text(x, Y(325), scr.get('ages') or f'{a0}—{a1} 岁', 34, ink, 800, opacity=0.85))
    lines = c.wrap_lines(scr.get('lines'), 34, 700, RX - TX)
    for i, s in enumerate(lines):
        c.add(c.text(TX, Y(396 + 48 * i), s, 34, ink, 700))
    gy = 396 + 48 * max(1, len(lines)) + 34
    total = round((line['end'] - line['born']) * 12)
    gw = RX - TX
    room = 896 - gy
    cols = 24
    while gw / cols * math.ceil(total / cols) > room:
        cols += 12
    gh, total, lit = life_grid(c, tl, TX, Y(gy), gw, p['from'], p['to'], (ink, 0.5), ('#FFFFFF' if ink != T['INK'] else T['INK'], 1), (ink, 0.2), cols=cols)
    c.add(c.text(TX, Y(gy - 14), f'一格一个月，一行 {cols // 12} 年', 24, ink, 700, opacity=0.9))
    c.add(c.text(RX, Y(gy - 14), scr.get('grid_note') or f'这一段走了 {lit} 格', 24, ink, 700, anchor='end', opacity=0.9))
    led(c, Y(LED_Y), scr['_next'][1], scr['_next'][0])


def active_companions(line, scr):
    if scr.get('companion') is False:
        return []
    return [cp for cp in line.get('companions', []) if cp['from'] <= scr.get('at', -1) <= cp['to']]


# ---------------------------------------------------------------- 引语屏
def quote_screen(c, y0, scr, tl):
    """整屏一句话。lead 是出处，lines 是大字，note 是一两行背景。返回内容结束的 y（相对本屏）。"""
    T = c.T
    Y = lambda v: y0 + v  # noqa: E731
    c.add(path(''.join(f'M{TX + dx},{Y(112)} Q{TX + dx - 4},{Y(66)} {TX + dx + 34},{Y(54)} L{TX + dx + 37},{Y(63)} Q{TX + dx + 17},{Y(73)} {TX + dx + 17},{Y(89)} '
                       f'Q{TX + dx + 37},{Y(89)} {TX + dx + 37},{Y(109)} Q{TX + dx + 36},{Y(128)} {TX + dx + 18},{Y(128)} Q{TX + dx + 1},{Y(128)} {TX + dx},{Y(112)} Z ' for dx in (0, 44)).strip(), fill=c.acc, op=0.45))
    c.add(c.text(TX + 102, Y(86 if scr.get('lead2') else 104), scr.get('lead', ''), 28, c.acc, 800, limit=RX + 10))
    if scr.get('lead2'):
        c.add(c.text(TX + 102, Y(125), scr['lead2'], 25, c.muted, 600, limit=RX + 10))
    size = scr.get('size', 62)
    lines = scr['lines'] if isinstance(scr['lines'], list) else c.wrap(scr['lines'], size, 900, RX - TX)
    size = min(c.fit(s, size, 900, RX - TX + 8, lo=40) for s in lines)
    y = 176 + size
    for i, s in enumerate(lines):
        last = i == len(lines) - 1
        t = 0.3 + 0.55 * i
        c.add(tl.show(t, c.text(TX, Y(y), s, size, c.acc if last else c.fg, 900, limit=RX + 10), 0.35))
        y += size * 1.36
    c.story(0.3 + 0.55 * len(lines) + 1.2)
    y += 2
    for s in c.wrap_lines(scr.get('note'), 27, 500, RX - TX):
        c.add(c.text(TX, Y(y), s, 27, c.muted, 500))
        y += 42
    return y


# ---------------------------------------------------------------- 终点屏：车票
def strip(c, tl, x0, x1, y, marks, shorts, t0):
    """车厢里那种直线线路条：站点等距，列车开过去一站站亮。"""
    T, line = c.T, c.line
    stops = line['stops'][:15]
    k = len(stops)
    going = stops[-1].get('kind') == 'now'
    if going:
        x1 -= 34
    xs = [x0 + (x1 - x0) * i / (k - 1) for i in range(k)]
    arr, dep = run_times([xs[1] - xs[0]] * (k - 1), t0, base=0.2, speed=400.0, pause=0.03)
    end, hold = arr[-1], tl.end - 1.2
    c.add(path(f'M{n(x0)},{n(y)} H{n(x1)}', T['TRACK'], 12))
    if going:
        c.add(path(f'M{n(x1 + 18)},{n(y)} h22', T['INK'], 4, cap='round', dash='0.1 9'))
        c.add(path(f'M{n(x1 + 40)},{n(y - 8)} l9,8 l-9,8', T['INK'], 4, cap='round', join='round'))
    c.add(f'<g>{tl.anim("opacity", [(0, 1), (hold, 1), (hold + 0.6, 0)])}')
    for p in line['phases']:
        idx = [i for i in range(k) if p['from'] - 1e-6 <= stops[i]['at'] <= p['to'] + 1e-6]
        idx = [i for i in idx if not (i and i == idx[0] and stops[i]['at'] > p['from'] + 1e-6)] and idx
        if not idx:
            continue
        a, b = idx[0], idx[-1]
        if a and stops[a]['at'] > p['from'] + 1e-6:
            a -= 1
        ln = xs[b] - xs[a]
        if ln < 1:
            continue
        keys = [(dep[a], round(ln + 1, 1))]
        for i in range(a + 1, b + 1):
            keys.append((arr[i], round(xs[b] - xs[i], 1), EASE))
            if i < b:
                keys.append((dep[i], round(xs[b] - xs[i], 1)))
        c.add(path(f'M{n(xs[a])},{n(y)} H{n(xs[b])}', p['color'], 12, dash=f'{ln:.1f} {ln + 4:.1f}', inner=tl.anim('stroke-dashoffset', keys)))
    c.add('</g>')
    for i, st in enumerate(stops[:-1]):
        if st.get('gap_after'):
            c.add(rect(xs[i], y - 6.5, xs[i + 1] - xs[i], 13, '#FFFDF6'), path(f'M{n(xs[i])},{n(y)} H{n(xs[i + 1])}', T['GRAY3'], 5, dash='5 6'))
    for i, st in enumerate(stops):
        kind, x = st.get('kind', 'stop'), xs[i]
        if kind in ('major', 'now'):
            dot = circ(x, y, 11, T['INK']) + circ(x, y, 4.5, T['ACCENT_L'])
        elif kind in ('start', 'end'):
            dot = rect(x - 5, y - 16, 10, 32, T['INK'], 3)
        else:
            dot = circ(x, y, 7.5, '#FFFFFF', stroke=T['INK'], sw=3.5)
        c.add(rect(x - 5, y - 16, 10, 32, T['GHOST'], 3) if kind in ('start', 'end') else circ(x, y, 7.5, '#FFFFFF', stroke=T['GHOST'], sw=3.5))
        c.add(group(tl.anim('opacity', [(0, 0), (arr[i], 0), (arr[i] + 0.05, 1), (hold, 1), (hold + 0.6, 0)]) + dot) if i else dot)
        if i in marks:
            up = marks.index(i) % 2 == 0
            lab = shorts.get(str(i), st['label'])
            an, lx = {'start': ('start', x - 12), 'end': ('end', x + 12)}.get(kind, ('middle', x))
            c.add(c.text(lx, y - 25 if up else y + 43, lab, 23, T['ACCENT'] if kind in ('end', 'now') else T['INK'], 800, anchor=an, limit=712))
    tp = [(0, 0.0)]
    for i in range(k - 1):
        tp += [(dep[i], xs[i] - x0), (arr[i + 1], xs[i + 1] - x0, EASE)]
    d = f'M{n(x0)},{n(y)} H{n(x1)}'
    c.add(ball(c, tl, d, tp, 6.0, 15.0) if line.get('marker') == 'ball' else train(c, tl, d, tp, 0.72))
    return end, hold


def ticket(c, x, y, w, d, tl):
    T, line, tk = c.T, c.line, d['ticket']
    h, cut, paper = 528, 330, '#FFFDF6'
    X = lambda v: x + v  # noqa: E731
    Y = lambda v: y + v  # noqa: E731
    c.add(rect(X(7), Y(8), w, h, T['RULE2'], 18), rect(x, y, w, h, paper, 18, stroke=T['INK'], sw=3))
    c.add(path(f'M{x},{Y(56)} V{Y(18)} Q{x},{y} {X(18)},{y} H{X(w - 18)} Q{X(w)},{y} {X(w)},{Y(18)} V{Y(56)} Z', fill=T['INK']))
    c.add(c.text(X(30), Y(39), tk['name'], 30, T['PAPER'], 900, ls=6))
    c.add(c.text(X(w - 28), Y(37), tk['no'], 21, '#D8CFBF', 600, anchor='end', family=MONO))
    # 起讫
    pw = 0
    for e, ex, an in ((tk['from'], X(28), None), (tk['to'], X(w - 28), 'end')):
        ps = c.fit(e['place'], 60, 900, 190, lo=40)
        pw = max(pw, c.tw(e['place'], ps, 900), c.tw(e['date'], 23, 700))
        c.add(c.text(ex, Y(124), e['place'], ps, T['INK'], 900, anchor=an))
        c.add(c.text(ex, Y(156), e['date'], 23, T['GRAY'], 700, anchor=an))
    ax, bx, yy = X(28 + pw + 26), X(w - 28 - pw - 26), Y(103)
    c.add(path(f'M{n(ax)},{yy} H{n(bx)}', T['INK'], 4, cap='round', dash='0.1 11'))
    c.add(path(f'M{n(bx - 2)},{yy - 11} l14,11 l-14,11', T['INK'], 4, cap='round', join='round'))
    via = tk.get('via', [])
    step = (bx - ax) / max(1, len(via))
    for i, v in enumerate(via):
        vx = ax + step * (i + 0.46)
        c.add(circ(vx, yy, 7, paper, stroke=T['INK'], sw=3.5))
        c.add(c.text(vx, yy + 38, v, 22, T['GRAY'], 700, anchor='middle'))
    c.add(path(f'M{X(28)},{Y(184)} H{X(w - 28)}', T['RULE'], 2))
    end, hold = strip(c, tl, X(40), X(w - 40), Y(256), tk['marks'], tk.get('short', {}), 0.7)
    # 撕口
    c.add(path(f'M{X(24)},{Y(cut)} H{X(w - 24)}', T['GRAY3'], 3, dash='9 9'))
    for sx, sw in ((x, 1), (X(w), 0)):
        c.add(path(f'M{sx},{Y(cut - 15)} A15,15 0 0 {sw} {sx},{Y(cut + 15)}', T['INK'], 3, fill=T['PAPER']),
              path(f'M{sx},{Y(cut - 13)} V{Y(cut + 13)}', T['PAPER'], 5))
    # 四个数字
    st = tk['stats'][:4]
    cw = (w - 28) / len(st)
    for i, s in enumerate(st):
        mx = X(14 + cw * (i + 0.5))
        uw = c.tw(s.get('unit', ''), 25, 900) if s.get('unit') else 0
        nsz = c.fit(s['num'], 52, 900, cw - 18 - (uw + 6 if uw else 0), lo=30, ls=-1)
        nw = c.tw(s['num'], nsz, 900, -1)
        left = mx - (nw + (uw + 6 if uw else 0)) / 2
        col = T['ACCENT'] if i == 1 else T['INK']
        c.add(c.text(left, Y(396), s['num'], nsz, col, 900, ls=-1, limit=712))
        if uw:
            c.add(c.text(left + nw + 6, Y(395), s['unit'], 25, col, 900, limit=712))
        c.add(c.text(mx, Y(427), s['label'], 22, T['GRAY'], 700, anchor='middle', limit=712))
        if i:
            c.add(path(f'M{n(X(14 + cw * i))},{Y(354)} V{Y(424)}', T['RULE'], 2))
    # 条形码：一年一根
    b0, b1, byy, bh = X(28), X(w - 28), Y(468), 46
    yrs = list(range(int(line['born']), int(line['end']) + 1))
    step = (b1 - b0) / len(yrs)
    rnd = random.Random(63)
    wid = [rnd.choice([0.34, 0.46, 0.6, 0.74]) * step for _ in yrs]
    note_done = False
    for p in line['phases']:
        idx = [i for i, yv in enumerate(yrs) if phase_at(line, yv + 0.5) is p]
        if not idx:
            continue
        da = []
        for i in idx:
            da += [wid[i], step - wid[i]]
        sx, ex = b0 + step * idx[0], b0 + step * (idx[-1] + 1)
        c.add(path(f'M{n(sx)},{byy} H{n(ex - 1.2)}', p['color'], bh, dash=' '.join(num(v, 2) for v in da)))
        nm = p.get('short', p['name'])
        note = tk.get('bars_note', '一根 = 一年')
        nw = c.tw(nm, 22, 800)
        if nw > ex - sx + 6:
            continue
        wide = not note_done and ex - sx > nw + c.tw(note, 22, 600) + 60 and p is [q for q in line['phases'] if q['to'] - q['from'] > 5][-1]
        c.add(c.text((sx + ex) / 2 - 2 - (70 if wide else 0), byy + bh / 2 + 26, nm, 22, p.get('text', p['color']), 800, anchor='middle'))
        if wide:
            note_done = True
            c.add(c.text(b1, byy + bh / 2 + 26, note, 22, T['GRAY2'], 600, anchor='end'))
    c.add(path(f'M{b0},{byy - bh / 2 - 5} V{byy + bh / 2 + 5}', '#E0322B', 3.5, op=0,
               inner=loop_t('translate', f'0 0;{n(b1 - b0)} 0;0 0', 5, times='0;0.5;1') + loop('opacity', '0.9;0.9', 5)))
    return end, hold, h


def final(c, y0, scr, tl):
    """终点屏。line.ongoing 为真：主线继续往下，盖「在途」章；为假：主线停在横杠上，下面留一句话。"""
    T, line = c.T, c.line
    going = line.get('ongoing')
    Y = lambda v: y0 + v  # noqa: E731
    ty = 270
    w = c.ph.get('width', 10)
    spine(c, Y(0), Y(SH if going else ty), c.pc, w)
    board(c, y0, scr)
    if going:
        c.marker(SPINE, Y(ty), 'major')
    else:
        c.add(rect(SPINE - 27, Y(ty) - 7, 54, 14, T['INK'], 3))
    st = scr['stop']
    lim = 596 if scr.get('stamp') else RX
    c.add(c.text(TX, Y(270), st['title'], c.fit(st['title'], 34, 900, lim - TX, lo=28), T['INK'], 900, limit=lim))
    c.add(c.text(TX, Y(309), st['text'], c.fit(st['text'], 24, 600, lim - TX, lo=20), T['GRAY'], 600, limit=lim))
    end, hold, th = ticket(c, 46, Y(350), 658, scr, tl)
    c.story(end + 1.4)
    if scr.get('stamp'):
        red = '#B8322A'
        ss = 34 if len(scr['stamp']) <= 2 else 26
        c.add(f'<g transform="translate(664 {Y(282)}) rotate(-14)"><g>'
              + tl.anim('opacity', [(0, 0), (end + 0.25, 0), (end + 0.33, 1), (hold, 1), (hold + 0.5, 0)])
              + tl.move('scale', [(0, '2.4'), (end + 0.25, '2.4'), (end + 0.47, '0.94', IN), (end + 0.6, '1'), (hold, '1')])
              + circ(0, 0, 50, 'none', stroke=red, sw=5.5) + circ(0, 0, 41.5, 'none', stroke=red, sw=2)
              + c.label(0, ss * 0.36, scr['stamp'], ss, red, 900) + '</g></g>')
    if scr.get('closing'):
        for i, s in enumerate(scr['closing'][:2]):
            c.add(c.text(W / 2, Y(922 + 34 * i), s, c.fit(s, 23 if i else 28, 600 if i else 800, 640, lo=22), T['GRAY'] if i else T['INK'], 600 if i else 800, anchor='middle', limit=720))
    elif scr.get('next'):
        led(c, Y(902), scr['next'], scr.get('next_label', '下一站'))
    if scr.get('sources'):
        c.add(c.text(TX if not scr.get('closing') else W / 2, Y(985), scr['sources'], c.fit(scr['sources'], 18, 400, 640, lo=18), T['GRAY2'],
                     anchor='middle' if scr.get('closing') else None, limit=728))
