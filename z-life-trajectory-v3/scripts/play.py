"""互动屏：封面检票、你今年多大、岔路口、猜一猜、你的车票。

前面每一次点击都会在最后那张车票上记一笔，所以互动内容统一放进 c.over，等所有屏画完再叠上去。
"""
import math

import screens as S
from core import *  # noqa: F401,F403
from core import EASE, LED_Y, PX0, PX1, RX, SH, SPINE, TX, W, circ, group, loop, n, num, path, phase_at, rect, run_times, years_between
from tap import *  # noqa: F401,F403
from tap import G, RED, TAP, TAP_INK, ClickTL, Clock, Run, again, button, draw, fade, finger, hot, now, once, pop, seal, strip

LED = {'fork': ('前方', '岔路口'), 'yours': ('终点', '领你的车票'), 'ages': ('候车', '你今年多大')}
AGES = ['18 岁以下', '18—22 岁', '23—27 岁', '28—32 岁', '33—37 岁', '38—45 岁', '46—55 岁', '55 岁以上']
VERDICTS = ['坐进了驾驶室', '和他同一节车厢', '中途换乘', '自己开了一条线']


def ta(c, s):
    """引擎自带的句子按人物换人称，spec 顶层的 pronoun 决定用「他」还是「她」。"""
    return s.replace('他', c.ta)


def grab(c, fn, *a, **kw):
    """让直接往画布上画的函数改成返回字符串。"""
    k = len(c.buf)
    fn(c, *a, **kw)
    s = ''.join(c.buf[k:])
    del c.buf[k:]
    return s


# ---------------------------------------------------------------- 终点车票：坐标和记一笔
ROW0, ROW = 216, 74


def goal(spec):
    """找到「你的车票」那一屏，算好每个岔路口、每枚章落在哪。整份规格里写了 seal 的地方都算一枚章。"""
    screens = spec['screens']
    at = next((i for i, s in enumerate(screens, 1) if s['type'] == 'yours'), None)
    if at is None:
        return None
    seals = [spec['cover'].get('seal', '检票')]
    for s in screens:
        if s['type'] == 'ages':
            s.setdefault('seal', '年龄')
        seals += [x['seal'] for x in [s, s.get('data') or {}, *s.get('blocks', [])] if x.get('seal')]
    seals = list(dict.fromkeys(seals))
    forks = [s for s in screens if s['type'] == 'fork']
    y0, rows = at * SH, 2 if len(seals) > 7 else 1
    per = math.ceil(len(seals) / rows)
    gap = min(118, 600 / max(1, per - 1))
    r, mid = min(34 if rows == 2 else 40, gap * 0.41), (ROW0 + ROW * (len(forks) - 0.5) + 10 + 762) / 2
    pos = {}
    for i, s in enumerate(seals):
        row, col = divmod(i, per)
        m = min(per, len(seals) - row * per)
        pos[s] = (375 + (col - (m - 1) / 2) * gap, y0 + mid + (row - (rows - 1) / 2) * (2 * r + 16), r)
    return dict(y0=y0, seals=pos, forks=forks)


def mark_fork(c, k, same, s):
    """第 k 个岔路口的结果：同路亮一盏灯，岔开绕一段弯路。"""
    if not c.goal:
        return ''
    y = c.goal['y0'] + ROW0 + ROW * k
    a, b, h = y - ROW / 2, y + ROW / 2, ROW / 2
    if same:
        way = f'M{SPINE},{n(a)} V{n(b)}'
        lamp = circ(SPINE, y, 27, TAP, op=0.32) + circ(SPINE, y, 17, TAP, stroke=TAP_INK, sw=4.5) + path(f'M{SPINE - 6.5},{n(y)} l5,5.5 l9,-11', TAP_INK, 4, cap='round', join='round')
    else:
        way = f'M{SPINE},{n(a)} C{SPINE},{n(a + h * 0.6)} 46,{n(y - h * 0.55)} 46,{n(y)} S{SPINE},{n(b - h * 0.6)} {SPINE},{n(b)}'
        lamp = circ(46, y, 9, '#FFFFFF', stroke=TAP_INK, sw=4)
    line = path(way, TAP_INK, 15, cap='butt') + path(way, TAP, 8.5)
    lab = ('同路 · ' if same else '岔开 · ') + s
    pill = rect(462, y - 24, 234, 48, TAP if same else '#FFFFFF', 24, stroke=TAP_INK, sw=3.5)
    return line + lamp + pill + c.text(579, y + 9, lab, c.fit(lab, 25, 900, 208), TAP_INK, 900, anchor='middle')


