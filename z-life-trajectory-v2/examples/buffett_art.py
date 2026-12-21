"""巴菲特长图的插画。BLOCKS 里的函数当作普通块用，SCREENS 里的函数接管整屏。"""
import math
import random

from core import EASE, IN, OUT, RX, SH, SPINE, TX, Track, circ, group, loop, loop_t, n, num, path, rect
from props import bust, cloud, floor, moon, paper_roll, pine, rays
from screens import board, count_seq, digits, led, snowball, spine

CW = RX - TX          # 插画宽 584
INK, GREEN, GOLD, BRASS = '#14211C', '#1D5A45', '#C9A24A', '#A9822F'
BRICK, RED, SLATE, CREAM = '#B5543A', '#A4442F', '#4E6E81', '#FFFDF4'
PLUM = '#7B4B6E'      # 芒格那条线
KID = dict(cloth='#4E6E81', cloth_d='#38515F', skin='#F5D3B8', skin_d='#E2B392', hair='#7A5230', style='part', collar='tee')
YOUNG = dict(cloth='#3C4F49', cloth_d='#8A5A3C', skin='#F4D3BA', skin_d='#E0B496', hair='#4E3823', style='part', collar='tie', glasses=True)
OLD = dict(cloth='#2A3B4C', cloth_d='#A4442F', skin='#F3CDB3', skin_d='#DFAF92', hair='#E6E3DB', style='part', collar='tie', glasses=True)
MUNGER = dict(cloth='#3A3440', cloth_d='#7B4B6E', skin='#F0CBB0', skin_d='#DCAC8F', hair='#D9D5CC', style='bald', collar='tie', glasses=True)


def legs(x, y, w, color='#2C3A36'):
    """站着的人的下半身，y 是腰的高度，往下 44。"""
    return path(f'M{x - w},{y - 4} H{x + w} V{y + 44} H{x + 5} V{y + 12} H{x - 5} V{y + 44} H{x - w} Z', fill=color)


def bottle(x, y, s=1.0):
    """玻璃瓶可乐，y 是瓶底。"""
    return group(path('M-5,-40 H5 V-30 Q13,-24 13,-14 V-4 Q13,0 9,0 H-9 Q-13,0 -13,-4 V-14 Q-13,-24 -5,-30 Z', INK, 2.5, fill='#7A2E20', join='round')
                 + rect(-12, -18, 24, 9, '#FFFFFF') + rect(-6.5, -45, 13, 6, GOLD, 2), x, y, tf=None if s == 1 else f'scale({num(s, 2)})')


def nickel(r=15, s='5¢', size=19):
    return circ(0, 0, r, '#D9DDD6', stroke=INK, sw=3) + f'<text y="{n(size * 0.36)}" font-size="{size}" fill="{INK}" font-weight="900" text-anchor="middle">{s}</text>'


# ---------------------------------------------------------------- 六岁，挨家卖可乐
def cola(c, top, b):
    H = b.get('height', 304)
    tl = c.timeline(9)
    a = [rect(0, 0, CW, H, '#F6E6BC', 18), circ(70, 62, 27, '#F2C25C'), cloud(196, 52, 0.62, '#FFF8E4'), rect(0, 196, CW, 40, '#A9B87F'), floor(CW, 232, H, '#D9CBA6'),
         path('M0,268 H584', '#C7B68C', 3, dash='34 20')]
    homes = [(22, '#E9D7B4', '#8A5A3C', SLATE), (212, '#D7E0D3', '#3E5A4C', BRICK), (402, '#EED2BE', '#6B4A3A', GREEN)]
    seq, cents = [(0, 0)], 0
    for i, (x, wall, roof, door) in enumerate(homes):
        t = 0.5 + 1.7 * i
        a += [rect(x + 6, 132, 150, 90, wall), path(f'M{x - 8},138 L{x + 81},86 L{x + 170},138 Z', fill=roof), rect(x + 22, 154, 40, 34, '#FFF3C4', 3, stroke=roof, sw=5),
              path(f'M{x + 42},154 v34', roof, 3.5), rect(x + 98, 152, 42, 70, door, 3), circ(x + 132, 190, 3.5, GOLD), rect(x + 90, 220, 58, 8, '#B9AA85', 2)]
        a.append(rect(x + 98, 152, 42, 70, '#FFE9A8', 3, tl.anim('opacity', [(0, 0), (t, 0), (t + 0.15, 1), (t + 1.3, 1), (t + 1.5, 0)]), op=0))
        for j in range(2):
            tj = t + 0.35 + 0.42 * j
            cents += 5
            seq.append((tj, cents))
            a.append(group(tl.anim('opacity', [(0, 0), (tj, 0), (tj + 0.1, 1), (tl.end - 0.4, 1), (tl.end - 0.1, 0)]) + bottle(0, 0, 0.86), x + 106 + 26 * j, 222))
            a.append(group(group(tl.move('translate', [(0, '0 0'), (tj, '0 0'), (tj + 0.45, '-52 26', OUT)]) + tl.anim('opacity', [(0, 0), (tj, 0), (tj + 0.05, 1), (tj + 0.45, 1), (tj + 0.6, 0)])
                                 + nickel(14, '5', 20), op=0), x + 112, 186))
    # 男孩一家一家走
    xs = [44, 234, 424]
    walk = [(0, f'{xs[0] - xs[2]} 0')]
    for i in range(3):
        t = 0.5 + 1.7 * i
        walk += [(t - 0.1, f'{xs[i] - xs[2]} 0', EASE if i else None), (t + 1.2, f'{xs[i] - xs[2]} 0')]
    walk = [(p[0], p[1]) if len(p) < 3 or p[2] is None else p for p in walk]
    boy = legs(0, 0, 22, '#6B4A3A') + bust(0, 0, KID, dur=1.7, swing=4, s=0.66) + rect(-29, -13, 58, 27, '#A9744C', 4, stroke=INK, sw=3) + path('M-29,0 h58', INK, 2.5)
    a.append(group(group(tl.move('translate', walk) + boy), xs[2], H - 54))
    # 收钱
    a.append(rect(392, 18, 172, 60, CREAM, 10, stroke=INK, sw=3) + c.label(406, 57, '收到', 23, '#5C6A62', 700, 'start') + digits(c, tl, 506, 61, 38, BRICK, seq) + c.label(512, 57, '美分', 21, INK, 800, 'start'))
    c.add(group(''.join(a), TX, top))
    c.story(6.0)
    return H


