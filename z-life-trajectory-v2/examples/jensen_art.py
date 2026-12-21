"""黄仁勋长图的插画。BLOCKS 里的函数当作普通块用，SCREENS 里的函数接管整屏。"""
import math
import random

from core import EASE, IN, OUT, RX, SH, SPINE, TX, Track, circ, group, loop, loop_t, n, num, path, phase_by, rect
from props import bust, chip, cloud, floor, moon, mug, pill, stars, tag
from screens import board, led, spine

CW = RX - TX          # 插画宽 584


# ---------------------------------------------------------------- 每天十个单词
def dictionary(c, top, b):
    H = b.get('height', 372)
    tl = c.timeline(9)
    a = [rect(0, 0, CW, H, '#F1D9A6', 18), rect(0, 0, CW, 128, '#F6E4BD', 18), rect(0, 100, CW, 60, '#F6E4BD')]
    # 窗、挂历
    a += [rect(36, 34, 118, 112, '#8FC4BE', 6, stroke='#FFFFFF', sw=8), path('M95,34 v112 M36,90 h118', '#FFFFFF', 6),
          circ(70, 66, 15, '#F6C667'), cloud(118, 118, 0.42)]
    a += [path('M292,0 V46', '#5B4632', 4), path('M246,82 Q250,44 292,44 Q334,44 338,82 Z', fill='#C65D3B'), path('M250,84 L170,300 H414 L334,84 Z', fill='#FFF6D8', op=0.45)]
    # 三个人
    a += [bust(292, 262, 'woman', dur=4.6, swing=2.2, s=1.12), bust(150, 268, 'east', dur=3.4, swing=3.5, s=0.88, cloth='#5C8A6A', cloth_d='#44694F', collar='tee'),
          bust(434, 270, 'east', dur=3.9, swing=3.5, s=0.8, cloth='#D98B4A', cloth_d='#B26E33', collar='tee')]
    # 桌子和字典
    a += [rect(0, 262, CW, H - 300, '#A9744C'), rect(0, 262, CW, 8, '#C48F64'), floor(CW, H - 60, H, '#8E5F3C')]
    bx, by, bw, bh = 142, 214, 300, 128
    a += [path(f'M{bx - 8},{by + 8} L{bx + bw / 2},{by + 22} L{bx + bw + 8},{by + 8} V{by + bh + 6} L{bx + bw / 2},{by + bh + 18} L{bx - 8},{by + bh + 6} Z', fill='#7A2F22'),
          path(f'M{bx},{by} Q{bx + 80},{by - 10} {bx + bw / 2},{by + 14} V{by + bh + 10} Q{bx + 80},{by + bh - 14} {bx},{by + bh - 4} Z', '#E2D6BC', 2, fill='#FFFDF4'),
          path(f'M{bx + bw},{by} Q{bx + bw - 80},{by - 10} {bx + bw / 2},{by + 14} V{by + bh + 10} Q{bx + bw - 80},{by + bh - 14} {bx + bw},{by + bh - 4} Z', '#E2D6BC', 2, fill='#FFFDF4')]
    ls, hot = '', []
    for side in (0, 1):
        for r in range(7):
            x = bx + 18 if side == 0 else bx + bw / 2 + 16
            y = by + 16 + 15 * r + (2 if side == 0 else 3)
            ls += f'M{n(x)},{n(y)} h{[104, 88, 112, 96, 108, 84, 100][(r + side * 3) % 7]} '
    a.append(path(ls.strip(), '#CFC4AC', 4, cap='round'))
    for i in range(10):
        side, r = (0, i) if i < 5 else (1, i - 5)
        x = bx + 18 if side == 0 else bx + bw / 2 + 16
        y = by + 16 + 15 * (r + (i % 2)) + (2 if side == 0 else 3)
        w = [52, 66, 44, 58, 70, 48, 62, 40, 56, 64][i]
        t = 0.7 + 0.36 * i
        hot.append(path(f'M{n(x + (i * 17) % 40)},{n(y)} h{w}', '#C65D3B', 8, cap='round', inner=tl.anim('opacity', [(0, 0), (t, 0), (t + 0.12, 1), (tl.end - 0.4, 1), (tl.end - 0.1, 0)])))
    a += hot
    # 计数
    from screens import digits
    seq = [(0, 0)] + [(0.7 + 0.36 * i, i + 1) for i in range(10)]
    a.append(rect(422, 30, 134, 88, '#FFFDF4', 10, stroke='#1E2430', sw=3) + digits(c, tl, 502, 84, 48, '#C65D3B', seq)
             + c.label(526, 80, '个', 28, '#1E2430', 900) + c.label(489, 109, '今天的单词', 21, '#5F636B', 700))
    c.add(group(''.join(a), TX, top))
    c.story(5.4)
    return H