def mark_seal(c, name, part=None):
    """盖一枚章。part=(第几份, 共几份) 时先盖一段圆弧，全点完圆环才合拢。"""
    if not c.goal or name not in c.goal['seals']:
        return ''
    x, y, r = c.goal['seals'][name]
    if not part:
        return seal(c, x, y, name, r, rot=-10)
    i, m = part
    a0, a1 = (math.radians(-90 + 360 * (i + v) / m) for v in (0, 1))
    arc = f'M{num(x + r * math.cos(a0), 1)},{num(y + r * math.sin(a0), 1)} A{n(r)},{n(r)} 0 0 1 {num(x + r * math.cos(a1), 1)},{num(y + r * math.sin(a1), 1)}'
    return path(arc, RED, 5) + c.text(x, y + 7, name, c.fit(name, 21, 900, r * 1.7, lo=18), RED, 900, anchor='middle', opacity=0.5)


def seal_layer(c, name, t=0.6, part=None, at=(0, 0)):
    """往车票上盖章的层。插画用局部坐标画时，at 写插画的左上角。"""
    s = mark_seal(c, name, part) if name else ''
    return [fade(t, group(s, -at[0], -at[1]) if any(at) else s)] if s else []


# ---------------------------------------------------------------- 封面
def cover(c, y0, spec):
    """人生线路图。静止时是一张画好的图，点一下检票，列车从出生站重新开一遍。"""
    T, line, d = c.T, c.line, spec['cover']
    stops = line['stops'][:15]
    if len(line['stops']) > 15:
        c.warn('封面最多放 15 站，多出来的没画')
    k = len(stops)
    Y = lambda v: y0 + v  # noqa: E731
    rows = math.ceil(k / 5)
    xs = [112 + 131.5 * j for j in range(5)]
    ext, step, top = 16, (122 if rows >= 3 else 168), (536 if rows >= 3 else 592)
    ys = [Y(top + step * i) for i in range(rows)]
    r = step / 2
    pts = [(xs[i % 5] if (i // 5) % 2 == 0 else xs[4 - i % 5], ys[i // 5]) for i in range(k)]
    segs, full = [], f'M{n(pts[0][0])},{n(pts[0][1])}'
    for a, b in zip(pts, pts[1:]):
        if a[1] == b[1]:
            cmd, ln = f'H{n(b[0])}', abs(b[0] - a[0])
        else:
            right = a[0] > W / 2
            ox = a[0] + (ext if right else -ext)
            cmd, ln = f'H{n(ox)} A{n(r)},{n(r)} 0 0 {1 if right else 0} {n(ox)},{n(b[1])} H{n(b[0])}', math.pi * r + 2 * ext
        segs.append((f'M{n(a[0])},{n(a[1])} {cmd}', ln))
        full += ' ' + cmd
    cum = [0.0]
    for s in segs:
        cum.append(cum[-1] + s[1])
    L = cum[-1]
    arr, dep = run_times([s[1] for s in segs], 0.3, base=0.2, speed=700, pause=0.05)
    t_end = arr[-1]
    tl = ClickTL(t_end + 1.0)
    keys = [(0, 0.0)]
    for i in range(k - 1):
        keys += [(dep[i], cum[i]), (arr[i + 1], cum[i + 1], EASE)]

    # —— 新闻条
    nw = d.get('news')
    if nw:
        c.add(rect(PX0, Y(34), PX1 - PX0, 58, T['INK'], 29), circ(62, Y(63), 7.5, T['ACCENT_L'], loop('opacity', '1;0.15;1', 1.6)))
        ns = 30
        while 82 + c.tw(nw['date'], ns, 800) + 18 + c.tw(nw['text'], ns, 700) > PX1 - 26:
            ns -= 0.5
        c.add(c.text(82, Y(63) + ns * 0.35, nw['date'], ns, T['DACCENT'], 800))
        c.add(c.text(82 + c.tw(nw['date'], ns, 800) + 18, Y(63) + ns * 0.35, nw['text'], ns, T['PAPER'], 700, limit=PX1 - 16))

    # —— 人名和大数字
    cnt = d['count']
    unit = cnt.get('unit', '年')
    uw = c.tw(unit, 38, 900)
    nmax = years_between(cnt['from'], cnt['to'])
    bx, bs = RX + 8 - uw - 6, 132
    ns = c.fit(d['name'], 158, 900, bx - (c.tw('0', bs, 900) - 5) * len(str(nmax)) - 60 + 6 * len(d['name']), lo=64, ls=-6)
    c.add(c.text(36, Y(254), d['name'], ns, T['INK'], 900, ls=-6, limit=560))
    c.add(c.text(RX + 8, Y(136), cnt.get('kicker', ''), 25, T['INK'], 800, anchor='end', ls=2, limit=RX + 12))
    c.add(c.text(RX + 8, Y(254), unit, 38, T['ACCENT'], 900, anchor='end', limit=RX + 12))
    sub = d.get('subtitle', '的人生轨迹')
    c.add(c.text(42, Y(338), sub, c.fit(sub, 64, 900, 400), T['INK'], 900, limit=446))
    yw = c.tw('0000', 44, 900)
    c.add(c.text(RX + 8 - yw - 6, Y(336), f'{int(line["born"])}—', 44, T['GRAY3'], 900, anchor='end'))
    x = 44
    for i, p in enumerate(d.get('route', [])):
        if i:
            c.add(path(f'M{n(x + 9)},{Y(382)} h20 m-7,-6 l7,6 l-7,6', T['ACCENT'], 3))
            x += 38
        c.add(c.text(x, Y(390), p, 25, T['GRAY'], 700))
        x += c.tw(p, 25, 700)

    # 年数和年份放在同一条数字条里：每站一格，站间再补一格
    ticks = [(0.0, line['born'])]
    for i in range(k - 1):
        a, b = stops[i]['at'], stops[i + 1]['at']
        ticks += [((dep[i] + arr[i + 1]) / 2, (a + b) / 2)] if b - a > 1.6 else []
        ticks.append((arr[i + 1], b))

    def frame(at):
        v = max(0, min(nmax, years_between(cnt['from'], at) if at > cnt['from'] else 0))
        return (c.text(bx, Y(254), v if at < line['end'] else nmax, bs, T['ACCENT'], 900, anchor='end', ls=-5)
                + c.text(RX + 8, Y(336), int(at), 44, T['INK'], 900, anchor='end', limit=RX + 12))
    counter = lambda tl, up, core: group(strip(tl, [frame(v) for _, v in ticks], [t for t, _ in ticks]) + core)  # noqa: E731

    # —— 人生比例尺：彩条画好放着，上面一层底色跟着年份往后退
    bx0, bx1, bar, bh = 36, 714, Y(416), 44
    Lb, span = bx1 - bx0, line['end'] - line['born']
    px = lambda at: Lb * (at - line['born']) / span  # noqa: E731
    ym = bar + bh / 2
    for p in line['phases']:
        a, b = bx0 + px(p['from']), bx0 + px(p['to'])
        c.add(rect(a, bar, b - a, bh, p['color']))
        lab = f'{p["name"]} {years_between(p["from"], p["to"])} 年'
        if c.tw(lab, 24, 800) > b - a - 12:
            lab = p['name'] if c.tw(p['name'], 24, 800) <= b - a - 8 else ''
        if lab:
            c.add(c.text((a + b) / 2, bar + 31, lab, 24, p.get('ink', '#FFFFFF'), 800, anchor='middle', limit=745))
        if a > bx0 + 1:
            c.add(rect(a - 1.5, bar, 3, bh, T['PAPER']))
    way = f'M{bx0},{n(ym)} H{bx1}'
    ruler = Run(tl, Lb, [(0, 0.0)] + [v for i in range(k - 1) for v in ((dep[i], px(stops[i]['at'])), (arr[i + 1], px(stops[i + 1]['at']), EASE))])
    scale = (path(way, T['TRACK'], bh + 1, dash=f'0 {n(Lb + 1)} {G}') + path(way, T['INK'], bh + 12, dash=f'0 {n(Lb - 2)} 4 {G}')
             + path(f'M{bx0},{n(bar - 9)} H{bx1}', T['INK'], 15, cap='round', dash=f'0 {n(Lb)} 0.1 {G}'))

    # —— 线路底轨
    c.add(path(full, T['RULE2'], 13, join='round'))
    ex, ey = pts[-1]
    if stops[-1].get('kind') == 'now':
        sgn = 1 if (rows - 1) % 2 == 0 else -1
        c.add(path(f'M{n(ex + 24 * sgn)},{n(ey)} h{54 * sgn}', T['INK'], 5, cap='round', dash='0.1 12'))
        c.add(path(f'M{n(ex + 76 * sgn)},{n(ey - 11)} l{12 * sgn},11 l{-12 * sgn},11', T['INK'], 5, cap='round', join='round'))

    # —— 会重新开一遍的部分：线、站点、站名面纱、车
    run = Run(tl, L, keys)
    lines = dots = veils = ''
    for i, (dd, ln) in enumerate(segs):
        if stops[i].get('gap_after'):
            c.add(path(dd, T['PAPER'], 6, dash='9 11'))
            continue
        lines += path(dd, phase_at(line, (stops[i]['at'] + stops[i + 1]['at']) / 2)['color'], 13, dash=run.seg(cum[i]))
    for i, st in enumerate(stops):
        x, y = pts[i]
        kind = st.get('kind', 'stop')
        big = kind in ('major', 'end', 'now')
        c.add(S.ghost_dot(c, x, y, kind))
        s0 = max(0.4, cum[i] - 4)
        if kind in ('start', 'end'):
            dots += path(f'M{n(x)},{n(y - 22)} v44', T['INK'], 12, dash=f'{num(L - s0 + 45, 1)} {G}')
        else:
            pt = f'M{n(x)},{n(y)}h0.1'
            dots += path(pt, T['INK'], 32 if big else 25, cap='round', dash=run.stop(s0)) + path(pt, T['ACCENT_L'] if big else T['PAPER'], 13 if big else 17, cap='round', dash=run.stop(s0))
        c.add(c.text(x, y + 46, st['label'], c.fit(st['label'], 25, 900, 126), T['ACCENT'] if big else T['INK'], 900, anchor='middle', limit=745, left=5))
        c.add(c.text(x, y + 72, st['year'], 21, T['GRAY'], 600, anchor='middle', limit=745, left=5))
        if i:
            veils += path(f'M{n(x - 63)},{n(y + 51)} h126', T['PAPER'], 56, op=0.8, dash=run.veil(s0, 126))
    if d.get('vehicle', line.get('marker')) == 'ball':
        w0, w1 = 20, 50
        grow = tl.anim('stroke-width', [(0, w0)] + [(arr[i], round(w0 + (w1 - w0) * cum[i] / L, 1), EASE) for i in range(1, k)])
        core = tl.anim('stroke-width', [(0, w0 - 6)] + [(arr[i], round(w0 - 6 + (w1 - w0) * cum[i] / L, 1), EASE) for i in range(1, k)])
        at = f'0 {n(L + 1)} 0.1 {G}'
        veh = lambda tl, up, inner: (f'<g stroke-width="{w1}">{grow}' + path(full, T['INK'], cap='round', dash=at)  # noqa: E731
                                     + f'<g stroke-width="{w1 - 6}">{core}' + path(full, '#FFFFFF', cap='round', dash=at) + inner + '</g></g>')
        riding = [veh]
    else:
        spans = [(-108, -88), (-61, -41)]            # 两节车，圆头各多出 11
        dash = lambda a, b: f'0 {num(L + 1 + spans[0][0] + a, 1)} {num(20 + b - a, 1)} {num(27 + a - b, 1)} {num(20 + b - a, 1)} {G}'  # noqa: E731
        veils_car = (path(full, '#FFFFFF', 27, cap='round', dash=dash(0, 0)) + path(full, T['INK'], 22, cap='round', dash=dash(0, 0))
                     + path(full, T['PAPER'], 8.5, dash=dash(-3, 4)))
        riding = [now(veils_car)]

    # —— 检票
    ticket = [pop(t_end + 0.1, 662, Y(378), seal(c, 662, Y(378), d.get('stamp', '已检票'), 43))]
    ticket += seal_layer(c, d.get('seal', '检票'), t_end + 0.4)
    c.add(c.text(W / 2 + 32, Y(904), d.get('how', '看到黄色就点一下'), 25, T['GRAY'], 700, anchor='middle'))
    S.spine(c, Y(926), Y(1000), line['phases'][0]['color'])
    c.add(rect(SPINE - 24, Y(920), 48, 12, T['INK'], 3))
    c.over.append(button(c, (TX + RX) / 2, Y(952), RX - TX, d.get('button', ta(c, '检票上车，陪他走一遍')), h=70, size=34))
    static = lambda tl, up, core: run.wrap(lines + dots + veils + core)  # noqa: E731
    rule = lambda tl, up, core: ruler.wrap(scale + core)  # noqa: E731
    c.over.append(again(tl, [static, *riding, rule, counter, *ticket], hot(24, Y(400), 702, 596, 'cover')))


# ---------------------------------------------------------------- 你今年多大
def ages(c, y0, scr):
    """八张牌，点自己的年龄，看他在这个岁数干什么。"""
    T, p = c.T, scr['_ph']
    Y = lambda v: y0 + v  # noqa: E731
    S.spine(c, y0, y0 + SH, p['color'], p.get('width', 10))
    c.add(circ(SPINE, Y(98), 16, T['INK']), circ(SPINE, Y(98), 6.5, T['ACCENT_L']))
    c.add(c.text(TX - 4, Y(122), scr.get('title', '你今年多大？'), 72, T['INK'], 900))
    c.add(c.text(TX, Y(172), scr.get('sub', ta(c, '点一下你的年龄，看看他在你这个岁数')), 27, T['GRAY'], 700))
    cells = scr['cells']
    if len(cells) != 8:
        raise SystemExit('ages 要正好 8 张牌')
    cw, ch, ck = 285, 160, Clock(1.9)
    box = [(TX + (i % 2) * (cw + 14), Y(200) + (i // 2) * (ch + 15)) for i in range(8)]
    fronts, veils = '', {}
    for i, (x, y) in enumerate(box):
        he, *do = cells[i]
        c.add(rect(x + 5, y + 6, cw, ch, T['RULE2'], 6), rect(x, y, cw, ch, '#FFFFFF', 6))
        c.add(c.text(x + 18, y + 32, '你 ' + AGES[i], 21, T['GRAY2'], 700))
        c.add(c.text(x + 17, y + 76, he, 37, T['ACCENT'], 900))
        for j, s in enumerate(do[:2]):
            c.add(c.text(x + 18, y + 110 + 32 * j, s, c.fit(s, 25, 700, cw - 32), T['INK'], 700, limit=x + cw - 8))
        fronts += c.text(x + cw / 2, y + ch / 2 + 15, AGES[i], 41, TAP_INK, 900, anchor='middle')
        veils[i] = f'M{n(x)},{n(y + ch / 2)} h{cw}'
    fronts += finger(box[3][0] + cw - 40, box[3][1] + ch - 46, 0.85)
    tl = ClickTL(1.9)
    opts = []
    for i, (x, y) in enumerate(box):
        tagx = x + cw - 40
        you = rect(x, y, cw, ch, 'none', 6, stroke=TAP, sw=10) + circ(tagx, y + 40, 27, TAP, stroke=TAP_INK, sw=4) + c.text(tagx, y + 50, '你', 28, TAP_INK, 900, anchor='middle')
        opts.append((hot(x, y, cw, ch, f'age-{i}'), [now(you), *([fade(0.8, mark_age(c, AGES[i]))] if c.goal else []), *seal_layer(c, scr.get('seal', '年龄'), 1.0)]))
    wave = ''.join(path(v, TAP, ch, dash=ck.off(0.05 + 0.13 * i)) for i, v in veils.items())
    frames = ''.join(rect(x, y, cw, ch, 'none', 6, stroke=T['INK'], sw=3.5) for x, y in box)
    c.over.append(ck.wrap(wave + frames + once(tl, fronts, opts), 'once'))
    nx = scr['_next']
    S.led(c, Y(LED_Y), nx[1], nx[0])


def mark_age(c, s):
    y = c.goal['y0'] + 142
    return rect(452, y - 24, 240, 48, '#FFFFFF') + c.text(690, y + 11, s, 30, TAP_INK, 900, anchor='end')


# ---------------------------------------------------------------- 岔路口
def fork(c, y0, scr):
    """替他选一次。选完两边都讲清楚，再记到终点的车票上。"""
    T, p, k = c.T, scr['_ph'], scr['_k']
    ink, color, INK = p.get('ink', '#FFFFFF'), p['color'], T['INK']
    Y = lambda v: y0 + v  # noqa: E731
    c.add(rect(0, y0, W, SH, color))
    c.add(path(''.join(f'M15 {v}H750' for v in range(y0 + 15, y0 + SH, 30)), ink, 2.4, cap='round', dash='0 30', op=0.15))
    lw = p.get('width', 10) + 3
    for cp in S.active_companions(c.line, scr):
        x = SPINE + cp.get('dx', 15) + 3
        c.add(path(f'M{n(x)},{y0} V{y0 + SH}', ink, 11), path(f'M{n(x)},{y0} V{y0 + SH}', cp['color'], 7))
    c.add(path(f'M{SPINE},{y0} V{y0 + SH}', ink, lw))
    if scr['_change']:
        prev = scr['_prev']['color']
        c.add(path(f'M{SPINE},{y0} V{Y(60)}', prev, lw - 4))
        c.add(rect(SPINE - 23, Y(40), 46, 96, '#FFFFFF', 23, stroke=INK, sw=4), circ(SPINE, Y(64), 11.5, prev), circ(SPINE, Y(112), 11.5, color))
    else:
        c.add(circ(SPINE, Y(88), 32, '#FFFFFF', stroke=INK, sw=4.5))
        c.add(path(f'M{SPINE},{Y(108)} V{Y(92)} M{SPINE},{Y(94)} L{SPINE - 11},{Y(74)} m-1,9 v-10 l9,4 M{SPINE},{Y(94)} L{SPINE + 11},{Y(74)} m1,9 v-10 l-9,4', INK, 5, cap='round', join='round'))
    kick = f'岔路口 {k + 1} · ' + (('换乘 ' if scr['_line'][0].isascii() else '换乘') if scr['_change'] else '') + scr['_line']
    age = scr.get('age', years_between(c.line['born'], scr['at']))
    c.add(c.text(TX, Y(82), kick, 27, ink, 900, opacity=0.86), c.text(RX, Y(82), f'{int(scr["at"])} · {age} 岁', 27, ink, 900, anchor='end', opacity=0.86))
    c.add(c.text(TX - 2, Y(154), scr['title'], c.fit(scr['title'], 64, 900, RX - TX, lo=46), ink, 900))

    # —— 处境
    ask = scr['ask']
    if len(ask) > 3:
        c.warn('岔路口的处境最多三行')
    h = 40 + 42 * len(ask)
    top = 184 + (166 - h) / 2
    c.add(rect(TX, Y(top), RX - TX, h, '#FFFFFF', 14, stroke=INK, sw=3.5))
    for i, s in enumerate(ask):
        last = i == len(ask) - 1
        c.add(c.text(TX + 24, Y(top + 46 + 42 * i), s, c.fit(s, 28, 900 if last else 600, RX - TX - 44, lo=24), INK, 900 if last else 600))

    # —— 两个站台
    bw, bh, by = 282, 350, 430
    bxs = (TX, RX - bw)
    tracks = []
    for i, o in enumerate(scr['options']):
        x, mid = bxs[i], bxs[i] + bw / 2
        d = f'M{SPINE},{Y(386)} H{n(mid - 18)} q18,0 18,18 V{Y(by + 2)}'
        tracks.append((d, mid - 18 - SPINE + 28 + by - 402))
        c.add(path(d, ink, lw - 2, op=0.55))
        c.add(rect(x + 5, Y(by + 7), bw, bh, '#000000', 14, op=0.18), rect(x, Y(by), bw, bh, '#FFFFFF', 14))
        c.add(path(f'M{n(x)},{Y(by + 48)} V{Y(by + 14)} q0,-14 14,-14 H{n(x + bw - 14)} q14,0 14,14 V{Y(by + 48)} Z', fill=INK))
        c.add(rect(x, Y(by), bw, bh, 'none', 14, stroke=INK, sw=4))
        c.add(c.text(mid, Y(by + 34), f'{i + 1} 站台', 25, '#FFFFFF', 800, anchor='middle'))
        c.add(rect(mid - 82, Y(by + 62), 164, 126, T['CARD2'], 12), group(c.icon(o['icon'], 0, 0, 0.94, still=True), mid, Y(by + 125)))
        c.add(c.text(mid, Y(by + 230), o['text'], c.fit(o['text'], 35, 900, bw - 22), INK, 900, anchor='middle', limit=x + bw - 6))
        if o.get('sub'):
            c.add(c.text(mid, Y(by + 263), o['sub'], c.fit(o['sub'], 23, 600, bw - 22), T['GRAY'], 600, anchor='middle', limit=x + bw - 6))
    c.add(circ(SPINE, Y(386), 13, '#FFFFFF', stroke=INK, sw=5))

    # —— 点之前、点之后
    tl, he, nx = ClickTL(1.9), scr['he'], scr['_next']
    btn = Y(by + 310)
    prompt = (button(c, bxs[0] + bw / 2, btn, 216, '选这班', 58, 28) + button(c, bxs[1] + bw / 2, btn, 216, '选这班', 58, 28, breathe=False)
              + c.text(W / 2 + 35, Y(850), scr.get('hint', ta(c, '点一块站牌，替他选一次')), 30, ink, 900, anchor='middle')
              + grab(c, S.led, Y(LED_Y), '选好再往下走', '请选站台', arrows=False))
    go = grab(c, S.led, Y(LED_Y), nx[1], nx[0], arrows=False)
    opts = []
    for i, o in enumerate(scr['options']):
        x, ox, same = bxs[i], bxs[1 - i], i == he
        d, ln = tracks[i]
        dash = f'{num(ln + 2, 1)} 99999'
        mine = (rect(ox - 2, Y(by - 2), bw + 4, bh + 4, color, 15, op=0.66) + rect(x, Y(by), bw, bh, 'none', 14, stroke=TAP, sw=11)
                + rect(x + 30, btn - 27, bw - 60, 54, INK, 27) + c.text(x + bw / 2, btn + 10, '你上了这班', 28, TAP, 900, anchor='middle') + go)
        hx, hy = bxs[he] + bw - 46, Y(by + 62)
        title = scr.get('same', ta(c, '你和他上了同一班')) if same else scr.get('diff', '你走了另一条路')
        fact = scr['fact'][1 - same] if isinstance(scr['fact'][0], list) else scr['fact']
        said = c.text(TX, Y(828), title, 36, ink, 900) + ''.join(c.text(TX, Y(864 + 34 * j), s, c.fit(s, 26, 700, RX - TX, lo=23), ink, 700) for j, s in enumerate(fact[:2]))
        opts.append((hot(x, Y(by), bw, bh, f'fork{k}-{i}'), [
            now(mine), draw(0, 0.45, ln, path(d, INK, 19, dash=dash) + path(d, TAP, 11, dash=dash) + circ(SPINE, Y(386), 13, TAP, stroke=INK, sw=5)),
            pop(0.5, hx, hy, circ(hx, hy, 49, '#FFFFFF') + seal(c, hx, hy, ta(c, '他选的'), 47)), fade(0.85, said), fade(1.1, mark_fork(c, k, same, o.get('mark', o['text'])))]))
    c.over.append(once(tl, prompt, opts))


# ---------------------------------------------------------------- 猜一猜
def blk_guess(c, top, b):
    """三选一猜数字。field 可选：一片圆点，猜完灭到只剩几颗。"""
    T, x0, w = c.T, TX, RX - TX
    y, a = top, []
    for s in b['ask']:
        fs = c.fit(s, 32, 900, w, lo=26)
        c.add(c.text(x0, y + 30, s, fs, c.fg, 900))
        y += 43
    f, dying = b.get('field'), ''
    y += 6 if f else 20
    ck = Clock(2.4)
    if f:
        cols, m, keep = f.get('cols', 14), f['n'], f['keep']
        px, py = w / cols, f.get('pitch', 36)
        at = lambda i: (x0 + px * (i % cols + 0.5), y + py * (i // cols + 0.5))  # noqa: E731
        live = set(range(m // 2 - keep // 2, m // 2 - keep // 2 + keep))
        c.add(path(''.join(f'M{num(at(i)[0], 1)},{num(at(i)[1], 1)}h0.1' for i in range(m)), T['RULE2'], 19, cap='round'))
        c.add(path(''.join(f'M{num(at(i)[0], 1)},{num(at(i)[1], 1)}h0.1' for i in live), T['ACCENT'], 23, cap='round'))
        c.rnd.seed(7)
        dead = [i for i in range(m) if i not in live]
        c.rnd.shuffle(dead)
        g = math.ceil(len(dead) / 12)
        dying = ''.join(path(''.join(f'M{num(at(i)[0], 1)},{num(at(i)[1], 1)}h0.1' for i in dead[j:j + g]), T['ACCENT'], 23, cap='round', dash=ck.off(0.15 + 0.1 * (j // g)))
                        for j in range(0, len(dead), g))
        y += py * math.ceil(m / cols) + 14
    k = len(b['options'])
    gap, bh = 16, 96
    bw = (w - gap * (k - 1)) / k
    tl, right, says = ClickTL(2.4), b['answer'], b.get('say') or []
    prompt, opts = '', []
    res, ry = b['result'], y + bh + 20
    # 说明够短就排在大数字右边，放不下才另起一行
    nf = c.fit(res['num'], 72, 900, 330)
    nx = x0 + c.tw(res['num'], nf, 900) + 20
    side = len(res['lines']) <= 2 and all(c.tw(t, 25, 700) <= x0 + w - 152 - nx for t in res['lines'])
    note = [(nx, ry + 62 - 34 * (len(res['lines']) - 1 - j), 25) if side else (x0, ry + 108 + 36 * j, c.fit(t, 27, 700, w, lo=23)) for j, t in enumerate(res['lines'])]
    for i, s in enumerate(b['options']):
        x = x0 + i * (bw + gap)
        c.add(rect(x, y, bw, bh, T['CARD2'], 16, stroke=T['RULE2'], sw=3), c.text(x + bw / 2, y + 60, s, c.fit(s, 34, 900, bw - 20), T['INK'], 900, anchor='middle'))
        prompt += rect(x, y + 6, bw, bh, TAP_D, 16) + rect(x, y, bw, bh, TAP, 16, stroke=TAP_INK, sw=3.5) + c.text(x + bw / 2, y + 60, s, c.fit(s, 34, 900, bw - 20), TAP_INK, 900, anchor='middle')
        say = '猜对了' if i == right else says[i] if i < len(says) else '没猜中'
        rx = x0 + right * (bw + gap)
        pick = rect(x, y, bw, bh, 'none', 16, stroke=TAP, sw=10) + rect(x + bw / 2 - 48, y - 20, 96, 36, TAP_INK, 18) + c.text(x + bw / 2, y + 6, '你猜的', 23, TAP, 900, anchor='middle')
        out = (c.text(x0, ry + 62, res['num'], nf, c.acc, 900)
               + rect(x0 + w - 138, ry + 14, 138, 48, TAP if i == right else '#FFFFFF', 24, stroke=TAP_INK, sw=3.5) + c.text(x0 + w - 69, ry + 47, say, 26, TAP_INK, 900, anchor='middle')
               + ''.join(c.text(tx, ty, t, fs, c.fg, 700) for t, (tx, ty, fs) in zip(res['lines'], note)))
        t1 = 1.35 if f else 0.5
        opts.append((hot(x, y, bw, bh, f'guess{c.screen}-{i}'), [
            now(pick), pop(t1, rx + bw - 20, y, circ(rx + bw - 20, y, 34, '#FFFFFF') + seal(c, rx + bw - 20, y, '答案', 32)), fade(t1 + 0.15, out), *seal_layer(c, b.get('seal'), t1 + 0.3)]))
    prompt += finger(x0 + w / 2 + bw / 2 - 26, y + 74, 0.8) + c.text(x0 + w / 2, ry + 66, b.get('hint', '点一个，猜完给答案'), 28, c.muted, 700, anchor='middle')
    c.over.append(ck.wrap(dying + once(tl, prompt, opts), 'once'))
    return max(ry + 72, *(v[1] + 14 for v in note)) - top


# ---------------------------------------------------------------- 你的车票
def yours(c, y0, scr):
    """最后一屏：前面点过的都记在这张票上，读者截图带走。"""
    T, g, p = c.T, c.goal, scr['_ph']
    Y = lambda v: y0 + v  # noqa: E731
    INK, GRAY = T['INK'], T['GRAY']
    c.add(path(f'M{SPINE},{y0} V{Y(40)}', p['color'], p.get('width', 10)))
    c.add(rect(PX0 + 6, Y(41), 690, 846, T['RULE2'], 18), rect(PX0, Y(34), 690, 846, '#FFFFFF', 18))
    c.add(path(f'M{PX0},{Y(108)} V{Y(52)} q0,-18 18,-18 H{PX1 - 18} q18,0 18,18 V{Y(108)} Z', fill=INK), rect(PX0, Y(34), 690, 846, 'none', 18, stroke=INK, sw=4))
    c.add(c.text(56, Y(84), scr.get('title', '你的车票'), 40, '#FFFFFF', 900), c.text(692, Y(82), scr.get('train', ''), 25, TAP, 800, anchor='end'))
    c.add(c.text(56, Y(152), '乘客', 24, GRAY, 700), c.text(118, Y(153), '你', 30, INK, 900), c.text(350, Y(152), '上车年龄', 24, GRAY, 700),
          c.text(690, Y(152), '还没登记', 25, T['GRAY3'], 700, anchor='end'))
    c.add(path(f'M50,{Y(174)} H700', T['RULE2'], 2.5, dash='7 7'))
    rows = g['forks']
    a, b = Y(ROW0 - ROW / 2), Y(ROW0 + ROW * (len(rows) - 0.5))
    c.add(path(f'M{SPINE},{n(a)} V{n(b)}', T['TRACK'], 11))
    for k, f in enumerate(rows):
        y = Y(ROW0 + ROW * k)
        c.add(circ(SPINE, y, 13, '#FFFFFF', stroke=T['GHOST'], sw=4))
        age, name = f.get('age', years_between(c.line['born'], f['at'])), f.get('short', f['title'])
        c.add(c.text(TX, y - 9, f'{int(f["at"])} · {c.ta} {age} 岁', 21, GRAY, 700), c.text(TX, y + 22, name, c.fit(name, 29, 900, 326), INK, 900))
        c.add(rect(462, y - 24, 234, 48, 'none', 24, stroke=T['GHOST'], sw=2.5, dash='7 6'), c.text(579, y + 9, '还没选', 24, T['GRAY3'], 700, anchor='middle'))
    y = b + 24
    c.add(path(f'M50,{n(y - 14)} H700', T['RULE2'], 2.5, dash='7 7'))
    for name, (x, sy, r) in g['seals'].items():
        c.add(circ(x, sy, r, 'none', stroke=T['GHOST'], sw=2.5, dash='6 5'), c.text(x, sy + 7, name, c.fit(name, 21, 700, r * 1.7, lo=18), T['GHOST'], 700, anchor='middle'))
    c.add(path(f'M50,{Y(762)} H700', T['RULE2'], 2.5, dash='7 7'))
    c.add(c.text(56, Y(798), scr.get('ask', '数一数，亮了几盏灯'), 27, INK, 900))
    k, low = len(rows), (len(rows) - 1) // 2
    if not 3 <= k <= 5:
        c.warn(f'车票上放 3 到 5 个岔路口最合适，现在有 {k} 个')
    if len(g['seals']) > 14:
        c.warn(f'车票上最多放 14 枚章，现在有 {len(g["seals"])} 枚')
    span = lambda a, b: f'{a} 盏' if a == b else f'{a}—{b} 盏'  # noqa: E731
    v = scr.get('verdicts') or [ta(c, s) for s in VERDICTS]
    tiers = [(k, k, v[0]), (low + 1, k - 1, v[1]), (1, low, v[2])]
    for i, (lo, hi, s) in enumerate([t for t in tiers if 0 < t[0] <= t[1]] + [(0, 0, v[3])]):
        x, vy = (56, 380)[i % 2], Y(833) + 33 * (i // 2)
        c.add(circ(x + 9, vy - 8, 8, TAP if hi else '#FFFFFF', stroke=INK, sw=2.5), c.text(x + 28, vy, span(lo, hi), 23, INK, 900), c.text(x + 116, vy, s, 24, GRAY, 700))
    c.add(c.text(W / 2, Y(930), scr['closing'], c.fit(scr['closing'], 36, 900, 680), INK, 900, anchor='middle'))
    c.add(c.text(W / 2, Y(972), scr.get('share', ta(c, '截图发给朋友，看看谁和他同路更多')), 25, GRAY, 700, anchor='middle'))


SCREENS = {'ages': ages, 'fork': fork, 'yours': yours}
BLOCKS = {'guess': blk_guess}