# ---------------------------------------------------------------- 住院时给修女按指纹（左边字，右边图）
def nuns(c, top, b):
    tl = c.timeline(8)
    H = 208
    x0 = RX - 226
    c.add(c.text(TX, top + 23, b['year'], 27, c.pt, 800, ls=0.5))
    y = top + 33
    for s in b['title']:
        c.add(c.text(TX, y + 34, s, 34, c.fg, 900, limit=x0 - 6))
        y += 45
    for s in b['lines']:
        c.add(c.text(TX, y + 28, s, 26, c.muted, 500, limit=x0 - 6))
        y += 36
    a = [rect(0, 0, 226, H, '#DCE7E1', 16), rect(24, 16, 64, 52, '#A9CBD0', 4, stroke='#FFFFFF', sw=6), path('M56,16 v52', '#FFFFFF', 5), path('M190,18 v34 M173,35 h34', '#FFFFFF', 11)]

    def nun(x, yy, s, cloth='#2B3A44'):
        body = (path('M-38,-54 Q-46,-162 0,-163 Q46,-162 38,-54 Z', fill=cloth) + circ(0, -110, 33, '#FFFFFF')
                + bust(0, 0, 'woman', swing=0, arms=False, cloth=cloth, cloth_d='#FFFFFF', style='short', hair='#FFFFFF'))
        veil = path('M-40,-50 Q-50,-164 0,-165 Q50,-164 40,-50 L27,-66 Q38,-138 0,-141 Q-38,-138 -27,-66 Z', fill=cloth) + path('M0,-44 v26 M-8,-35 h16', GOLD, 5)
        return group(group(loop_t('rotate', '-1.6;1.6;-1.6', 3.6 + x * 0.006) + body + veil), x, yy, tf=f'scale({num(s, 2)})')
    a += [nun(166, 148, 0.74, '#3D4F5A'), nun(74, 156, 0.86)]
    a += [path(f'M0,146 H226 V{H - 16} q0,16 -16,16 H16 q-16,0 -16,-16 Z', fill='#8FAEA3'), path('M0,146 H226 V154 H0 Z', fill='#B3CBC2')]
    whorl = path('M-10,13 V1 Q-10,-11 0,-11 Q10,-11 10,1 V13 M-4.5,14 V2 Q-4.5,-5 0,-5 Q4.5,-5 4.5,2 V14 M-15.5,8 V0 Q-15.5,-17 0,-17 Q15.5,-17 15.5,0 V8', INK, 2.6, cap='round')
    for i in range(3):
        a.append(tl.pop(46 + 67 * i, 170, 0.8 + 0.9 * i, group(rect(-27, -31, 54, 62, CREAM, 5, stroke=INK, sw=3) + whorl, tf=f'rotate({[-7, 3, 8][i]})')))
    c.add(group(''.join(a), x0, top))
    c.marker(SPINE, top + 14)
    c.story(4.2)
    return max(H, y - top)


# ---------------------------------------------------------------- 理发店里的弹珠机
def pinball(c, top, b):
    H = b.get('height', 372)
    tl = c.timeline(8)
    fy = H - 66
    a = [rect(0, 0, CW, H, '#EADFC4', 18), rect(0, 196, CW, fy - 196, '#CDDAD2'), path(''.join(f'M{x},196 V{fy} ' for x in range(38, CW, 38)).strip(), '#B7C9BF', 2.5), rect(0, 190, CW, 10, '#8FA79B'), floor(CW, fy, H, '#8A6F4E')]
    # 三色柱
    a += [rect(24, 52, 34, 118, '#FFFFFF', 4, stroke=INK, sw=3), path('M41,54 V168', BRICK, 28, dash='13 35', inner=loop('stroke-dashoffset', '0;-48', 1.8)),
          path('M41,54 V168', SLATE, 28, dash='13 35', inner=loop('stroke-dashoffset', '24;-24', 1.8)), rect(18, 34, 46, 22, GOLD, 8, stroke=INK, sw=3), rect(18, 166, 46, 18, GOLD, 7, stroke=INK, sw=3)]
    # 镜子、理发师和顾客
    a += [rect(86, 34, 184, 128, '#BFD6D4', 10, stroke='#8A5A3C', sw=8), path('M108,140 L176,54 M140,146 L214,54', '#FFFFFF', 7, op=0.55, cap='round')]
    a += [bust(216, 236, 'suit', dur=3.0, swing=3, s=0.92, cloth='#F4F1E6', cloth_d='#8FA79B', hair='#3A2A1C', collar='shirt', arms=False),
          rect(98, 222, 104, 96, '#7A2E20', 16), rect(112, 196, 76, 50, '#8E3E29', 12), bust(150, 300, 'curl', dur=4.4, swing=1.5, s=0.98, cloth='#FFFFFF', cloth_d='#D6DCD4', hair='#6B4A2E', arms=False),
          path('M94,300 H206 V322 H94 Z', fill='#5C2A1E'), rect(142, 322, 16, fy - 312, '#8C948E'), rect(116, fy + 8, 68, 10, '#5F6863', 5)]
    a.append(group(group(loop_t('translate', '0 0;-13 5;0 0', 0.9) + path('M0,0 L-24,-9 M0,0 L-24,9', '#5F6863', 5, cap='round') + circ(6, -7, 7, 'none', stroke=INK, sw=4) + circ(6, 7, 7, 'none', stroke=INK, sw=4)), 194, 172))
    # 弹珠机
    a += [path(f'M334,300 V{fy + 20} M528,300 V{fy + 20}', '#5C3B26', 13, cap='round'), rect(316, 22, 230, 88, INK, 12), rect(326, 32, 210, 68, GREEN, 7)]
    a += [c.label(431, 78, '5 美分一局', 32, '#FFE2A0', 900)]
    for i in range(10):
        a.append(circ(330 + 22.4 * i, 22, 5.5, '#FFD766', loop('opacity', '1;0.2;1', 1.0, (i % 2) * 0.5)))
    a += [path('M326,110 H536 L552,318 H310 Z', INK, 5, fill='#8A5A3C', join='round'), path('M338,120 H524 L537,304 H325 Z', fill='#F3E3B0')]
    hits = [(392, 182, 1.1, BRICK), (470, 156, 1.75, SLATE), (430, 218, 2.5, GREEN), (486, 226, 3.1, BRASS)]
    for x, y, t, col in hits:
        a.append(circ(x, y, 25, col, tl.anim('opacity', [(0, 0), (t, 0), (t + 0.04, 0.55), (t + 0.4, 0)]), op=0))
        a.append(circ(x, y, 18, '#FFFFFF', stroke=col, sw=7) + circ(x, y, 6, col))
    a.append(path('M352,250 L372,274 M510,250 L490,274', '#8C948E', 7, cap='round'))
    for x, sg, t in ((384, 1, 3.9), (478, -1, 5.0)):
        a.append(group(group(tl.move('rotate', [(0, 0), (t - 0.05, 0), (t + 0.05, -46 * sg), (t + 0.3, 0)]) + path(f'M0,0 L{34 * sg},13', BRICK, 11, cap='round')), x, 278))
    way = [(0.4, 517, 292), (0.75, 512, 134), (1.1, 404, 158), (1.4, 356, 200), (1.75, 454, 170), (2.05, 510, 190), (2.5, 446, 204), (2.8, 408, 246), (3.1, 474, 212), (3.4, 430, 256), (3.9, 408, 272), (4.4, 366, 140), (5.0, 460, 274), (5.5, 420, 132), (6.2, 431, 246), (6.6, 431, 296)]
    bx, by = 431, 246
    a.append(group(group(tl.move('translate', [(t, f'{x - bx} {y - by}') for t, x, y in way[:-1]]) + circ(0, 0, 9, '#C9D0CB', stroke=INK, sw=3) + circ(-3, -3, 2.6, '#FFFFFF')), bx, by))
    a.append(group(rect(-82, -22, 164, 44, CREAM, 7, stroke=INK, sw=3) + c.label(0, 9, b['tag'], 25, BRICK, 900), 326, 122, tf='rotate(-6)'))
    # 一台变三台
    for i in range(3):
        a.append(tl.pop(372 + 62 * i, fy + 38, 1.2 + 1.5 * i, rect(-24, -19, 48, 38, INK, 7) + rect(-18, -13, 36, 11, GOLD, 3) + circ(-9, 9, 4.5, BRICK) + circ(8, 7, 4.5, '#FFFFFF')))
    a.append(c.label(332, fy + 47, b['grow'], 25, '#FFF3D0', 800, 'end'))
    c.add(group(''.join(a), TX, top))
    c.story(5.4)
    return H