# ---------------------------------------------------------------- 宿舍夜景
def dorm(c, top, b):
    H = b.get('height', 384)
    a = [rect(0, 0, CW, H, '#26304C', 18), rect(0, 214, CW, 100, '#1D253C'), floor(CW, H - 74, H, '#131A2C')]
    # 窗外的月亮
    a += [rect(228, 26, 160, 128, '#141B30', 6), moon(328, 74, 22), stars([(252, 50), (278, 94), (360, 124), (260, 126), (302, 44)]),
          path('M228,26 h160 v128 h-160 Z M308,26 v128 M228,90 h160', '#55608A', 7, join='round')]
    # 左：两个人看书
    a += [path('M132,86 L40,282 H226 Z', fill='#FFE6A3', op=0.15), path('M132,0 V62', '#0F1424', 4), path('M100,88 Q102,60 132,60 Q162,60 164,88 Z', fill='#C65D3B'), rect(118, 86, 28, 6, '#FFF3C9', 3),
          bust(76, 284, 'curl', dur=3.8, swing=3, s=1.12, cloth='#7A3E34', cloth_d='#5C2C25'),
          bust(180, 288, 'east', dur=3.1, swing=4, s=0.8, cloth='#5C8A6A', cloth_d='#44694F', collar='tee'),
          rect(14, 280, 230, 16, '#6A4330'), rect(14, 280, 230, 4, '#94654A'), rect(28, 296, 12, 28, '#50321F'), rect(218, 296, 12, 28, '#50321F'),
          path('M88,278 Q108,266 128,274 Q148,266 168,278 V252 Q148,242 128,250 Q108,242 88,252 Z', '#1E2430', 3, fill='#FFFDF4', join='round'), path('M128,250 V274 M98,258 q12,-5 22,-1 M98,266 q12,-5 22,-1 M136,257 q12,-4 22,1 M136,265 q12,-4 22,1', '#8B877F', 2.4)]
    # 右：卧推
    f = 228
    a += [rect(330, f + 40, 206, 16, '#C65D3B', 7), rect(350, f + 56, 12, 40, '#55608A'), rect(504, f + 56, 12, 40, '#55608A'), rect(536, 194, 9, 130, '#55608A'),
          circ(520, f + 24, 19, '#EDC39B'), path(f'M534,{f + 34} Q548,{f + 14} 534,{f + 4} Q518,{f - 2} 506,{f + 8} Q522,{f + 8} 526,{f + 20} Z', fill='#17130F'),
          path(f'M500,{f + 14} H420 Q402,{f + 14} 402,{f + 28} V{f + 40} H500 Z', fill='#5C8A6A'),
          path(f'M406,{f + 28} H350 L336,{f + 88}', '#3A4A6B', 19, cap='round', join='round'), path(f'M328,{f + 88} h18', '#FFFFFF', 9, cap='round')]
    up, dn = f - 74, f - 24
    kt = '0;0.42;0.58;1'
    ks = '0.3 0 0.4 1;0 0 1 1;0.3 0 0.4 1'
    a.append(path(f'M474,{f + 18} V{dn}', '#EDC39B', 13, cap='round', inner=loop('d', f'M474,{f + 18} V{dn};M474,{f + 18} V{up};M474,{f + 18} V{up};M474,{f + 18} V{dn}', 2.8, times=kt, splines=ks)))
    bar = circ(474, dn, 37, '#0F1424', stroke='#8C96B8', sw=5) + circ(474, dn, 23, 'none', stroke='#55608A', sw=4) + circ(474, dn, 7, '#E3E6F0')
    a.append(group(loop_t('translate', f'0 0;0 {up - dn};0 {up - dn};0 0', 2.8, times=kt, splines=ks) + bar))
    a += [c.label(130, H - 22, '他教室友认字', 26, '#F6E3B8', 800), c.label(446, H - 22, '室友教他卧推', 26, '#F6E3B8', 800)]
    c.add(group(''.join(a), TX, top))
    return H


# ---------------------------------------------------------------- 乒乓球
def pingpong(c, top, b):
    H = b.get('height', 296)
    g = 214
    a = [rect(0, 0, CW, H, '#E9DFCC', 18), floor(CW, g, H, '#CDB38C')]
    # 观众席
    rnd = random.Random(3)
    cols = ['#C65D3B', '#2C6E6A', '#3E5C8A', '#D4A24C', '#8C5E86', '#7D8F47']
    for r in range(3):
        for k in range(15):
            x = 24 + k * 37 + (18 if r % 2 else 0)
            y = 26 + r * 30
            a.append(circ(x, y, 11, '#E8C6A5' if rnd.random() < 0.6 else '#D9A87C') + path(f'M{x - 15},{y + 27} q0,-15 15,-15 q15,0 15,15 Z', fill=rnd.choice(cols)))
    a.append(rect(0, 106, CW, 12, '#1E2430'))
    # 两边各一对选手，左前是他
    legs = lambda x, y, w: path(f'M{x - w},{y - 4} H{x + w} V{y + 44} H{x + 5} V{y + 12} H{x - 5} V{y + 44} H{x - w} Z', fill='#1E2430')  # noqa: E731
    for x, y, look, sc, dur, kw in ((112, 218, 'curl', 0.62, 3.1, dict(cloth='#3E5C8A', cloth_d='#2D4569')), (52, 232, 'east', 0.76, 2.2, dict(cloth='#C65D3B', cloth_d='#9A4327')),
                                    (476, 218, 'boy', 0.62, 3.4, dict(cloth='#7D8F47', cloth_d='#5F6E33')), (534, 232, 'suit', 0.76, 2.6, dict(cloth='#8C5E86', cloth_d='#6B4466'))):
        a.append(legs(x, y, 24 if sc < 0.7 else 30) + bust(x, y, look, dur, 4, sc, arms=False, collar='tee', **kw))
    # 球台
    a += [path('M142,196 H442 L494,244 H90 Z', '#FFFFFF', 4, fill='#2C6E6A', join='round'), path('M292,196 V244', '#FFFFFF', 3), path('M90,244 H494 V255 H90 Z', fill='#1F514E'),
          path('M126,255 V288 M458,255 V288', '#1E2430', 9, cap='round'), path('M292,164 V248', '#1E2430', 5), path('M289,168 H295 V242 H289 Z', fill='#FFFFFF')]
    ty = 218
    lx, rx, d1, d2 = 100, 484, 206, 378

    def arc(x0, y0, x1, y1, h, k=9):
        return [(x0 + (x1 - x0) * i / k, y0 + (y1 - y0) * i / k - 4 * h * (i / k) * (1 - i / k)) for i in range(k + 1)]
    fly = arc(lx, 176, d2, ty, 58)[:-1] + arc(d2, ty, rx, 174, 22, 5)[:-1] + arc(rx, 174, d1, ty, 58)[:-1] + arc(d1, ty, lx, 176, 22, 5)
    mv = ';'.join(f'{x:.0f} {y:.0f}' for x, y in fly)
    sh = ';'.join(f'{x:.0f} {ty + 4}' for x, y in fly)
    a.append(group(loop_t('translate', sh, 2.2) + '<ellipse rx="11" ry="4" fill="#123B39" opacity="0.5"/>', 292, ty + 4))
    a.append(group(loop_t('translate', mv, 2.2) + circ(0, 0, 9, '#FFFFFF', stroke='#1E2430', sw=3), 292, 140))

    def paddle(x, y, col, flip, beg):
        body = path('M-6,20 h12 v28 q-6,5 -12,0 Z', '#1E2430', 3, fill='#D9A86C') + path('M0,-27 Q26,-27 26,-2 Q24,20 7,24 H-7 Q-24,20 -26,-2 Q-26,-27 0,-27 Z', '#1E2430', 4, fill=col)
        return group(group(loop_t('rotate', f'{flip * 24} 0 40;{flip * -16} 0 40;{flip * 24} 0 40', 2.2, beg, times='0;0.12;1') + body), x, y)
    a.append(paddle(88, 182, '#C65D3B', -1, 0) + paddle(498, 180, '#1E2430', 1, 1.1))
    # 第三名奖章
    a.append(path('M274,0 L284,40 L300,40 L310,0 Z', fill='#3E5C8A') + circ(292, 62, 34, '#C98A4B', stroke='#1E2430', sw=4) + circ(292, 62, 25, 'none', stroke='#F0CFA0', sw=3) + c.label(292, 77, '3', 40, '#FFFFFF', 900))
    c.add(group(''.join(a), TX, top))
    return H