# ---------------------------------------------------------------- 整屏：周六敲 GEICO 的门
def knock(c, y0, scr, tl):
    T, d = c.T, scr['data']
    Y = lambda v: y0 + v  # noqa: E731
    spine(c, Y(0), Y(SH), c.pc, c.ph.get('width', 10))
    bx, bw, by, gy = 140, 540, 290, 690
    c.add(path(f'M{bx + 170},{Y(by)} V{Y(256)} M{bx + bw - 170},{Y(by)} V{Y(256)}', '#3A4C4C', 7), rect(bx + 146, Y(236), bw - 292, 46, '#0C1713', 8, stroke='#3A4C4C', sw=3),
          c.label(bx + bw / 2, Y(271), d['sign'], 34, T['DACCENT'], 900))
    c.add(rect(bx, Y(by), bw, gy - by, '#22342F', 4), rect(bx - 12, Y(by - 6), bw + 24, 14, '#30463F', 3))
    lit = (5, 1)
    for r in range(5):
        for k in range(7):
            x, y = bx + 27 + 73 * k, by + 24 + 59 * r
            if (k, r) != lit:
                c.add(rect(x, Y(y), 46, 40, '#16231F', 3))
    lx, ly = bx + 27 + 73 * lit[0], by + 24 + 59 * lit[1]
    c.add(rect(lx - 9, Y(ly - 9), 64, 58, '#FFD98A', 8, loop('opacity', '0.16;0.32;0.16', 2.6), op=0.26), rect(lx, Y(ly), 46, 40, '#FFD98A', 3))
    c.add(group(bust(0, 0, 'suit', dur=3.2, swing=5, s=0.23, arms=False, cloth='#3B3128', skin='#3B3128', skin_d='#3B3128', hair='#3B3128', cloth_d='#3B3128', collar='tee') + rect(-16, -5, 32, 6, '#8A5A3C'), lx + 23, Y(ly + 40)))
    # 地面、门
    c.add(rect(60, Y(gy), 660, 10, '#30463F', 4))
    spine(c, Y(gy - 6), Y(gy + 16), c.pc, c.ph.get('width', 10))
    dx, t1 = bx + bw / 2, 2.4
    c.add(rect(dx - 58, Y(598), 116, 92, '#30463F', 5))
    c.add(tl.show(t1, path(f'M{dx - 42},{Y(gy)} H{dx + 42} L{dx + 96},{Y(gy + 10)} H{dx - 118} Z', fill='#FFD98A', op=0.8) + rect(dx - 44, Y(608), 88, 82, '#FFE3A3')
                  + group(legs(0, 0, 16, '#4A3A2A') + bust(0, 0, 'old', swing=3, s=0.4, cloth='#5C6E62', collar='tee', cloth_d='#43524A', arms=False), dx + 12, Y(664), tf='scale(0.62)'), 0.2))
    c.add(rect(dx - 44, Y(608), 44, 82, '#7A4A30', 2, tl.anim('width', [(0, 88), (t1, 88), (t1 + 0.4, 14, EASE), (tl.end - 0.4, 14), (tl.end - 0.1, 88)]), stroke='#54301D', sw=3).replace('width="44"', 'width="14"', 1))
    # 敲门的年轻人
    px = dx - 78
    for i in range(3):
        t = 0.5 + 0.55 * i
        c.add(circ(dx - 40, Y(642), 8, 'none', tl.anim('r', [(0, 8), (t, 8), (t + 0.5, 42, OUT)]) + tl.anim('opacity', [(0, 0), (t - 0.01, 0), (t, 0.95), (t + 0.5, 0)]), stroke='#FFFFFF', sw=4, op=0))
    c.add(group(legs(0, 0, 24, '#4A3A2A') + bust(0, 0, YOUNG, dur=2.6, swing=3, s=0.68, arms=False, cloth='#9C6B45', cloth_d='#5B3B24')
                + group(tl.move('rotate', [(0, 0), (0.42, 0), (0.5, 16), (0.7, 0), (0.97, 0), (1.05, 16), (1.25, 0), (1.52, 0), (1.6, 16), (1.8, 0)]) + path('M30,-26 L46,-44', '#7F5536', 13, cap='round') + circ(49, -48, 7.5, '#F4D3BA')), px, Y(646)))
    # 聊了几个小时
    t2 = 3.1
    hx, hy = lx - 128, ly - 6
    c.add(tl.show(t2, path(f'M{hx - 88},{Y(hy - 26)} q0,-12 12,-12 h156 q12,0 12,12 v14 l26,14 l-26,8 v18 q0,12 -12,12 h-156 q-12,0 -12,-12 Z', fill='#FFFDF4')
                  + c.label(hx - 74, Y(hy + 11), '聊了', 27, '#33443D', 800, 'start') + c.label(hx + 80, Y(hy + 11), '小时', 27, '#33443D', 800, 'end'), 0.2))
    c.add(tl.show(t2, digits(c, tl, hx + 13, Y(hy + 15), 40, BRICK, [(0, 1), (t2 + 0.5, 2), (t2 + 1.0, 3), (t2 + 1.5, 4)]), 0.2))
    c.story(t2 + 3.0)
    board(c, y0, scr)
    s = d['stop']
    c.marker(SPINE, Y(750))
    c.add(c.text(TX, Y(762), s['title'], c.fit(s['title'], 34, 900, CW), c.fg, 900))
    for i, q in enumerate(s['lines']):
        c.add(c.text(TX, Y(804 + 37 * i), q, c.fit(q, 26, 500, CW), c.muted, 500))
    led(c, Y(918), scr['_next'][1], scr['_next'][0])


# ---------------------------------------------------------------- 13 年对道指
def duel(c, top, b):
    ours, dow = b['ours'], b['dow']
    k = len(ours)
    H = b.get('height', 356)
    tl = c.timeline(10)
    y = top
    c.add(c.text(TX, y + 28, b['title'], 28, c.fg, 800))
    lx = RX
    for s, col in ((b['names'][1], '#A9B5AE'), (b['names'][0], c.pc)):
        w = c.tw(s, 23, 700)
        c.add(c.text(lx, y + 27, s, 23, c.muted, 700, anchor='end'), rect(lx - w - 26, y + 10, 18, 18, col, 4))
        lx -= w + 44
    y += 52
    up, dn = max(ours + dow), -min(ours + dow)
    room = H - 52 - 28 - 34          # 顶上留数字，底下留年份
    sc = room / (up + dn)
    base = y + 28 + up * sc
    gw = CW / k
    bw = 17
    c.add(path(f'M{TX},{n(base)} H{RX}', c.fg, 3))
    for i, (v, u) in enumerate(zip(ours, dow)):
        cx = TX + gw * (i + 0.5)
        t = 0.5 + 0.32 * i
        for val, x, col in ((v, cx - 10, c.pc), (u, cx + 10, '#A9B5AE' if u >= 0 else RED)):
            ln = abs(val) * sc
            c.add(path(f'M{n(x)},{n(base)} V{n(base - val * sc)}', col, bw, dash=f'{ln:.1f} {ln + 4:.1f}', inner=tl.grow(t, t + 0.35, ln, OUT)))
        c.add(tl.show(t + 0.25, c.text(cx - 7, base - v * sc - 9, str(round(v)), 23, c.pt, 900, anchor='middle', limit=RX + 10), 0.15))
        c.add(c.text(cx, y + 28 + room + 27, str(b['from'] + i)[2:], 21, c.muted, 700, anchor='middle', limit=RX + 10))
    c.story(0.5 + 0.32 * k + 1.6)
    return H