# ---------------------------------------------------------------- 贪吃蛇（文字 + 右边一台老电脑）
def snake(c, top, b):
    tl = c.timeline(8)
    H = 214
    c.marker(SPINE, top + 14)
    c.add(c.text(TX, top + 23, b['year'], 27, c.pt, 800, ls=0.5))
    y = top + 33
    for s in b['title']:
        c.add(c.text(TX, y + 34, s, 34, c.fg, 900, limit=RX - 214))
        y += 45
    for s in b['lines']:
        c.add(c.text(TX, y + 28, s, 26, c.muted, 500, limit=RX - 214))
        y += 37
    a = [rect(8, 0, 196, 148, '#D8C9A8', 14, stroke='#1E2430', sw=4), rect(24, 14, 164, 118, '#12261C', 10), rect(0, 156, 212, 46, '#E6D9BC', 10, stroke='#1E2430', sw=4),
         path('M18,170 H194 M18,180 H194 M44,190 H168', '#8C7D5E', 6, dash='9 5')]
    d = 'M36,40 H156 V112 H64 V64 H132 V88'
    tr = Track(d)
    ap = [(156, 76), (64, 88), (132, 76)]
    for i, (x, yy) in enumerate(ap):
        t = [3.0, 5.0, 6.7][i] - 1.2
        a.append(rect(x - 5, yy - 5, 10, 10, '#FF8A5C', 2, tl.anim('opacity', [(0, 1), (t, 1), (t + 0.02, 0), (tl.end - 0.1, 0), (tl.end, 1)], 'discrete')))
    for j in range(7):
        s0 = 72 - 12 * j
        a.append(tl.ride(tr, [(0, s0), (6.6, tr.total - 12 * j)], tr.at(tr.total - 12 * j)[:2], rect(-5, -5, 10, 10, '#7CFFB2' if j else '#E9FFF1', 2), turn=False))
    c.add(group(''.join(a), RX - 206, top + 4))
    return max(H - 6, y - top)


# ---------------------------------------------------------------- 夜班洗碗
def dishes(c, top, b):
    H = b.get('height', 372)
    a = [rect(0, 0, CW, H, '#2B3350', 18)]
    tiles = ''.join(f'M0,{y} H{CW} ' for y in range(34, 240, 36)) + ''.join(f'M{x},0 V240 ' for x in range(36, CW, 48))
    a.append(path(tiles.strip(), '#39436A', 2.5))
    # 钟：一夜走完
    kx, ky = 500, 62
    a += [circ(kx, ky, 42, '#FFFDF4', stroke='#0F1424', sw=6), path(f'M{kx},{ky - 33} v7 M{kx},{ky + 26} v7 M{kx - 33},{ky} h7 M{kx + 26},{ky} h7', '#5F636B', 4, cap='round'),
          group(group(loop_t('rotate', '0;360', 24) + path('M0,0 V-18', '#1E2430', 6, cap='round')) + group(loop_t('rotate', '0;360', 2) + path('M0,0 V-27', '#C65D3B', 4, cap='round')) + circ(0, 0, 5, '#1E2430'), kx, ky)]
    # 洗碗的少年，围裙
    a.append(bust(276, 252, 'east', 3.2, 3.2, 1.16, arms=False, cloth='#C65D3B', cloth_d='#9A4327', collar='shirt'))
    a.append(path('M246,252 V196 Q246,190 252,190 H300 Q306,190 306,196 V252 Z', fill='#FFFDF4') + path('M252,190 L244,166 M300,190 L308,166', '#FFFDF4', 5))
    # 水槽
    a += [rect(0, 246, CW, 24, '#AEB8C8'), rect(0, 246, CW, 6, '#D8DEE8'), floor(CW, 270, H, '#79859C'),
          path('M170,254 H414 L396,342 H188 Z', fill='#5A6680'), path('M182,272 H402 L390,334 H194 Z', fill='#8FC9D6')]
    a.append(path('M392,246 V176 q0,-24 -24,-24 q-24,0 -24,24 v10', '#D8DEE8', 11, cap='round', join='round'))
    a.append(path('M344,192 V272', '#CFEFF5', 6, cap='round', dash='10 9', inner=loop('stroke-dashoffset', '0;-38', 0.8)))
    # 袖子伸进水里
    a.append(path('M222,214 Q214,250 236,276 M330,214 Q338,250 316,276', '#C65D3B', 22, cap='round'))
    for x, y, r, beg in ((206, 274, 17, 0), (236, 266, 22, .3), (272, 274, 17, .7), (308, 266, 22, 1.1), (346, 274, 18, .5), (376, 270, 17, .9), (222, 290, 13, 1.4), (292, 290, 14, .9), (362, 290, 12, .2)):
        a.append(circ(x, y, r, '#FFFFFF', loop('r', f'{r};{r + 3};{r}', 2.4, beg), op=0.94))
    for i in range(3):
        x = (190, 336, 410)[i]
        a.append(circ(x, 250, 6, 'none', loop('cy', '250;150', 3.2, i * 1.1) + loop('opacity', '0;0.9;0', 3.2, i * 1.1), stroke='#FFFFFF', sw=2.5, op=0))

    def plate(x, y, w=108, dirty=False):
        s = f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(w / 2)}" ry="9" fill="#FFFFFF" stroke="#5F6B85" stroke-width="2.5"/>'
        return s + (path(f'M{n(x - 24)},{n(y - 1)} q9,-6 17,0 t17,0', '#B5743B', 5, cap='round') if dirty else '')
    # 左边脏盘子越来越少，右边越来越多
    T_, k = 7.2, 6
    for i in range(9):
        y = 240 - 13 * i
        x = 84 + (3 if i % 2 else -3)
        if i < 3:
            a.append(plate(x, y, dirty=True))
        else:
            u = (8 - i) / k
            a.append(group(loop('opacity', '1;0;1', T_, times=f'0;{num(u * 0.9 + 0.04)};0.98', mode='discrete') + plate(x, y, dirty=True)))
    for i in range(8):
        y = 240 - 13 * i
        x = 500 + (3 if i % 2 else -3)
        if i < 2:
            a.append(plate(x, y))
        else:
            u = (i - 2) / k
            a.append(group(loop('opacity', '0;1;0', T_, times=f'0;{num(u * 0.9 + 0.12)};0.99', mode='discrete') + plate(x, y)))
    # 正在过水的那只
    a.append(group(loop_t('translate', '84 160;276 226;276 276;276 226;500 160', T_ / k, times='0;0.28;0.5;0.72;1')
                   + loop('opacity', '0;1;1;0', T_ / k, times='0;0.08;0.92;1')
                   + circ(0, 0, 36, '#FFFFFF', stroke='#5F6B85', sw=3) + circ(0, 0, 22, 'none', stroke='#C9D3E3', sw=3), 276, 226))
    a += [c.label(84, H - 26, '要洗的', 25, '#FFFFFF', 800), c.label(500, H - 26, '洗好的', 25, '#FFFFFF', 800), c.label(26, 58, "Denny's", 34, '#FFD977', 900, anchor='start'),
          c.label(26, 92, '波特兰 · 夜班', 24, '#D8D2C4', 700, anchor='start')]
    c.add(group(''.join(a), TX, top))
    return H


# ---------------------------------------------------------------- 三个人的线汇到一块显卡
def gx_board(c, top, b):
    H = b.get('height', 372)
    T = c.T
    a = [rect(0, 0, CW, H, '#20473F', 18), path(''.join(f'M{x},14 V{H - 14} ' for x in range(40, CW, 56)).strip(), '#2A574D', 2)]
    names = b['people']
    cols = ['#6D93CC', '#A9BE62', '#C48ABC']
    xs = [104, 292, 480]
    cy = 246
    a.append(path(''.join(f'M{x},{H - 24} v24 ' for x in range(60, 530, 18)).strip(), '#D4A24C', 11))
    for i, p in enumerate(names):
        x = xs[i]
        w = 168
        d = [f'M{x},128 V196 H232 V{cy}', f'M{x},128 V{cy}', f'M{x},128 V196 H352 V{cy}'][i]
        a.append(path(d, cols[i], 9, join='round'))
        a.append(path(d, '#FFFFFF', 4, cap='round', dash='14 90', inner=loop('stroke-dashoffset', '104;0', 1.6, i * 0.3)))
        a.append(rect(x - w / 2, 30, w, 98, '#FFFDF4', 10, stroke=cols[i], sw=5))
        a.append(c.label(x, 72, p['name'], c.fit(p['name'], 28, 900, w - 14), T['INK'], 900) + c.label(x, 106, p['org'], c.fit(p['org'], 23, 700, w - 14), T['GRAY'], 700))
    a.append(chip(214, 214, 156, 104, fill='#14211E', core='#24403A', pins=8))
    a.append(c.label(292, 262, b['chip'], 44, '#FFFFFF', 900, ls=2) + c.label(292, 296, b['chip_sub'], 23, '#F2D9A0', 700))
    for x, y in ((58, 270), (86, 270), (498, 270), (526, 270)):
        a.append(rect(x - 9, y - 26, 18, 44, '#B9C4BF', 5) + rect(x - 9, y - 26, 18, 10, '#14211E', 5))
    a.append(circ(512, 330, 7, '#7CFFB2', loop('opacity', '1;0.2;1', 1.2)))
    c.add(group(''.join(a), TX, top))
    return H