# ---------------------------------------------------------------- 住了一辈子的房子
def house(c, top, b):
    H = b.get('height', 356)
    tl = c.timeline(12)
    T = tl.end
    gy = 262
    a = [rect(0, 0, CW, H, '#BFDCE0', 18), cloud(424, 66, 0.8), cloud(262, 104, 0.5, op=0.8)]
    a.append(rect(0, 0, CW, H, '#1E2F4A', 18, loop('opacity', '0;0;0.92;0.92;0', 3.0, times='0;0.3;0.5;0.85;1'), op=0))
    # 太阳和月亮轮流走
    a.append(group(group(loop_t('translate', '-230 120;-60 0;130 0;250 120;250 120', 3.0, times='0;0.16;0.32;0.48;1') + loop('opacity', '0;1;1;0;0', 3.0, times='0;0.1;0.38;0.46;1') + circ(0, 0, 25, '#F6C75A')), 330, 52))
    a.append(group(group(loop_t('translate', '-230 120;-230 120;-40 0;110 0;250 120', 3.0, times='0;0.48;0.64;0.82;1') + loop('opacity', '0;0;1;1;0', 3.0, times='0;0.48;0.6;0.88;1') + moon(0, 0, 21), op=0), 330, 52))
    # 草地跟着四季换颜色
    grass = '#9DB87A;#C2B45E;#F2F5F0;#9DB87A'
    a.append(path(f'M0,{gy} H{CW} V{H - 18} q0,18 -18,18 H18 q-18,0 -18,-18 Z', fill='#9DB87A', inner=loop('fill', grass, 4.0)))
    # 树一年年长大
    crown = path('M0,-40 Q-44,-38 -44,-74 Q-60,-112 -22,-124 Q0,-152 26,-124 Q62,-110 44,-74 Q42,-38 0,-40 Z', fill='#5E8C61', inner=loop('fill', '#5E8C61;#C98A3B;#E6ECE6;#5E8C61', 4.0))
    for x, s0, s1 in ((74, 0.32, 1.2), (520, 0.22, 1.0)):
        a.append(group(group(tl.move('scale', [(0, num(s0, 2)), (0.5, num(s0, 2)), (8.4, num(s1, 2)), (T - 0.5, num(s1, 2)), (T - 0.1, num(s0, 2))]) + rect(-7, -60, 14, 62, '#7A5236') + crown, tf=f'scale({s1})'), x, gy + 14))
    # 房子
    glow = loop('fill', '#8FB0B4;#8FB0B4;#FFE3A0;#FFE3A0;#8FB0B4', 3.0, times='0;0.36;0.5;0.86;1')
    a += [rect(402, 96, 28, 60, '#8E4E3C'), path('M150,168 L196,104 H414 L460,168 Z', fill='#51483F'), rect(164, 166, 282, gy - 152, '#DDD0B4'), path('M164,166 H446 V176 H164 Z', fill='#C6B896'),
          path('M246,128 L282,92 L318,128 Z', fill='#3F3831'), rect(256, 126, 52, 40, '#DDD0B4'), rect(268, 132, 28, 28, '#8FB0B4', 2, glow, stroke='#FFFFFF', sw=4)]
    for x in (184, 240, 344, 400):
        a.append(rect(x, 192, 30, 40, '#8FB0B4', 2, glow, stroke='#FFFFFF', sw=4.5))
    a += [rect(289, 200, 36, 76, GREEN, 3, stroke='#FFFFFF', sw=4), circ(318, 240, 3, GOLD), path(f'M286,276 H328 L372,{H} H250 Z', fill='#E0D8C6')]
    # 价签和年份
    a.append(path('M414,290 V340', '#7A5236', 8) + rect(328, 256, 172, 54, CREAM, 7, stroke=INK, sw=3) + c.label(414, 292, b['price'], 27, BRICK, 900))
    seq = [(0, 1958)] + [(0.5 + 7.9 * i / 34, 1958 + 2 * i) for i in range(1, 35)]
    a.append(rect(22, 20, 156, 66, INK, 10) + digits(c, tl, 160, 70, 50, '#FFD98A', seq))
    c.add(group(''.join(a), TX, top))
    c.story(9.4)
    return H


# ---------------------------------------------------------------- 差一年擦肩，十八年后碰上
def meet(c, top, b):
    H = b.get('height', 408)
    tl = c.timeline(10)
    a = []
    ph, pw = 190, 284
    for i, (x, year, who, t) in enumerate(((0, b['years'][0], dict(MUNGER, hair='#4A3524', style='part', cloth='#E9E4D6', cloth_d='#B9B39F', collar='shirt'), 0.4),
                                           (300, b['years'][1], dict(KID, glasses=True, cloth='#E9E4D6', cloth_d='#B9B39F', collar='shirt'), 2.0))):
        g = [rect(0, 0, pw, ph, '#E8D3A2', 14), rect(14, 58, pw - 28, 9, '#A9744C'), rect(14, 104, pw - 28, 9, '#A9744C')]
        rnd = random.Random(5)
        for r, yy in enumerate((58, 104)):
            for k in range(9):
                w, h = 18, rnd.choice([20, 24, 28])
                g.append(rect(24 + 27.5 * k, yy - h, w, h, [BRICK, GREEN, GOLD, SLATE, '#8A5A3C'][(k * 2 + r) % 5], 3))
        g.append(rect(0, 148, pw, ph - 164, '#8A5A3C') + path(f'M0,148 H{pw} V{ph - 14} q0,14 -14,14 H14 q-14,0 -14,-14 Z', fill='#8A5A3C') + rect(0, 146, pw, 9, '#B07B52'))
        person = bust(178, 148, who, dur=3.4 + i, swing=3, s=0.86 if i == 0 else 0.74)
        g.append(tl.show(t, person, 0.3))
        g.append(rect(26, 120, 46, 27, '#D9DDD6', 5, stroke=INK, sw=3) + path('M49,120 v-10 M32,110 h34', INK, 4, cap='round'))
        g.append(rect(12, 12, 116, 38, INK, 8) + c.label(70, 40, year, 25, '#FFD98A', 800) + c.label(142, 181, b['names'][i], 24, '#FFF3D0', 800))
        a.append(group(''.join(g), x, 0))
    # 两条线：靠近、岔开、汇合
    knots = [(ph, 150), (214, 44), (274, 160), (352, 0)]

    def off(y):
        for (y1, d1), (y2, d2) in zip(knots, knots[1:]):
            if y <= y2:
                f = (y - y1) / (y2 - y1)
                return d1 + (d2 - d1) * (1 - math.cos(math.pi * f)) / 2
        return 0
    ys = [ph + (352 - ph) * i / 34 for i in range(35)]
    bar = SPINE + 15 - TX
    pa = 'M' + ' L'.join(f'{n(292 - off(y))},{n(y)}' for y in ys)
    pb = 'M' + ' L'.join(f'{n(292 + off(y))},{n(y)}' for y in ys)
    foot = c.y0 + SH - top
    a.append(path(f'M292,352 H{bar + 14} Q{bar},352 {bar},366 V{n(foot)}', PLUM, 7) + path(f'M292,352 H{SPINE - TX}', c.pc, 9))
    for d, col, t in ((pa, PLUM, 2.8), (pb, c.pc, 2.8)):
        tr = Track(d)
        ln = tr.total
        a.append(path(d, col, 9, cap='round', join='round', dash=f'{ln:.0f} {ln + 6:.0f}', inner=tl.grow(t, t + 3.2, ln, (0, 0, 1, 1))))
    a.append(c.label(292, 287, b['miss'], 26, c.T['GRAY'], 800))
    a.append(circ(292, 352, 16, 'none', tl.anim('r', [(0, 16), (6.0, 16), (6.8, 62, OUT)]) + tl.anim('opacity', [(0, 0), (5.99, 0), (6.0, 0.9), (6.8, 0)]), stroke=PLUM, sw=6, op=0))
    a.append(circ(292, 352, 17, '#FFFFFF', stroke=INK, sw=6) + circ(292, 352, 6.5, PLUM))
    a.append(c.label(322, 362, b['met'], 28, INK, 900, 'start'))
    c.add(group(''.join(a), TX, top))
    c.story(7.4)
    return H - 22