# ---------------------------------------------------------------- Denny's 卡座（整屏）
def _diner_scene(c, x0, y0, w, h, d):
    T = c.T
    cx = [112, 300, 456]
    a = [rect(0, 0, w, h, '#18203A', 18), moon(516, 54), stars([(150, 22), (132, 70), (446, 28), (468, 84), (560, 98), (24, 88), (196, 10), (424, 66), (572, 24)])]
    a += [path('M206,92 V74 M376,92 V74', '#0C1122', 9), rect(166, 14, 250, 66, '#0E1428', 14, stroke=T['DACCENT'], sw=4)]
    neon = loop('opacity', '1;1;0.3;1;0.45;1;1', 4.6, times='0;0.6;0.62;0.65;0.67;0.7;1')
    a.append(group(neon + c.label(291, 64, d['sign'], 50, 'none', 900, ls=1, extra=' stroke="#FFB648" stroke-width="10" stroke-linejoin="round" opacity="0.22"')
                   + c.label(291, 64, d['sign'], 50, '#FFD977', 900, ls=1)))
    a += [rect(22, 92, 540, 16, '#0C1122', 3), rect(34, 108, 516, 226, '#2B3350')]
    wx, wy, ww, wh = 50, 140, 484, 178
    a += [rect(wx, wy, ww, wh, '#F7CE7B'), rect(wx, wy, ww, 46, '#FBDE9B'), rect(wx, 226, ww, 92, '#E9A95B'), rect(66, 212, 452, 110, '#A8432A', 20),
          path('M66,232 Q66,212 86,212 H498 Q518,212 518,232', '#C8634A', 6), path(''.join(f'M{x},222 V300' for x in range(102, 518, 38)), '#8C3420', 3)]
    for lx in (206, 378):
        a += [path(f'M{lx - 14},174 L{lx - 64},300 H{lx + 64} L{lx + 14},174 Z', fill='#FFF3C9', op=0.34), path(f'M{lx},{wy} V158', '#3A2A22', 3),
              path(f'M{lx - 24},176 Q{lx - 22},156 {lx},156 Q{lx + 22},156 {lx + 24},176 Z', fill=T['SECOND']), f'<ellipse cx="{lx}" cy="177" rx="15" ry="5" fill="#FFF8DC"/>']
    ty = 304
    for px, p, look, dur, sw in zip(cx, d['people'], ('east', 'curl', 'suit'), (4.2, 3.4, 5.0), (2.5, 3, 2.2)):
        a.append(bust(px, ty, look, dur, sw, cloth=p['color']))
    a += [rect(50, 302, 484, 18, '#6A4330'), rect(50, 302, 484, 4, '#94654A')]
    a += [mug(px + (46 if i < 2 else -46), 304, i * 0.7) for i, px in enumerate(cx)]
    a += [path(f'M470,{wy} h34 l-70,{wh} h-34 Z M514,{wy} h12 l-70,{wh} h-12 Z', fill='#FFFFFF', op=0.1), rect(wx, wy, ww, wh, 'none', stroke='#0C1122', sw=8)]
    a += [path('M30,122 H554', '#F7EBD3', 30), path('M30,122 H554', T['ACCENT'], 30, dash='37.4 37.4'),
          path('M48.7,137 H554', T['ACCENT'], 26, cap='round', dash='0.1 74.76'), path('M86.1,137 H554', '#F7EBD3', 26, cap='round', dash='0.1 74.76'), rect(22, 104, 540, 6, '#0C1122')]
    a += [path(f'M0,334 H{w} V{h - 18} Q{w},{h} {w - 18},{h} H18 Q0,{h} 0,{h - 18} Z', fill='#10162A'), path(f'M50,334 H534 L566,{h} H18 Z', fill='#F7CE7B', op=0.16)]
    a += [c.label(24, 46, d['where'][0], 30, '#FFFFFF', 900, anchor='start'), c.label(24, 76, d['where'][1], 24, '#D8D2C4', 700, anchor='start'),
          c.label(24, h - 14, d['why'], 24, '#F6E3B8', 700, anchor='start')]
    c.add(group(''.join(a), x0, y0))
    return [x0 + v for v in cx]


def _token(c, x, y, s, color):
    return rect(x - 33, y - 16, 66, 32, '#FFFFFF', 16, stroke=color, sw=4) + c.label(x, y + 7.5, s, 21, color, 900)


def diner(c, y0, scr, tl):
    T, line, d = c.T, c.line, scr['data']
    eng, ceo = phase_by(line, 'eng'), phase_by(line, 'ceo')
    Y = lambda v: y0 + v  # noqa: E731
    cap_y, ppl = 788, d['people']
    cx = _diner_scene(c, TX, Y(226), CW, 400, d)
    pill_y = Y(226) + 339
    c.add(path(f'M{SPINE},{pill_y} H{n(cx[0])}', ppl[0]['color'], 10))
    spine(c, Y(0), Y(cap_y), eng['color'])
    spine(c, Y(cap_y), Y(SH), ceo['color'], w=16)
    board(c, y0, scr)
    lanes, bend, paths = [None, 102, 126], [None, 727, 746], []
    for i, p in enumerate(ppl):
        if i == 0:
            paths.append((SPINE, Y(626), f'M0,0 V{n(Y(cap_y) - Y(626))}'))
        else:
            x, ln, by = cx[i], lanes[i], Y(bend[i])
            c.add(path(f'M{n(x)},{pill_y} V{n(by - 18)} Q{n(x)},{n(by)} {n(x - 18)},{n(by)} H{ln + 18} Q{ln},{n(by)} {ln},{n(by + 18)} V{Y(cap_y)}', p['color'], 10))
            oy = Y(664)
            paths.append((x, oy, f'M0,0 V{n(by - 18 - oy)} Q0,{n(by - oy)} -18,{n(by - oy)} H{n(ln + 18 - x)} Q{n(ln - x)},{n(by - oy)} {n(ln - x)},{n(by + 18 - oy)} V{n(Y(cap_y) - oy)}'))
        c.add(pill(c, cx[i], pill_y, p['name'], p['color']))
    st, ch = d['stop'], d['change']
    c.marker(SPINE, Y(674))
    c.add(c.text(TX, Y(666), st['date'], 26, eng['color'], 800, limit=400), c.text(TX, Y(700), st['text'], 27, T['INK'], 800, limit=400))
    c.add(rect(54, Y(cap_y) - 20, 96, 40, '#FFFFFF', 20, stroke=T['INK'], sw=6))
    c.add(''.join(circ(x, Y(cap_y), 6.5, p['color']) for x, p in zip((SPINE, 102, 126), ppl)))
    c.add(c.text(168, Y(cap_y) + 9, ch['date'], 27, ceo['color'], 800))
    bx = 168 + c.tw(ch['date'], 27, 800) + 18
    c.add(tag(c, bx, Y(cap_y), ch['badge'], ceo['color'], size=23, h=36))
    c.add(c.text(TX - 2, Y(855), ch['title'], 46, T['INK'], 900), c.text(TX, Y(890), ch['text'], 25, T['GRAY'], 600))
    t0, t1 = 1.2, 4.2
    for i, ((ox, oy, pth), p) in enumerate(zip(paths, ppl)):
        a, b = t0 + 0.25 * i, t1 - 0.2 * (2 - i)
        track = Track(pth)
        coin = group(tl.anim('opacity', [(0, 0), (0.3, 1), (b - 0.08, 1), (b, 0)]) + _token(c, ox, oy, d['share'], p['color']))
        c.add(tl.ride(track, [(0, 0), (a, 0), (b, track.total, EASE)], (0, 0), coin, turn=False))
    tx = TX + c.tw(ch['title'], 46, 900) + 66
    c.add(tl.pop(tx, Y(839), t1, rect(-52, -23, 104, 46, T['GOLD'], 23, stroke=T['INK'], sw=4) + c.label(0, 10, d['total'], 29, T['INK'], 900)))
    c.add(circ(SPINE, Y(cap_y), 20, 'none', tl.anim('r', [(t1, 20), (t1 + 0.9, 74, OUT)]) + tl.anim('opacity', [(0, 0), (t1 - 0.02, 0), (t1, 0.9), (t1 + 0.9, 0)]), stroke=ceo['color'], sw=6, op=0))
    c.story(6)
    led(c, Y(918), scr['_next'][1], scr['_next'][0])