# ---------------------------------------------------------------- 少给了 1/8 美元
def eighth(c, top, b):
    H = b.get('height', 350)
    tl = c.timeline(9)
    a = [rect(0, 0, CW, H, '#E6DDC6', 18), floor(CW, 296, H, '#B9A47C')]
    # 工厂
    fx = 316
    a += [rect(fx + 178, 74, 30, 150, '#8E4E3C'), rect(fx + 172, 66, 42, 13, '#6E382A', 3)]
    for i in range(3):
        a.append(circ(fx + 193, 56, 13, '#A9ADA4', loop('r', '8;20', 3.6, i * 1.2) + loop_t('translate', '0 0;-34 -34', 3.6, i * 1.2) + loop('opacity', '0;0.75;0', 3.6, i * 1.2), op=0.2))
    a.append(path(f'M{fx},296 V168 L{fx + 56},136 V168 L{fx + 112},136 V168 L{fx + 168},136 V168 H{fx + 246} V296 Z', fill='#B5674E'))
    for i in range(5):
        a.append(rect(fx + 16 + 46 * i, 232, 30, 30, '#F6DE9C' if i % 2 else '#7E8D86', 3, loop('opacity', '1;0.6;1', 2.4 + i * 0.4)))
    a.append(rect(fx + 14, 180, 218, 40, INK, 6) + c.label(fx + 123, 209, b['mill'], 26, '#FFE2A0', 900))
    # 信封和信
    ex, ey, ew, eh = 26, 168, 250, 150
    a.append(rect(ex, ey, ew, eh, '#CDB98C', 8, stroke=INK, sw=3))
    paper = (rect(0, 0, 214, 176, CREAM, 5, stroke=INK, sw=3) + c.label(18, 36, b['said'][0], 23, '#5C6A62', 700, 'start') + c.label(196, 38, b['said'][1], 32, '#5C6A62', 900, 'end')
             + path('M18,54 H196', '#D9CFB4', 2.5) + c.label(18, 82, b['wrote'][0], 23, '#5C6A62', 700, 'start') + c.label(196, 126, b['wrote'][1], 46, RED, 900, 'end'))
    a.append(group(group(tl.move('translate', [(0, '0 132'), (0.6, '0 132'), (1.5, '0 0', OUT), (tl.end - 0.5, '0 0'), (tl.end - 0.1, '0 132')]) + paper), ex + 18, 34))
    a.append(path(f'M{ex},{ey + 2} L{ex + ew / 2},{ey + 84} L{ex + ew},{ey + 2} V{ey + eh - 8} q0,8 -8,8 H{ex + 8} q-8,0 -8,-8 Z', INK, 3, fill='#E4D3A6', join='round'))
    a.append(path(f'M{ex + 2},{ey + eh - 3} L{ex + 96},{ey + 66} M{ex + ew - 2},{ey + eh - 3} L{ex + ew - 96},{ey + 66}', INK, 2.5))
    a.append(tl.pop(ex + ew / 2, ey + 112, 2.0, rect(-88, -24, 176, 48, RED, 24, stroke='#FFFFFF', sw=3) + c.label(0, 10, b['gap'], 28, '#FFFFFF', 900)))
    # 旗子升起来
    a.append(path(f'M{fx + 26},168 V46', INK, 6, cap='round'))
    a.append(group(group(tl.move('translate', [(0, '0 74'), (3.4, '0 74'), (4.5, '0 0', OUT), (tl.end - 0.5, '0 0'), (tl.end - 0.1, '0 74')]) + tl.anim('opacity', [(0, 0), (3.3, 0), (3.4, 1), (tl.end - 0.4, 1), (tl.end - 0.1, 0)])
                         + path('M0,0 H118 L104,23 L118,46 H0 Z', fill=GREEN) + c.label(52, 33, b['flag'], 27, '#FFFFFF', 900)), fx + 29, 48))
    c.add(group(''.join(a), TX, top))
    c.story(5.8)
    return H


# ---------------------------------------------------------------- 一盒巧克力
def chocolate(c, top, b):
    H = b.get('height', 346)
    tl = c.timeline(10)
    a = [rect(0, 0, CW, H, '#EFE4CC', 18)]
    bx, by, cell = 214, 22, 43

    def bonbon(k, s=1.0):
        col, hi = [('#5A3420', '#8A5A3C'), ('#7A4A2C', '#B07B52'), ('#3F2417', '#6E4630')][k % 3]
        shape = [circ(0, 0, 16, col), rect(-15, -15, 30, 30, col, 8), path('M0,-17 Q18,-15 17,2 Q14,17 0,17 Q-14,17 -17,2 Q-18,-15 0,-17 Z', fill=col)][k % 3]
        deco = [path('M-8,-3 q4,-8 8,0 q4,8 8,0', hi, 3.4, cap='round'), path('M-9,-7 L9,7 M-9,3 L3,11', hi, 3, cap='round'), circ(-3, -5, 4.5, hi)][k % 3]
        return group(shape + deco, tf=None if s == 1 else f'scale({num(s, 2)})')
    a += [rect(bx - 14, by - 10, cell * 8 + 28, cell * 6 + 20, '#FFFFFF', 12, stroke=GOLD, sw=6), rect(bx - 4, by, cell * 8 + 8, cell * 6, '#F3E7CF', 6)]
    a.append(path(''.join(f'M{n(bx + cell * i)},{by} v{cell * 6} ' for i in range(1, 8)) + ' '.join(f'M{bx - 4},{n(by + cell * j)} h{cell * 8 + 8}' for j in range(1, 6)), '#DCCBA6', 2))
    for i in range(48):
        r, k = divmod(i, 8)
        t = 1.4 + 3.6 * i / 47
        ani = tl.anim('opacity', [(0, 0), (t, 0), (t + 0.08, 1), (tl.end - 0.4, 1), (tl.end - 0.1, 0)])
        cx, cy = bx + cell * (k + 0.5), by + cell * (r + 0.5)
        if i < 47:
            a.append(group(ani + bonbon((i * 5 + r) % 3), n(cx), n(cy)))
        else:   # 最后那半颗
            a.append(group(ani + path('M-14,-15 H1 L-3,-6 L2,2 L-3,10 L1,15 H-14 Z', fill='#7A4A2C', join='round'), n(cx), n(cy)))
    a += [group(group(loop_t('scale', '1;1.07;1', 2.2, splines='0.4 0 0.6 1;0.4 0 0.6 1', times='0;0.5;1') + bonbon(0, 3.0)), 96, 128),
          path('M166,146 h20', INK, 5, cap='round') + path('M180,136 l12,10 l-12,10', INK, 5, cap='round', join='round')]
    for x, (s1, s2) in ((96, b['put']), (bx + cell * 4, b['got'])):
        a.append(c.label(x, 252 if x < 200 else 327, s1, 26 if x < 200 else 28, INK if x < 200 else GREEN, 900))
        if s2:
            a.append(c.label(x, 288, s2, 25, BRICK, 800))
    c.add(group(''.join(a), TX, top))
    c.story(6.4)
    return H


# ---------------------------------------------------------------- 三扇门
def doors(c, top, b):
    tl = c.timeline(10)
    rh = b.get('row', 212)
    for i, it in enumerate(b['rows']):
        y = top + rh * i
        t = 0.5 + 1.7 * i
        g = []
        for side, x in ((0, 0), (1, 434)):
            on = side == 1
            g.append(rect(x, 0, 150, 168, ['#F0E3C2', '#D2E3D8'][side], 14, stroke=INK if on else None, sw=3 if on else None))
        g.append(PICS[it['pic'][0]](c, tl, 75, 0, t))
        g.append(tl.show(t + 1.0, PICS[it['pic'][1]](c, tl, 509, 0, t), 0.3))
        for x, s, col in ((0, it['years'][0], '#8A6A1C'), (434, it['years'][1], GREEN)):
            g.append(rect(x, 0, 78, 36, col, 9) + c.label(x + 39, 27, s, 25, '#FFFFFF', 900))
        # 中间：多少年后
        g.append(path('M170,96 H404', c.T['RULE'], 6, cap='round') + path('M170,96 H404', GREEN, 6, cap='round', dash='234 240', inner=tl.grow(t + 0.1, t + 1.0, 234)) + path('M398,86 l12,10 l-12,10', GREEN, 6, cap='round', join='round'))
        g.append(tl.show(t + 0.7, c.label(290, 70, it['gap'], 44, GREEN, 900), 0.2))
        for j, s in enumerate(it['lines']):
            g.append(c.label(290, 134 + 34 * j, s, c.fit(s, 25, 700, 262, lo=22), INK if j else c.T['GRAY'], 700))
        c.add(group(''.join(g), TX, y))
        c.marker(SPINE, y + 84)
    c.story(0.5 + 1.7 * 3 + 1.6)
    return rh * len(b['rows']) - (rh - 168)