# ---------------------------------------------------------------- 方块塞不进三角孔
def square_peg(c, top, b):
    H = b.get('height', 376)
    T = c.T
    tl = c.timeline(8)
    a = [rect(0, 0, CW, H, '#EFE4D0', 18)]
    by = 232
    a += [floor(CW, by, H, '#3E5C8A'), rect(0, by, CW, 12, '#6D8BBB')]
    # 两个孔都是三角形
    for x in (168, 416):
        a.append(path(f'M{x - 62},{by + 22} H{x + 62} L{x},{by + 118} Z', '#1C2C49', 6, fill='#22365A', join='round'))
    a += [c.label(292, H - 16, b['slot'], 27, '#FFFFFF', 800)]

    def quad(s=54):
        g = rect(-s, -s, 2 * s, 2 * s, '#C65D3B', 6, stroke=T['INK'], sw=5)
        g += path(f'M{n(-s / 3)},{-s} V{s} M{n(s / 3)},{-s} V{s} M{-s},{n(-s / 3)} H{s} M{-s},{n(s / 3)} H{s}', '#F2B79C', 2.5)
        return g + rect(-46, -20, 92, 40, '#FFFDF4', 6) + c.label(0, 11, 'NV1', 30, T['INK'], 900)

    def tri():
        return path('M-56,-44 H56 L0,42 Z', T['INK'], 5, fill='#3B8F87', join='round') + c.label(0, -14, '对手', 27, '#FFFFFF', 900)
    # 方块：落下、弹起、再试、歪着卡住
    q = [(0, '168 128'), (0.7, '168 128'), (1.2, f'168 {by - 54}', IN), (1.45, '168 128', OUT), (1.75, f'168 {by - 54}', IN), (2.3, '168 120', OUT), (2.7, f'168 {by - 46}', IN), (tl.end - 0.3, f'168 {by - 46}'), (tl.end, '168 128', EASE)]
    r = [(0, '0'), (1.2, '0'), (1.45, '-9'), (1.75, '6'), (2.3, '14'), (2.7, '-13'), (tl.end - 0.3, '-13'), (tl.end, '0')]
    kf = [(t, f'{num(float(v.split()[0]) - 168, 1)} {num(float(v.split()[1]) - (by - 46), 1)}', *e) for t, v, *e in q]
    a.append(group(group(tl.move('translate', kf) + group(tl.move('rotate', r) + quad())), 168, by - 46))
    # 三角：顺利落进去
    k2 = [(0, f'0 {126 - (by + 66)}'), (3.2, f'0 {126 - (by + 66)}'), (3.9, '0 0', IN), (tl.end - 0.3, '0 0'), (tl.end, f'0 {126 - (by + 66)}', EASE)]
    a.append(group(group(tl.move('translate', k2) + tri()), 416, by + 66))
    # 叉和勾
    a.append(tl.pop(168 + 88, by - 104, 2.9, circ(0, 0, 25, '#B8322A') + path('M-9,-9 L9,9 M9,-9 L-9,9', '#FFFFFF', 7, cap='round')))
    a.append(tl.pop(416 + 78, by - 50, 4.1, circ(0, 0, 25, '#2C6E6A') + path('M-11,0 L-3,9 L11,-8', '#FFFFFF', 7, cap='round', join='round')))
    a.append(tag(c, 22, 40, b['left'], '#C65D3B', size=25, h=40) + tag(c, CW - 22, 40, b['right'], '#2C6E6A', size=25, h=40, anchor='end'))
    c.add(group(''.join(a), TX, top))
    c.story(5.6)
    return H


# ---------------------------------------------------------------- 第一块 GPU
def gpu_chip(c, top, b):
    H = b.get('height', 336)
    a = [rect(0, 0, CW, H, '#17231F', 18), path(''.join(f'M0,{y} H{CW} ' for y in range(28, H, 28)) + ''.join(f'M{x},0 V{H} ' for x in range(28, CW, 28)), '#1F302A', 1.6)]
    cx, cy = 292, 158
    # 左边线框三角形流进来，右边变成填色的
    d = 'M-22,16 L0,-20 L22,16 Z'
    cols = ['#76B900', '#D4A24C', '#E58A63', '#7CC2A8']
    for i in range(6):
        beg = i * 0.6
        y = cy + (-54, 10, 58, -20, 40, -62)[i]
        a.append(group(loop_t('translate', f'34 {y};{cx - 96} {cy}', 3.6, beg) + loop('opacity', '0;1;1;0', 3.6, beg, '0;0.16;0.9;1') + path(d, '#8FA59B', 3, join='round'), 60 + 20 * i, y, op=0))
        a.append(group(loop_t('translate', f'{cx + 96} {cy};{CW - 34} {y}', 3.6, beg + 1.8) + loop('opacity', '0;1;1;0', 3.6, beg + 1.8, '0;0.1;0.84;1') + path(d, '#FFFFFF', 2.5, fill=cols[i % 4], join='round'), CW - 60 - 20 * i, y, op=0))
    a.append(chip(cx - 104, cy - 88, 208, 176, fill='#0E1613', core='#26352F', pins=10, rx=14))
    a.append(rect(cx - 77, cy - 65, 154, 130, 'none', 10, stroke='#76B900', sw=3, inner=loop('opacity', '1;0.25;1', 2.2)))
    a.append(c.label(cx, cy - 14, 'GeForce', 32, '#FFFFFF', 900) + c.label(cx, cy + 38, '256', 56, '#A6E22E', 900))
    a += [c.label(24, 44, '三角形进去', 25, '#AFC2B8', 800, anchor='start'), c.label(CW - 24, 44, '画面出来', 25, '#AFC2B8', 800, anchor='end'),
          c.label(cx, H - 24, b['caption'], 27, '#FFFFFF', 800)]
    c.add(group(''.join(a), TX, top))
    return H


# ---------------------------------------------------------------- CPU 与 GPU
def cpu_gpu(c, top, b):
    H = b.get('height', 366)
    a = [rect(0, 0, 284, H, '#EFE4D0', 18), rect(300, 0, 284, H, '#17231F', 18)]
    x0, y0, s = 42, 70, 92
    order = [(0, 0), (1, 0), (1, 1), (0, 1)]
    for i, (k, r) in enumerate(order):
        x, y = x0 + k * (s + 16), y0 + r * (s + 16)
        a.append(rect(x, y, s, s, '#FFFDF4', 10, stroke='#B9AB90', sw=3)
                 + rect(x + 10, y + 10, s - 20, s - 20, '#C65D3B', 6, loop('opacity', '0;1;0;0', 3.2, 0, f'0;{num(i * 0.25 + 0.02)};{num(i * 0.25 + 0.25)};1' if i else '0;0.02;0.25;1', 'discrete')))
    gx, gy, p, k = 322, 70, 15, 16
    base = ''.join(f'M{gx},{gy + p * r + 5} h{p * k - 5} ' for r in range(14))
    a.append(path(base.strip(), '#2C4038', 10, dash=f'10 {p - 10}'))
    for j in range(4):
        rows = ''.join(f'M{gx},{gy + p * r + 5} h{p * k - 5} ' for r in range(14) if r % 4 == j or (r * 7 + j) % 5 == 0)
        a.append(path(rows.strip(), ('#A6E22E', '#76B900', '#8FD14F', '#C5F06B')[j], 10, dash=f'10 {p - 10}', inner=loop('opacity', '0.35;1;0.35', 1.1 + 0.25 * j, 0.2 * j)))
    a += [c.label(142, 46, 'CPU', 34, c.T['INK'], 900), c.label(442, 46, 'GPU', 34, '#FFFFFF', 900),
          c.label(142, H - 54, '几个大核', 26, c.T['INK'], 800), c.label(142, H - 20, '一件一件算', 25, c.T['GRAY'], 700),
          c.label(442, H - 54, '成千上万个小核', 26, '#FFFFFF', 800), c.label(442, H - 20, '一起算', 25, '#AFC2B8', 700)]
    c.add(group(''.join(a), TX, top))
    return H


# ---------------------------------------------------------------- 两块游戏显卡认出一只猫
def alexnet(c, top, b):
    H = b.get('height', 250)
    tl = c.timeline(7)
    T = c.T
    a = [rect(0, 0, CW, H, '#1D2A45', 18)]
    # 左：照片（像素豹子，论文示例图里的一张）
    leo = ['..............', '..##......##..', '.#oo#....#oo#.', '.#o########o#.', '..#oxooooxo#..', '..#oooxxooo#..', '.#xo##oo##ox#.', '.#oo#eooe#oo#.', '.#xooooooooox#', '.#ooow##wooo#.', '..#xow##wox#..', '..#ooowwooo#..', '...##oooo##...', '.....####.....']
    a.append(rect(28, 44, 154, 154, '#A9C48F', 8, stroke='#FFFFFF', sw=6))
    for ch, col in (('o', '#E9B04A'), ('x', '#7A4A1C'), ('#', '#3A2616'), ('w', '#FFF3D6'), ('e', '#FFF3D6')):
        px = ''.join(f'M{28 + 11 * k},{49.5 + 11 * r} h11 ' for r, row in enumerate(leo) for k, v in enumerate(row[:14]) if v == ch)
        a.append(path(px.strip(), col, 11.4))
    a.append(path('M30,48 H180', '#FFFFFF', 5, inner=loop_t('translate', '0 0;0 146;0 0', 3), op=0.85))
    # 中：两块卡
    for j, y in enumerate((56, 132)):
        a.append(rect(226, y, 176, 56, '#0E1613', 8, stroke='#76B900', sw=3) + circ(258, y + 28, 19, '#26352F') + circ(370, y + 28, 19, '#26352F'))
        for fx in (258, 370):
            a.append(group(group(loop_t('rotate', '0;360', 0.9) + path('M0,-15 Q9,-7 0,0 M15,0 Q7,9 0,0 M0,15 Q-9,7 0,0 M-15,0 Q-7,-9 0,0', '#A6E22E', 4, cap='round')), fx, y + 28))
        a.append(c.label(314, y + 37, '580', 25, '#FFFFFF', 900))
    a.append(path('M186,119 H220 M408,119 H446', '#FFFFFF', 4, cap='round', dash='2 9', inner=loop('stroke-dashoffset', '0;-22', 0.7)))
    a.append(tl.pop(506, 119, 2.6, rect(-54, -38, 108, 76, '#FFD98A', 14, stroke='#FFFFFF', sw=4) + c.label(0, 17, '豹子', 44, T['INK'], 900)))
    a.append(c.label(103, H - 18, '一张照片', 24, '#CFD8EA', 700) + c.label(314, H - 18, '两块 GTX 580', 24, '#CFD8EA', 700) + c.label(506, H - 18, '认出来了', 24, '#CFD8EA', 700))
    c.add(group(''.join(a), TX, top))
    c.story(3.6)
    return H