def pic_bottle(c, tl, x, y, t):
    return bottle(x, 152, 2.3)


def pic_bottles(c, tl, x, y, t):
    return ''.join(bottle(x - 45 + 30 * k, 98 + 56 * r, 1.1) for r in range(2) for k in range(4))


def pic_roll(c, tl, x, y, t):
    return bust(x, 160, KID, dur=2.4, swing=4, s=0.68, arms=False) + group(group(loop_t('rotate', '-24;18;-24', 1.6) + paper_roll(1.15)), x + 42, 116)


def pic_paper(c, tl, x, y, t):
    return (rect(x - 56, 46, 112, 110, CREAM, 4, stroke=INK, sw=3) + c.label(x, 72, '邮报', 24, INK, 900) + path(f'M{x - 46},82 h92', INK, 2.5) + rect(x - 46, 90, 42, 34, SLATE, 2)
            + path(f'M{x + 4},94 h42 M{x + 4},104 h42 M{x + 4},114 h42 M{x + 4},124 h34 M{x - 46},134 h92 M{x - 46},144 h72', '#A9ADA4', 3.5))


def pic_locked(c, tl, x, y, t):
    return (rect(x - 38, 46, 76, 114, '#54301D', 4) + rect(x - 31, 53, 62, 107, '#7A4A30', 3) + path(f'M{x - 21},64 h42 v36 h-42 Z M{x - 21},112 h42 v38 h-42 Z', '#54301D', 3.5)
            + path(f'M{x + 6},106 v-9 q0,-9 9,-9 q9,0 9,9 v9', INK, 4) + rect(x + 1, 105, 28, 22, GOLD, 4, stroke=INK, sw=3))


def pic_open(c, tl, x, y, t):
    return (rays(x, 100, 58, 68, 14, GOLD, 5) + rect(x - 36, 50, 72, 110, '#54301D', 4) + rect(x - 29, 57, 58, 103, '#FFE3A3', 2) + path(f'M{x - 29},57 L{x - 47},68 V170 L{x - 29},160 Z', fill='#7A4A30')
            + bust(x + 2, 160, OLD, dur=3.4, swing=3, s=0.5, arms=False, hair='#A89C88'))


PICS = {'bottle': pic_bottle, 'bottles': pic_bottles, 'roll': pic_roll, 'paper': pic_paper, 'locked': pic_locked, 'open': pic_open}


# ---------------------------------------------------------------- 贪婪和恐惧
def greed_fear(c, top, b):
    H = b.get('height', 372)
    tl = c.timeline(8)
    w, ph = 284, 236
    # 左：泡沫
    g = [rect(0, 0, w, ph, '#F4D88C', 14), path(f'M0,190 H{w} V{ph - 14} q0,14 -14,14 H14 q-14,0 -14,-14 Z', fill='#D8A94E')]
    for x, y, r, col, dur, beg in ((66, 116, 25, BRICK, 3.2, 0), (128, 104, 32, SLATE, 3.8, 1.0), (196, 118, 23, '#8C5E86', 3.0, 0.5), (240, 108, 16, GREEN, 3.5, 1.7)):
        g.append(group(group(loop_t('translate', '0 6;0 -26;0 6', dur, beg, times='0;0.5;1', splines='0.4 0 0.6 1;0.4 0 0.6 1') + circ(0, 0, r, col, op=0.82) + circ(-r * 0.35, -r * 0.35, r * 0.2, '#FFFFFF', op=0.8)
                             + path(f'M0,{r} q5,10 0,22', INK, 2.5)), x, y))
    for x, look, dur in ((42, 'curl', 1.1), (106, 'suit', 0.95), (170, 'woman', 1.2)):
        g.append(group(group(loop_t('translate', '0 0;0 -10;0 0', dur) + path('M-26,-34 L-38,-66 M26,-34 L38,-66', '#EFC6A6', 9, cap='round') + bust(0, 0, look, swing=0, s=0.56, arms=False)), x, 212))
    g.append(bust(240, 222, OLD, dur=5, swing=1.5, s=0.62) + path(f'M0,214 H{w} V{ph - 14} q0,14 -14,14 H14 q-14,0 -14,-14 Z', fill='#B98A36'))
    g.append(rect(12, 12, 84, 38, INK, 9) + c.label(54, 40, b['left'][0], 26, '#FFD98A', 900))
    # 右：海啸
    h = [rect(0, 0, w, ph, '#34475A', 14), cloud(70, 54, 0.95, '#5C7084'), cloud(168, 40, 1.05, '#6E8296'), cloud(246, 62, 0.7, '#5C7084')]
    rnd = random.Random(8)
    for k in range(3):
        d = ''.join(f'M{rnd.randint(14, w - 22)},{rnd.randint(78, 150)} l-6,22 ' for _ in range(9)).strip()
        h.append(path(d, '#B9CBD8', 3, cap='round', inner=loop_t('translate', '6 -14;-10 40', 0.9, k * 0.3) + loop('opacity', '0;0.9;0', 0.9, k * 0.3), op=0.4))
    h.append(path(f'M0,206 H{w} V{ph - 14} q0,14 -14,14 H14 q-14,0 -14,-14 Z', fill='#22313F'))
    h.append(bust(118, 214, OLD, dur=5, swing=1.5, s=0.72, arms=False) + path('M166,216 V92', '#D9DDD6', 5, cap='round') + path('M74,104 Q84,50 166,50 Q248,50 258,104 Q235,90 212,104 Q189,90 166,104 Q143,90 120,104 Q97,90 74,104 Z', INK, 3, fill=GREEN, join='round')
             + path(f'M0,206 H{w} V{ph - 14} q0,14 -14,14 H14 q-14,0 -14,-14 Z', fill='#22313F'))
    h.append(tl.pop(222, 170, 1.4, rect(-52, -27, 104, 54, CREAM, 5, stroke=INK, sw=3) + c.label(0, 10, b['cheque'], 28, GREEN, 900)))
    h.append(rect(12, 12, 84, 38, INK, 9) + c.label(54, 40, b['right'][0], 26, '#FFD98A', 900))
    for x, body, cap, red in ((0, g, b['left'], True), (300, h, b['right'], False)):
        s = ''.join(body)
        s += c.label(0, ph + 42, cap[1], c.fit(cap[1], 31, 900, w), c.fg, 900, 'start')
        for j, q in enumerate(cap[2:]):
            s += c.label(0, ph + 80 + 34 * j, q, c.fit(q, 25, 600, w, lo=22), RED if red and j == 0 else c.muted, 700, 'start')
        c.add(group(s, TX + x, top))
    c.story(4.6)
    return ph + 46 + 34 * (len(b['left']) - 2) + 6