# ---------------------------------------------------------------- 皮夹克拍卖
def jacket(c, top, b):
    H = b.get('height', 250)
    tl = c.timeline(7)
    a = [rect(0, 0, CW, H, '#E9DFCC', 18), floor(CW, H - 46, H, '#CDB38C')]
    a.append(path('M150,12 L60,210 H240 Z', fill='#FFF9E6', op=0.7))
    # 衣架 + 皮衣
    a.append(path('M150,52 V34 q0,-12 12,-12 q10,0 10,10', '#8B877F', 5, cap='round'))
    j = path('M112,58 L150,48 L188,58 L236,82 L250,176 L222,182 L208,118 V212 H92 V118 L78,182 L50,176 L64,82 Z', '#0C0D10', 4, fill='#23252B', join='round')
    j += path('M130,54 L150,92 L170,54', '#0C0D10', 4, fill='#F7F3EA', join='round') + path('M112,58 L128,104 L150,92 Z M188,58 L172,104 L150,92 Z', '#0C0D10', 3, fill='#34373F', join='round')
    j += path('M150,92 V210', '#C9CDD6', 4, dash='5 4') + path('M108,150 h26 M166,150 h26', '#C9CDD6', 4, cap='round') + path('M78,96 L72,160 M224,96 L230,160', '#565B66', 4, cap='round', op=0.8)
    a.append(j)
    a.append(path('M96,120 Q100,90 118,70', '#6B717E', 5, cap='round', op=0.8))
    # 木槌
    a.append(rect(394, 194, 118, 20, '#7A4A2C', 6) + rect(394, 194, 118, 6, '#A06A45', 3))
    ham = rect(-34, -24, 68, 40, '#8E5836', 8, stroke='#4A2C18', sw=3) + rect(-24, -24, 8, 40, '#D4A24C') + rect(16, -24, 8, 40, '#D4A24C') + rect(-6, 14, 12, 2, '#4A2C18')
    a.append(group(group(tl.move('rotate', [(0, '-46'), (1.0, '-46'), (1.18, '0', IN), (1.34, '-16'), (1.5, '0'), (2.6, '0'), (3.4, '-46', EASE)]) + path('M20,0 H128', '#A06A45', 13, cap='round') + ham), 452, 178, tf=None))
    a.append(tl.pop(444, 70, 1.3, rect(-122, -38, 244, 76, '#C65D3B', 12, stroke='#1E2430', sw=4) + c.label(0, 17, b['price'], 46, '#FFFFFF', 900)))
    c.add(group(''.join(a), TX, top))
    c.story(3)
    return H


# ---------------------------------------------------------------- 停运 11 天（整屏）
def suspended(c, y0, scr, tl):
    T, d = c.T, scr['data']
    Y = lambda v: y0 + v  # noqa: E731
    w = c.ph.get('width', 10)
    red = T['DACCENT']
    stop_y, go_y = 446, 760
    spine(c, Y(0), Y(stop_y), c.pc, w)
    c.add(path(f'M{SPINE},{Y(stop_y + 16)} V{Y(go_y - 20)}', '#5A6478', 8, dash='12 12'))
    spine(c, Y(go_y), Y(SH), c.pc, w)
    board(c, y0, scr)
    y = 250
    for s in d['before']:
        c.marker(SPINE, Y(y + 14))
        c.add(c.text(TX, Y(y + 23), s['year'], 27, red, 800), c.text(TX, Y(y + 60), s['title'], c.fit(s['title'], 31, 800, CW), T['PAPER'], 800))
        y += 92
    # 终止杠
    c.add(rect(SPINE - 30, Y(stop_y), 60, 15, '#FFFFFF', 3))
    s = d['stop']
    c.add(c.text(TX, Y(stop_y + 10), s['year'], 27, red, 800), c.text(TX, Y(stop_y + 50), s['title'], c.fit(s['title'], 34, 900, CW), T['PAPER'], 900))
    # 11 格
    bx, by, k = TX, Y(526), 11
    gap = 9
    cw = (CW - gap * (k - 1)) / k
    c.add(rect(TX - 2, by - 8, CW + 4, 184, '#0F141E', 14, stroke='#3A4252', sw=2))
    for i in range(k):
        x = bx + 16 + (cw - 2.6) * i + gap * i
        ww = cw - 3
        t = 0.7 + 0.32 * i
        c.add(rect(x, by + 96, ww, 58, '#232B3A', 7, stroke='#3A4252', sw=2))
        c.add(rect(x, by + 96, ww, 58, red, 7, tl.anim('opacity', [(0, 0), (t, 0), (t + 0.14, 1), (tl.end - 0.5, 1), (tl.end - 0.1, 0)])))
        c.add(c.label(x + ww / 2, by + 134, str(12 + i), 25, '#FFFFFF', 900))
    from screens import digits
    seq = [(0, 0)] + [(0.7 + 0.32 * i, i + 1) for i in range(k)]
    c.add(c.text(TX + 18, by + 66, d['closed'], 40, T['PAPER'], 900))
    uw = c.tw('天', 34, 900)
    c.add(c.text(RX - 18, by + 66, '天', 34, '#FFC457', 900, anchor='end'), digits(c, tl, RX - 18 - uw - 8, by + 70, 74, '#FFC457', seq))
    # 恢复
    t1 = 0.7 + 0.32 * k + 0.2
    c.add(circ(SPINE, Y(go_y), 18, 'none', tl.anim('r', [(t1, 18), (t1 + 0.9, 70, OUT)]) + tl.anim('opacity', [(0, 0), (t1 - 0.02, 0), (t1, 0.9), (t1 + 0.9, 0)]), stroke='#FFC457', sw=6, op=0))
    c.marker(SPINE, Y(go_y), 'major')
    g = d['go']
    c.add(c.text(TX, Y(go_y + 9), g['year'], 27, red, 800))
    if g.get('badge'):
        c.add(tag(c, RX, Y(go_y), g['badge'], '#2C6E6A', size=25, h=40, anchor='end'))
    c.add(c.text(TX, Y(go_y + 54), g['title'], c.fit(g['title'], 36, 900, CW), T['PAPER'], 900))
    for i, s in enumerate(g['lines']):
        c.add(c.text(TX, Y(go_y + 94 + 36 * i), s, c.fit(s, 26, 500, CW), T['DGRAY'], 500))
    c.story(t1 + 1.6)
    led(c, Y(918), scr['_next'][1], scr['_next'][0])


BLOCKS = {'dictionary': dictionary, 'dorm': dorm, 'pingpong': pingpong, 'snake': snake, 'dishes': dishes, 'gx_board': gx_board,
          'square_peg': square_peg, 'gpu_chip': gpu_chip, 'cpu_gpu': cpu_gpu, 'alexnet': alexnet, 'jacket': jacket}
SCREENS = {'diner': diner, 'suspended': suspended}