# ---------------------------------------------------------------- 芒格的椅子空了
def empty_chair(c, top, b):
    H = b.get('height', 372)
    tl = c.timeline(10)
    stop = top + H * 0.62
    bx = SPINE + 15
    c.add(path(f'M{bx},{n(c.y0)} v34 M{bx},{n(c.y0 + 207)} V{n(stop)}', PLUM, 7), rect(bx - 15, stop - 4, 34, 11, '#FFFFFF', 3))
    a = [rect(0, 0, CW, H, '#101C18', 18), path('M178,0 L96,300 H292 L222,0 Z', fill='#FFE9B0', op=0.13), path('M362,0 L292,300 H488 L406,0 Z', fill='#FFE9B0', inner=loop('opacity', '0.1;0.17;0.1', 4), op=0.14)]
    ty = 236
    for x in (194, 390):
        a.append(rect(x - 54, 84, 108, 156, '#3A2A22', 18) + rect(x - 44, 94, 88, 146, '#5A3E30', 13))
    a.append(bust(194, ty, OLD, dur=4.6, swing=2, s=1.12))
    a.append(group(tl.anim('opacity', [(0, 1), (1.8, 1), (4.0, 0), (tl.end - 0.7, 0), (tl.end - 0.1, 1)]) + bust(390, ty, MUNGER, dur=5.2, swing=1.2, s=1.12), op=0))
    a.append(path(f'M34,{ty} H550 V{H - 34} H34 Z', fill='#1D3A31') + rect(26, ty - 4, 532, 14, '#2C5447', 4) + path(f'M34,{H - 58} H550', '#2C5447', 3))
    a.append(floor(CW, H - 34, H, '#0A1310'))

    def can(x):
        return rect(x - 13, ty - 42, 26, 38, RED, 5, stroke='#0A1310', sw=2) + rect(x - 13, ty - 29, 26, 9, '#FFFFFF') + rect(x - 10, ty - 45, 20, 5, '#C9D0CB', 2)
    a.append(can(278) + can(462) + rect(294, ty - 26, 52, 22, '#FFFFFF', 3, stroke=GOLD, sw=3))
    for x, s in ((194, b['names'][0]), (390, b['names'][1])):
        w = c.tw(s, 27, 900) + 36
        a.append(rect(x - w / 2, ty + 28, w, 44, CREAM, 6) + c.label(x, ty + 60, s, 27, INK, 900))
    c.add(group(''.join(a), TX, top))
    c.story(6.0)
    return H


# ---------------------------------------------------------------- 归于安静：窗外落叶，桌上一盏灯
def quiet(c, top, b):
    H = b.get('height', 262)
    a = [rect(0, 0, CW, H, '#EBDCBB', 18), rect(300, 22, 250, 150, '#DDE6DA', 6, stroke='#FFFFFF', sw=9), path('M330,172 V120 M330,140 L352,112 M330,132 L312,108', '#7A5236', 7, cap='round')]
    a.append(circ(322, 88, 30, '#C98A3B') + circ(352, 98, 24, '#D9A84E') + circ(340, 70, 20, '#B5743A'))
    for i, (x, col) in enumerate(((372, '#C98A3B'), (424, '#B5543A'), (478, '#D9A84E'), (510, '#B5743A'))):
        a.append(group(group(loop_t('translate', '0 0;-18 34;10 70;-6 96', 5.4, i * 1.3) + loop('opacity', '0;1;1;0', 5.4, i * 1.3, times='0;0.12;0.8;1') + path('M0,-8 Q10,0 0,9 Q-10,0 0,-8 Z', fill=col), op=0.9), x, 46))
    a.append(path('M425,22 V172 M300,97 H550', '#FFFFFF', 7))
    ty = H - 62
    a += [path(f'M462,{ty - 86} L392,{ty} H540 Z', fill='#FFF3C4', inner=loop('opacity', '0.75;0.55;0.75', 4), op=0.7), path(f'M462,{ty - 4} V{ty - 88} M438,{ty - 2} h48', INK, 6, cap='round'), path(f'M432,{ty - 84} L446,{ty - 118} H478 L492,{ty - 84} Z', INK, 3, fill=GREEN, join='round')]
    a += [rect(94, ty - 142, 132, 150, '#7A4A30', 20), bust(160, ty, OLD, dur=5.4, swing=1.6, s=1.06, cloth='#8E3E29', cloth_d='#6B2C1E', collar='shirt', arms=False)]
    # 手里的报纸
    a.append(group(loop_t('rotate', f'-1.2 160 {ty};1.2 160 {ty};-1.2 160 {ty}', 4.6) + path(f'M84,{ty - 58} L160,{ty - 46} L236,{ty - 58} V{ty + 6} L160,{ty + 16} L84,{ty + 6} Z', INK, 3, fill=CREAM, join='round') + path(f'M160,{ty - 46} V{ty + 16}', INK, 2.5)
                   + path(f'M96,{ty - 42} l52,8 M96,{ty - 28} l52,8 M96,{ty - 14} l38,6 M172,{ty - 34} l52,-8 M172,{ty - 20} l52,-8 M172,{ty - 6} l38,-6', '#A9ADA4', 4, cap='round')))
    a += [path(f'M0,{ty} H{CW} V{H - 18} q0,18 -18,18 H18 q-18,0 -18,-18 Z', fill='#6B4330'), rect(0, ty, CW, 8, '#8E5F3C')]
    a.append(rect(308, ty - 42, 27, 42, RED, 5, stroke=INK, sw=2.5) + rect(308, ty - 28, 27, 10, '#FFFFFF'))
    c.add(group(''.join(a), TX, top))
    return H


# ---------------------------------------------------------------- 1 美元的 61 年（年报逐年数据，纵轴每格 10 倍）
def compound(c, top, b):
    H = b.get('height', 336)
    tl = c.timeline(11)
    x0, x1, y1 = TX + 62, RX - 8, top + H - 40
    dec = 5
    step = (H - 40 - 20) / dec
    names = ['1', '10', '100', '1000', '1 万', '10 万']
    for i in range(dec + 1):
        yy = y1 - step * i
        c.add(path(f'M{x0},{n(yy)} H{x1}', '#2E443B', 2, dash=None if i == 0 else '4 7'), c.text(x0 - 10, yy + 7, names[i], 21, c.muted, 600, anchor='end'))
    k = len(b['ours'])
    X = lambda i: x0 + (x1 - x0) * i / k  # noqa: E731
    lines = []
    for rets in (b['index'], b['ours']):
        v, pts = 1.0, [(X(0), y1)]
        for i, r in enumerate(rets):
            v *= 1 + r / 100
            pts.append((X(i + 1), y1 - step * math.log10(v)))
        lines.append(pts)
    t0, t1 = 0.6, 6.4
    for pts, col, sw in ((lines[0], '#8FA79B', 5), (lines[1], c.acc, 7)):
        d = 'M' + ' L'.join(f'{n(x)},{n(y)}' for x, y in pts)
        tr = Track(d)
        ln = tr.total
        c.add(path(d, col, sw, cap='round', join='round', dash=f'{ln:.0f} {ln + 9:.0f}', inner=tl.grow(t0, t1, ln, (0, 0, 1, 1))))
        if col == c.acc:
            for i, r in enumerate(b['ours']):
                if r < 0:
                    x, y = pts[i + 1]
                    t = t0 + (t1 - t0) * tr.cum[i + 1] / ln
                    c.add(circ(x, y, 7, '#E8795B', tl.anim('opacity', [(0, 0), (t, 0), (t + 0.1, 1), (tl.end - 0.5, 1), (tl.end - 0.1, 0)]), stroke='#13231C', sw=2.5))
            c.add(tl.ride(tr, [(0, 0.0), (t0, 0.0), (t1, ln)], pts[-1], snowball(c, 15), turn=False))
    for yr in b['years']:
        i = yr - b['from'] + 1
        c.add(c.text(X(i), y1 + 30, str(yr), 21, c.muted, 600, anchor='middle' if i < k - 3 else 'end', limit=RX + 8))
    ax, ay = lines[1][38]
    c.add(c.text(ax - 26, ay - 30, b['names'][0], 28, c.acc, 900, anchor='end'))
    bx, by = lines[0][47]
    c.add(c.text(bx + 4, by + 52, b['names'][1], 25, '#B7C9BF', 800, anchor='middle'))
    c.story(t1 + 1.4)
    return H


# ---------------------------------------------------------------- 整屏：很湿的雪，很长的坡
def slope(c, y0, scr, tl):
    T, d = c.T, scr['data']
    Y = lambda v: y0 + v  # noqa: E731
    its = d['items']
    k = len(its)
    rh, ya = 77, 300
    xs = [172 + 76 * i for i in range(k)]
    ys = [ya + rh * i for i in range(k)]
    # 天、雪花、山
    c.add(rect(30, Y(232), 690, 668, '#CFE0DF', 18))
    rnd = random.Random(4)
    for j in range(3):
        dd = ''.join(f'M{rnd.randint(300, 706)},{n(Y(rnd.randint(236, 560)))} h0.1 ' for _ in range(12)).strip()
        c.add(path(dd, '#FFFFFF', 7, cap='round', inner=loop_t('translate', '0 -18;-16 40', 5.2, j * 1.7) + loop('opacity', '0;0.95;0', 5.2, j * 1.7), op=0.6))
    d0 = f'M30,{Y(ya - 24)} L{xs[0]},{Y(ys[0] + 12)} ' + ' '.join(f'L{xs[i]},{Y(ys[i] + 12 + 5 * i)}' for i in range(1, k))
    end = f'L720,{Y(ys[-1] + 70)}'
    c.add(path(f'{d0} {end} V{Y(882)} q0,18 -18,18 H48 q-18,0 -18,-18 Z', fill='#FFFFFF'), path(f'{d0} {end}', '#A9C2BE', 6, join='round', cap='round'))
    for off in (58, 124, 200):
        c.add(path(f'M{max(46, xs[0] - off * 0.9 + 30):.0f},{Y(ys[0] + 60 + off)} ' + ' '.join(f'L{xs[i] - off:.0f},{Y(ys[i] + 34 + 5 * i + off * 0.4):.0f}' for i in range(2, k - 1)), '#E4EDEA', 5, cap='round', join='round', dash='70 46'))
    for x, y, q in ((122, 330, 0.62), (152, 342, 0.44), (50, 312, 0.5)):
        c.add(pine(x, Y(y), q, '#6E938A'))
    spine(c, Y(0), Y(SH), c.pc, c.ph.get('width', 10))
    # 雪球一站站往下滚
    r0, r1 = 7, 52
    rad = [r0 + (r1 - r0) * (i / (k - 1)) ** 1.35 for i in range(k)]
    P = [(xs[i] + rad[i] * 0.55, ys[i] + 12 + 5 * i - rad[i] * 0.86) for i in range(k)]
    track = 'M' + ' L'.join(f'{n(x)},{n(Y(y))}' for x, y in P)
    tr = Track(track)
    t0, dt = 0.6, 0.95
    pts = [(0, 0.0), (t0, 0.0)]
    for i in range(1, k):
        pts += [(t0 + dt * i - 0.12, tr.cum[i], EASE), (t0 + dt * i + 0.18, tr.cum[i])]
    pts[-1] = (t0 + dt * (k - 1) + 0.2, tr.total)
    grow = [(0, num(rad[0] / r1, 3)), (t0, num(rad[0] / r1, 3))]
    for i in range(1, k):
        grow += [(t0 + dt * i - 0.12, num(rad[i] / r1, 3), EASE), (t0 + dt * i + 0.18, num(rad[i] / r1, 3))]
    t_end = pts[-1][0]
    spin = group(tl.move('rotate', [(0, '0'), (t0, '0'), (t_end, '1080')]) + snowball(c, r1))
    for i, it in enumerate(its):
        t = t0 + dt * i
        side = i < d.get('right', 4)
        if side:
            x, an = xs[i] + 52 + rad[i] * 1.2, 'start'
        else:
            x, an = xs[i] - 40, 'end'
        yy = Y(ys[i])
        big = i == k - 1
        if big:
            s = c.label(x - 12, yy + 54, it[1], 46, T['ACCENT'], 900, 'end') + c.label(x - 26 - c.tw(it[1], 46, 900), yy + 54, it[0], 25, c.T['GRAY'], 700, 'end')
        else:
            s = c.label(x, yy + (2 if side else 22), it[0], 25, c.T['GRAY'], 700, an) + c.label(x, yy + (37 if side else 58), it[1], 33, INK, 900, an)
        c.add(tl.show(t, s, 0.25))
    c.add(tl.ride(tr, pts, P[-1][:1] + (Y(P[-1][1]),), group(tl.move('scale', grow) + spin), turn=False))
    board(c, y0, scr)
    # 点题
    c.add(c.text(TX, Y(870), d['note'], c.fit(d['note'], 30, 900, 440), T['ACCENT'], 900))
    c.story(t_end + 2.2)
    led(c, Y(918), scr['_next'][1], scr['_next'][0])


# ---------------------------------------------------------------- 雪球化成雪花
def flakes(c, top, b):
    H = b.get('height', 372)
    tl = c.timeline(10)
    a = [rect(0, 0, CW, H, GREEN, 18)]
    rnd = random.Random(21)
    cx, cy = 136, 150
    pts = []
    for q in range(-7, 8):
        for r in range(-7, 8):
            x, y = 19.2 * (q + r / 2), 16.6 * r
            pts.append((math.hypot(x, y), x, y))
    pts = sorted(pts)[:100]
    star = path('M-8,0 H8 M-4,-7 L4,7 M4,-7 L-4,7', '#FFFFFF', 3, cap='round')
    # 右边留一片空地给雪花落
    goal = []
    for i in range(99):
        r, k = divmod(i, 11)
        goal.append((280 + 26.4 * k + rnd.uniform(-6, 6) + (10 if r % 2 else 0), 34 + 28.5 * r + rnd.uniform(-6, 6)))
    rest = sorted(pts[1:], key=lambda p: -p[1])
    goal.sort(key=lambda p: -p[0])
    for i, ((_, x, y), (gx, gy)) in enumerate(zip(rest, goal)):
        t = 1.0 + 3.4 * i / 98
        a.append(group(group(tl.move('translate', [(0, f'{num(cx + x - gx, 0)} {num(cy + y - gy, 0)}'), (t, f'{num(cx + x - gx, 0)} {num(cy + y - gy, 0)}'), (t + 1.3, '0 0', EASE)]) + star), n(gx), n(gy)))
    a.append(circ(cx, cy, 26, 'none', loop('r', '20;34', 2.2) + loop('opacity', '0.9;0', 2.2), stroke=GOLD, sw=4, op=0.4) + group(path('M-11,0 H11 M-5.5,-9.6 L5.5,9.6 M5.5,-9.6 L-5.5,9.6', '#FFD766', 4.5, cap='round'), cx, cy))
    a.append(path(f'M34,{H - 72} H{CW - 34}', '#3B8468', 3))
    a.append(c.label(cx, H - 27, b['keep'], 29, '#FFD766', 900) + c.label(430, H - 27, b['give'], 29, '#FFFFFF', 900))
    c.add(group(''.join(a), TX, top))
    c.story(6.4)
    return H


BLOCKS = {'cola': cola, 'nuns': nuns, 'pinball': pinball, 'duel': duel, 'house': house, 'meet': meet, 'eighth': eighth, 'chocolate': chocolate,
          'doors': doors, 'greed_fear': greed_fear, 'empty_chair': empty_chair, 'quiet': quiet, 'compound': compound, 'flakes': flakes}
SCREENS = {'knock': knock, 'slope': slope}
