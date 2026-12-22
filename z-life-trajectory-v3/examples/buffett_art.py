"""巴菲特长图的插画。BLOCKS 里的函数当作普通块用，SCREENS 里的函数接管整屏。

能点的插画分两层：底图走 c.add，按钮、热区和点中之后的动画走 c.over，这样永远盖在最上面。
"""
import math
import random

from core import EASE, IN, OUT, RX, SH, SPINE, TX, Track, circ, group, loop, loop_t, n, num, path, rect
from play import seal_layer
from props import bust, cloud, floor, paper_roll, pine, rays, tag
from screens import board, led, snowball, spine
from tap import AWAY, TAP, TAP_D, TAP_INK, ClickTL, again, boom, button, fade, finger, flash, glide, hot, lift, now, once, pop, reel, toss, turn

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


# ---------------------------------------------------------------- 门：关着、打开，卖可乐、三扇门、GEICO 都用它
def shut(x, y, w, h, col):
    """关着的门，合页在左边。"""
    p, m = w * 0.17, h * 0.1
    pan = ''.join(f'M{n(x + p)},{n(yy)} h{n(w - 2 * p)} v{n(h * 0.31)} h{n(2 * p - w)} Z' for yy in (y + m, y + h * 0.55))
    return rect(x, y, w, h, col, 2, stroke=INK, sw=3) + path(pan, INK, 2, op=0.45) + circ(x + w - p * 0.62, y + h * 0.49, max(2.6, w * 0.045), INK)


def leaf(x, y, w, h, q, col):
    """开到一半的门。q 是还看得见的宽度比例，负数是已经转到门框左边。"""
    o = h * 0.075 * (1 - abs(q) * 0.7)
    return path(f'M{n(x)},{n(y)} L{n(x + w * q)},{n(y - o)} V{n(y + h + o)} L{n(x)},{n(y + h)} Z', INK, 3, fill=col, join='round')


def park(t, inner):
    """到 t 秒才挪进画面。不碰透明度，放在哪一层都行。"""
    return glide([(0, 3000, 0), (t, 0, 0)], inner, 'discrete')


def swing(t, x, y, w, h, col, keep=True):
    """门绕合页打开：三帧转过去，keep 时最后停在门框左边。"""
    s = [reel(t, 0.3, [shut(x, y, w, h, col), leaf(x, y, w, h, 0.72, col), leaf(x, y, w, h, 0.32, col)])]
    return s + [park(t + 0.3, leaf(x, y, w, h, -0.3, col))] if keep else s


# ---------------------------------------------------------------- 六岁，挨家卖可乐：三扇黄门各点一下
def cola(c, top, b):
    """敲开一家，递出两瓶，两枚 5 美分掉进收钱盒。六格收满，只有最后一格是赚的。"""
    H = b.get('height', 326)
    ty = H - 78
    a = [rect(0, 0, CW, H, '#F6E6BC', 18), circ(544, 42, 23, '#F2C25C'), cloud(452, 44, 0.5, '#FFF8E4'), rect(0, 180, CW, 40, '#A9B87F'), floor(CW, 214, H, '#D9CBA6'),
         c.label(22, 40, '点黄色的门，把六瓶可乐卖掉', 26, INK, 800, 'start')]
    homes = [(22, '#E9D7B4', '#8A5A3C', SLATE, 'woman'), (212, '#D7E0D3', '#3E5A4C', BRICK, 'old'), (402, '#EED2BE', '#6B4A3A', GREEN, 'curl')]
    for x, wall, roof, _, _ in homes:
        a += [rect(x + 6, 116, 150, 92, wall), path(f'M{x - 8},122 L{x + 81},70 L{x + 170},122 Z', fill=roof), rect(x + 22, 138, 40, 34, '#FFF3C4', 3, stroke=roof, sw=5),
              path(f'M{x + 42},138 v34', roof, 3.5), rect(x + 92, 127, 54, 80, roof, 3), rect(x + 86, 204, 66, 9, '#B9AA85', 2)]
    a.append(group(legs(0, 0, 21, '#6B4A3A') + bust(0, 0, KID, dur=1.9, swing=4, s=0.64) + rect(-28, -13, 56, 27, '#A9744C', 4, stroke=INK, sw=3) + path('M-28,0 h56', INK, 2.5), 48, 200))
    slots = [(50 + 64 * i, ty + 21) for i in range(5)] + [(474, ty + 21)]
    a.append(rect(12, ty, CW - 24, 68, CREAM, 10, stroke=INK, sw=3) + path(f'M374,{ty + 10} v48', '#B9AA85', 3, dash='6 6'))
    a += [circ(x, y, 14.5, '#EFE6CF', stroke='#B9AA85' if i < 5 else BRICK, sw=2.5) for i, (x, y) in enumerate(slots)]
    a += [c.label(178, ty + 59, '进货花掉 25 美分', 21, '#5C6A62', 800), c.label(474, ty + 59, '赚到 5 美分', 21, BRICK, 900)]
    c.add(group(''.join(a), TX, top))
    out = ''
    for i, (x, _, _, col, who) in enumerate(homes):
        dx, dy, dw, dh = x + 97, 132, 44, 75
        layers = [now(rect(dx, dy, dw, dh, '#FFE9A8') + bust(dx + 23, dy + dh, who, dur=2.4 + 0.3 * i, swing=2, s=0.37, arms=False)), *swing(0, dx, dy, dw, dh, col)]
        for j in range(2):
            (sx, sy), t = slots[2 * i + j], 0.7 + 0.2 * j
            layers.append(glide([(0, 3000, 0), (t - 0.01, 3000, 0), (t, dx + 22 - sx, 170 - sy), (t + 0.5, 0, 0, OUT)], group(nickel(14.5, '5', 19), sx, sy)))
        layers += [pop(0.4 + 0.2 * j, x + 103 + 32 * j, 194, bottle(x + 103 + 32 * j, 213, 0.82)) for j in range(2)]
        layers += seal_layer(c, b.get('seal'), 1.3, (i, 3), at=(TX, top))
        out += once(ClickTL(1.9), shut(dx, dy, dw, dh, TAP) + finger(dx + 36, dy + 50, 0.85), [(hot(x - 12, 48, 192, ty - 50, f'house{i}'), layers)])
    c.over.append(group(out, TX, top))
    c.story(3)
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


# ---------------------------------------------------------------- 理发店里的弹珠机：点一下发一球
def pinball(c, top, b):
    H = b.get('height', 372)
    fy = H - 66
    a = [rect(0, 0, CW, H, '#EADFC4', 18), rect(0, 196, CW, fy - 196, '#CDDAD2'), path(''.join(f'M{x},196 V{fy} ' for x in range(38, CW, 38)).strip(), '#B7C9BF', 2.5), rect(0, 190, CW, 10, '#8FA79B'), floor(CW, fy, H, '#8A6F4E')]
    # 三色柱
    a += [rect(24, 52, 34, 118, '#FFFFFF', 4, stroke=INK, sw=3), path('M41,54 V168', BRICK, 28, dash='13 35', inner=loop('stroke-dashoffset', '0;-48', 1.8)),
          path('M41,54 V168', SLATE, 28, dash='13 35', inner=loop('stroke-dashoffset', '24;-24', 1.8)), rect(18, 34, 46, 22, GOLD, 8, stroke=INK, sw=3), rect(18, 166, 46, 18, GOLD, 7, stroke=INK, sw=3)]
    # 镜子、理发师和顾客
    a += [rect(86, 34, 184, 128, '#BFD6D4', 10, stroke='#8A5A3C', sw=8), path('M108,140 L176,54 M140,146 L214,54', '#FFFFFF', 7, op=0.55, cap='round')]
    a += [bust(216, 236, 'suit', dur=3.0, swing=3, s=0.92, cloth='#F4F1E6', cloth_d='#8FA79B', hair='#3A2A1C', collar='shirt', arms=False),
          rect(98, 222, 104, 84, '#7A2E20', 16), rect(112, 196, 76, 50, '#8E3E29', 12), bust(150, 286, 'curl', dur=4.4, swing=1.5, s=0.94, cloth='#FFFFFF', cloth_d='#D6DCD4', hair='#6B4A2E', arms=False),
          path('M94,284 H206 V304 H94 Z', fill='#5C2A1E'), rect(142, 304, 16, 12, '#8C948E'), rect(112, 314, 76, 9, '#5F6863', 4)]
    a.append(group(group(loop_t('translate', '0 0;-13 5;0 0', 0.9) + path('M0,0 L-24,-9 M0,0 L-24,9', '#5F6863', 5, cap='round') + circ(6, -7, 7, 'none', stroke=INK, sw=4) + circ(6, 7, 7, 'none', stroke=INK, sw=4)), 194, 164))
    # 弹珠机
    a += [path(f'M334,300 V{fy + 20} M528,300 V{fy + 20}', '#5C3B26', 13, cap='round'), rect(316, 22, 230, 88, INK, 12), rect(326, 32, 210, 68, GREEN, 7), c.label(431, 78, '5 美分一局', 32, '#FFE2A0', 900)]
    for i in range(10):
        a.append(circ(330 + 22.4 * i, 22, 5.5, '#FFD766', loop('opacity', '1;0.2;1', 1.0, (i % 2) * 0.5)))
    a += [path('M326,110 H536 L552,318 H310 Z', INK, 5, fill='#8A5A3C', join='round'), path('M338,120 H524 L537,304 H325 Z', fill='#F3E3B0'), path('M500,150 V300', '#D9C48A', 5, cap='round')]
    hits = [(392, 182, BRICK, 0.8), (462, 156, SLATE, 1.24), (424, 222, GREEN, 1.76), (474, 232, BRASS, 2.18)]
    a += [circ(x, y, 18, '#FFFFFF', stroke=col, sw=7) + circ(x, y, 6, col) for x, y, col, _ in hits]
    a.append(path('M352,250 L372,274 M492,250 L476,274', '#8C948E', 7, cap='round'))
    a.append(group(rect(-82, -22, 164, 44, CREAM, 7, stroke=INK, sw=3) + c.label(0, 9, b['tag'], 25, BRICK, 900), 326, 122, tf='rotate(-6)'))
    # 一台变三台
    a.append(c.label(18, fy + 47, b['grow'], 24, '#FFF3D0', 800, 'start'))
    a += [group(rect(-19, -16, 38, 32, INK, 6) + rect(-14, -11, 28, 9, GOLD, 3) + circ(-7, 7, 4, BRICK) + circ(7, 6, 4, '#FFFFFF'), 238 + 44 * i, fy + 38) for i in range(3)]
    c.add(group(''.join(a), TX, top))
    # 球从右边的弹道打上去，撞四个缓冲器，被挡板救两次，最后漏下去，再回到弹道里
    bx, by = 519, 288
    way = [(0.3, 516, 132, OUT), (0.55, 440, 124), (0.8, 408, 160), (1.0, 354, 200), (1.24, 440, 172), (1.45, 484, 196), (1.76, 446, 208), (1.95, 420, 252), (2.18, 458, 216), (2.4, 440, 258), (2.66, 408, 276),
           (3.0, 366, 142), (3.4, 452, 278), (3.72, 416, 136), (4.15, 430, 240), (4.35, 430, 308)]
    go = [(0, 0, 0), (0.08, 0, 8)] + [(p[0], p[1] - bx, p[2] - by, *p[3:]) for p in way] + [(4.36, 3000, 0), (4.6, 3000, 0), (4.61, 0, 24), (4.85, 0, 0, OUT)]
    ball = circ(bx, by, 9, '#C9D0CB', stroke=INK, sw=3) + circ(bx - 3, by - 3, 2.6, '#FFFFFF')
    layers = [glide(go, ball)]
    for x, sg, t in ((378, 1, 2.62), (470, -1, 3.36)):
        layers.append(turn([(0, 0), (t, 0), (t + 0.08, -46 * sg), (t + 0.3, 0)], x, 280, path(f'M{x},280 l{32 * sg},13', BRICK, 11, cap='round')))
    layers += [flash(t, t + 0.22, circ(x, y, 27, col, op=0.6) + circ(x, y, 18, '#FFFFFF', stroke=col, sw=7) + circ(x, y, 6, col)) for x, y, col, t in hits]
    layers += [flash(0.1, 1.3, tag(c, 431, 66, '又赚 5 美分', RED, size=32, h=56, pad=20, anchor='middle')), *seal_layer(c, b.get('seal'), 0.9, at=(TX, top))]
    c.over.append(group(button(c, 440, H - 35, 172, '发球', 56, 30) + again(ClickTL(5.0), layers, hot(0, 0, CW, H, 'launch')), TX, top))
    c.story(3)
    return H


# ---------------------------------------------------------------- 整屏：周六敲 GEICO 的门，连敲三下
def knock(c, y0, scr, tl):
    T, d, prev = c.T, scr['data'], scr['_prev']
    Y = lambda v: y0 + v  # noqa: E731
    wd = c.ph.get('width', 10)
    spine(c, Y(0), Y(272), prev['color'], wd)
    spine(c, Y(272), Y(SH), c.pc, wd)
    c.add(rect(SPINE - 23, Y(224), 46, 96, '#FFFFFF', 23, stroke=T['INK'], sw=4), circ(SPINE, Y(248), 11.5, prev['color']), circ(SPINE, Y(296), 11.5, c.pc))
    c.add(c.text(TX - 6, Y(256), '换乘' + scr['_line'], 25, c.fg, 800))
    bx, bw, by, gy = 140, 540, 290, 690
    c.add(path(f'M{bx + 170},{Y(by)} V{Y(256)} M{bx + bw - 170},{Y(by)} V{Y(256)}', '#3A4C4C', 7), rect(bx + 146, Y(236), bw - 292, 46, '#0C1713', 8, stroke='#3A4C4C', sw=3),
          c.label(bx + bw / 2, Y(271), d['sign'], 34, T['DACCENT'], 900))
    c.add(rect(bx, Y(by), bw, gy - by, '#22342F', 4), rect(bx - 12, Y(by - 6), bw + 24, 14, '#30463F', 3))
    lit = (5, 1)
    c.add(path(''.join(f'M{bx + 27 + 73 * k},{Y(by + 24 + 59 * r)} h46 v40 h-46 Z' for r in range(5) for k in range(7) if (k, r) != lit and not (r == 4 and 2 <= k <= 4)), fill='#16231F'))
    lx, ly = bx + 27 + 73 * lit[0], by + 24 + 59 * lit[1]
    c.add(rect(lx - 9, Y(ly - 9), 64, 58, '#FFD98A', 8, loop('opacity', '0.16;0.32;0.16', 2.6), op=0.26), rect(lx, Y(ly), 46, 40, '#FFD98A', 3))
    c.add(group(bust(0, 0, 'suit', dur=3.2, swing=5, s=0.23, arms=False, cloth='#3B3128', skin='#3B3128', skin_d='#3B3128', hair='#3B3128', cloth_d='#3B3128', collar='tee') + rect(-16, -5, 32, 6, '#8A5A3C'), lx + 23, Y(ly + 40)))
    c.add(rect(60, Y(gy), 660, 10, '#30463F', 4))
    spine(c, Y(gy - 6), Y(gy + 16), c.pc, wd)
    dx = bx + bw / 2
    door = (dx - 48, Y(588), 96, 102, '#7A4A30')
    c.add(rect(dx - 60, Y(576), 120, 114, '#3A524A', 5))
    # 敲门的年轻人，胳膊单独一层，点一次挥一次
    px, py = dx - 84, Y(646)
    c.add(shut(*door), group(legs(0, 0, 24, '#4A3A2A') + bust(0, 0, YOUNG, dur=2.6, swing=2, s=0.72, arms=False, cloth='#9C6B45', cloth_d='#5B3B24'), px, py))
    arm = group(path('M32,-28 L50,-48', '#7F5536', 14, cap='round') + circ(53, -52, 8, '#F4D3BA'), px, py)
    hx, hy = lx - 128, ly - 6
    talk = (path(f'M{hx - 88},{Y(hy - 26)} q0,-12 12,-12 h156 q12,0 12,12 v14 l26,14 l-26,8 v18 q0,12 -12,12 h-156 q-12,0 -12,-12 Z', fill='#FFFDF4')
            + c.label(hx - 74, Y(hy + 11), '聊了', 27, '#33443D', 800, 'start') + c.label(hx + 80, Y(hy + 11), '小时', 27, '#33443D', 800, 'end') + c.label(hx + 1, Y(hy + 15), '4', 40, BRICK, 900))
    host = (path(f'M{dx - 48},{Y(gy)} H{dx + 48} L{dx + 104},{Y(gy + 10)} H{dx - 126} Z', fill='#FFD98A', op=0.8) + rect(door[0], door[1], 96, 102, '#FFE3A3')
            + group(legs(0, 0, 18, '#4A3A2A') + bust(0, 0, 'old', swing=3, s=0.52, cloth='#5C6E62', collar='tee', cloth_d='#43524A', arms=False), dx + 14, Y(660), tf='scale(0.74)'))
    steps, tk = '', ClickTL(1.8)
    for k in reversed(range(3)):
        layers = [flash(0.1, 0.75, c.label(dx + 104, Y(574), '咚！', 46, '#FFE3A3', 900))]
        if k == 2:
            layers += [park(0.3, host), *swing(0.3, *door), pop(0.6, 578, Y(644), tag(c, 578, Y(644), '门开了', '#FFFDF4', ink=TAP_INK, size=30, h=54, pad=26, anchor='middle')), pop(0.85, hx, Y(hy), talk)]
        steps += once(tk, button(c, 576, Y(644), 200, ('敲门', '再敲', '再敲一下')[k], 62, 30), [(hot(bx, Y(520), bw, 176, f'knock{k}'), layers + seal_layer(c, d.get('seal'), 1.1, (k, 3)))])
    c.over.append(again(ClickTL(0.6), [turn([(0, 0), (0.1, 17), (0.3, 0, EASE)], px, py, arm), boom(0.1, dx - 30, Y(600), 8, 44, '#FFFFFF', 6)], steps))
    c.story(4)
    board(c, y0, scr)
    s = d['stop']
    c.marker(SPINE, Y(750))
    c.add(c.text(TX, Y(762), s['title'], c.fit(s['title'], 34, 900, CW), c.fg, 900))
    for i, q in enumerate(s['lines']):
        c.add(c.text(TX, Y(804 + 37 * i), q, c.fit(q, 26, 500, CW), c.muted, 500))
    led(c, Y(918), scr['_next'][1], scr['_next'][0])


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
    a.append(tl.ripple(292, 352, 6.0, 16, 62, PLUM, 6, 0.8))
    a.append(circ(292, 352, 17, '#FFFFFF', stroke=INK, sw=6) + circ(292, 352, 6.5, PLUM))
    a.append(c.label(322, 362, b['met'], 28, INK, 900, 'start'))
    c.add(group(''.join(a), TX, top))
    c.story(7.4)
    return H - 22


# ---------------------------------------------------------------- 一盒巧克力：掀开盒盖
def chocolate(c, top, b):
    """盒盖上写着问题，掀开是四十七颗半，一颗就是投进去的那一份。"""
    H = b.get('height', 346)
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
        a.append(group(bonbon((i * 5 + r) % 3) if i < 47 else path('M-14,-15 H1 L-3,-6 L2,2 L-3,10 L1,15 H-14 Z', fill='#7A4A2C', join='round'), n(bx + cell * (k + 0.5)), n(by + cell * (r + 0.5))))
    a += [group(group(loop_t('scale', '1;1.07;1', 2.2, splines='0.4 0 0.6 1;0.4 0 0.6 1', times='0;0.5;1') + bonbon(0, 3.0)), 96, 118),
          path('M166,136 h20', INK, 5, cap='round') + path('M180,126 l12,10 l-12,10', INK, 5, cap='round', join='round')]
    a += [c.label(96, 236, b['put'][0], 26, INK, 900), c.label(96, 272, b['put'][1], 25, BRICK, 800), c.label(96, 312, '算一颗', 24, c.T['GRAY'], 700)]
    c.add(group(''.join(a), TX, top))
    lw, lh, lx, ly = cell * 8 + 40, cell * 6 + 30, bx - 20, by - 15
    mx, my = lx + lw / 2, ly + lh / 2
    lid = (rect(lx, ly + 7, lw, lh, TAP_D, 14) + rect(lx, ly, lw, lh, TAP, 14, stroke=TAP_INK, sw=4) + rect(lx + 48, ly + 2, 26, lh - 4, BRICK) + rect(lx + 2, ly + 40, lw - 4, 26, BRICK)
           + path(f'M{lx + 61},{ly + 53} q-46,-40 -44,-6 q4,26 44,6 q46,-40 44,-6 q-4,26 -44,6 Z', INK, 3, fill='#C96A50', join='round') + circ(lx + 61, ly + 53, 10, '#8E3E29', stroke=INK, sw=3)
           + c.label(mx + 40, my + 24, b['ask'][0], 34, TAP_INK, 900) + c.label(mx + 40, my + 72, b['ask'][1], 34, TAP_INK, 900))
    # 盒盖先掀起来一点，再翻着飞出右边
    layers = [toss([(0, 0, 0), (0.2, 6, -26, OUT), (0.85, 720, -150, IN), (0.86, 3000, 0)], [(0, 0), (0.2, -4, OUT), (0.85, 38, IN)], mx, my, lid),
              pop(0.55, bx + cell * 4, 316, c.label(bx + cell * 4, 326, b['got'], 29, GREEN, 900)), *seal_layer(c, b.get('seal'), 0.9, at=(TX, top))]
    prompt = lid + finger(lx + lw - 58, ly + lh - 58, 1.0) + c.label(bx + cell * 4, 330, '点一下，掀开盒盖', 26, c.T['GRAY'], 700)
    c.over.append(group(once(ClickTL(1.4), prompt, [(hot(lx, 0, lw, H, 'lid'), layers)]), TX, top))
    c.story(3)
    return H


# ---------------------------------------------------------------- 三扇门：点开一扇，看多年以后
def doors(c, top, b):
    rh, tl, out = b.get('row', 212), ClickTL(1.4), ''
    for i, it in enumerate(b['rows']):
        y = top + rh * i
        g = [rect(0, 0, 150, 168, '#F0E3C2', 14), rect(434, 0, 150, 168, '#D2E3D8', 14, stroke=INK, sw=3), PICS[it['pic'][0]](c, tl, 75, 0, 0), rect(0, 0, 78, 36, '#8A6A1C', 9) + c.label(39, 27, it['years'][0], 25, '#FFFFFF', 900)]
        g.append(path('M170,96 H404 M394,86 l12,10 l-12,10', GREEN, 6, cap='round', join='round') + c.label(290, 70, it['gap'], 44, GREEN, 900) + c.label(290, 134, it['lines'][0], c.fit(it['lines'][0], 25, 700, 262, lo=22), c.T['GRAY'], 700))
        c.add(group(''.join(g), TX, y))
        c.marker(SPINE, y + 84)
        year = rect(434, 0, 78, 36, GREEN, 9) + c.label(473, 27, it['years'][1], 25, '#FFFFFF', 900)
        door = (466, 44, 86, 122)
        wall = rect(435.5, 1.5, 147, 165, '#D2E3D8', 12)
        layers = [now(wall + PICS[it['pic'][1]](c, tl, 509, 0, 0) + year), *swing(0, *door, TAP, keep=False), pop(0.35, 290, 160, c.label(290, 168, it['lines'][1], c.fit(it['lines'][1], 26, 900, 262, lo=22), INK, 900)),
                  *seal_layer(c, b.get('seal'), 0.75, (i, 3), at=(TX, y))]
        prompt = year + shut(*door, TAP) + finger(526, 110, 0.95) + c.label(290, 168, '点开这扇门', 25, c.T['GRAY'], 700)
        out += group(once(tl, prompt, [(hot(160, 0, 424, 172, f'door{i}'), layers)]), TX, y)
    c.over.append(out)
    c.story(3)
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
    """axis=False 时不写纵轴数字，免得把猜数字的答案漏出来。"""
    H, axis = b.get('height', 336), b.get('axis', True)
    tl = c.timeline(11)
    x0, x1, y1 = TX + (62 if axis else 4), RX - 8, top + H - 34
    dec = 5
    step = (H - 34 - 16) / dec
    names = ['1', '10', '100', '1000', '1 万', '10 万']
    for i in range(dec + 1):
        yy = y1 - step * i
        c.add(path(f'M{x0},{n(yy)} H{x1}', '#2E443B', 2, dash=None if i == 0 else '4 7'))
        if axis:
            c.add(c.text(x0 - 10, yy + 7, names[i], 21, c.muted, 600, anchor='end'))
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
        tr = Track('M' + ' L'.join(f'{n(x)},{n(y)}' for x, y in pts))
        ln = tr.total
        c.add(path('M' + ' L'.join(f'{n(x)},{n(y)}' for x, y in pts), col, sw, cap='round', join='round', dash=f'{ln:.0f} {ln + 9:.0f}', inner=tl.grow(t0, t1, ln, (0, 0, 1, 1))))
        if col == c.acc:
            c.add(path(''.join(f'M{n(x)},{n(y)}h0.1' for (x, y), r in zip(pts[1:], b['ours']) if r < 0), '#E8795B', 13, cap='round'))
            c.add(tl.ride(tr, [(0, 0.0), (t0, 0.0), (t1, ln)], pts[-1], snowball(c, 14), turn=False))
    for yr in b['years']:
        i = yr - b['from'] + 1
        c.add(c.text(X(i), y1 + 28, str(yr), 21, c.muted, 600, anchor='middle' if 3 < i < k - 3 else ('start' if i < 4 else 'end'), limit=RX + 8))
    ax, ay = lines[1][36]
    c.add(c.text(ax - 26, ay - 22, b['names'][0], 28, c.acc, 900, anchor='end'))
    bx, by = lines[0][47]
    c.add(c.text(bx + 4, by + 42, b['names'][1], 25, '#B7C9BF', 800, anchor='middle'))
    c.story(t1 + 1.4)
    return H


# ---------------------------------------------------------------- 整屏：很湿的雪，很长的坡，推三把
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
    for off in (58, 124):
        c.add(path(f'M{max(46, xs[0] - off * 0.9 + 30):.0f},{Y(ys[0] + 60 + off)} ' + ' '.join(f'L{xs[i] - off:.0f},{Y(ys[i] + 34 + 5 * i + off * 0.4):.0f}' for i in range(2, k - 1)), '#E4EDEA', 5, cap='round', join='round', dash='70 46'))
    for x, y, q in ((122, 330, 0.62), (152, 342, 0.44), (50, 312, 0.5)):
        c.add(pine(x, Y(y), q, '#6E938A'))
    spine(c, Y(0), Y(SH), c.pc, c.ph.get('width', 10))
    # 每一站的雪球有多大、停在哪
    r0, r1 = 7, 52
    rad = [r0 + (r1 - r0) * (i / (k - 1)) ** 1.35 for i in range(k)]
    P = [(xs[i] + rad[i] * 0.55, Y(ys[i] + 12 + 5 * i - rad[i] * 0.86)) for i in range(k)]

    def words(i, on):
        """一站的岁数和钱。没推到是灰的，推到了变绿。"""
        it, side = its[i], i < d.get('right', 4)
        yy, col = Y(ys[i]), T['ACCENT'] if on else '#6F827C'
        if i == k - 1:
            x = xs[i] - 52
            return c.label(x, yy + 54, it[1], 46, col, 900, 'end') + c.label(x - 14 - c.tw(it[1], 46, 900), yy + 54, it[0], 25, T['INK'] if on else col, 800, 'end')
        x, an = (xs[i] + 52 + rad[i] * 1.2, 'start') if side else (xs[i] - 40, 'end')
        return c.label(x, yy + (2 if side else 22), it[0], 25, T['INK'] if on else col, 800, an) + c.label(x, yy + (37 if side else 58), it[1], 33, col, 900, an)
    c.add(words(0, True), ''.join(words(i, False) for i in range(1, k)), group(snowball(c, rad[0]), *P[0]))
    board(c, y0, scr)
    # 推一把滚过两站，球一路变大，路过的站留下当时那只
    tk, steps = ClickTL(2.2), ''
    legs_t = ((0.05, 0.8), (0.95, 1.7))
    for j in reversed(range(3)):
        a = 2 * j
        ex, ey = P[a + 2]
        off = lambda i: (P[i][0] - ex, P[i][1] - ey)  # noqa: E731
        go = [(0, *off(a)), (legs_t[0][0], *off(a)), (legs_t[0][1], *off(a + 1), EASE), (legs_t[1][0], *off(a + 1)), (legs_t[1][1], 0, 0, EASE)]
        frames = []
        for s, (t0, t1) in enumerate(legs_t):
            for q in range(4):
                frames.append((t0 + (t1 - t0) * q / 4 if s or q else 0, rad[a + s] + (rad[a + s + 1] - rad[a + s]) * (q + 0.6) / 4))
        frames.append((1.7, rad[a + 2]))
        layers = [roll(go, [(0, 0), (1.7, 620, EASE)], ex, ey, [(t, group(snowball(c, r), ex, ey)) for t, r in frames]),
                  park(0.8, group(snowball(c, rad[a + 1]), *P[a + 1])), fade(0.75, words(a + 1, True)), fade(1.6, words(a + 2, True)), *seal_layer(c, d.get('seal'), 1.75, (j, 3))]
        if j == 2:
            layers.append(pop(1.8, TX + 220, Y(860), c.text(TX, Y(870), d['note'], c.fit(d['note'], 30, 900, 440), T['ACCENT'], 900)))
        steps += once(tk, button(c, 250, Y(716), 224, ('推一把', '再推一把', '最后一把')[j], 64, 30), [(hot(30, Y(232), 690, 668, f'push{j}'), layers)])
    c.over.append(steps)
    c.story(4)
    led(c, Y(918), scr['_next'][1], scr['_next'][0])


def roll(pts, spin, cx, cy, frames):
    """一边滚一边长大：frames=[(秒, 那时候的球)…]，换帧靠平移，最后一帧留下。"""
    def f(tl, up, core):
        x, far = cx + (AWAY if up is lift else 0), 4000

        def mv(s):
            return tl.move('translate', [(p[0], f'{n(s * p[1])} {n(s * p[2])}', *p[3:]) for p in pts])

        def rt(s):
            return tl.move('rotate', [(p[0], f'{n(s * p[1])} {n(x)} {n(cy)}', *p[2:]) for p in spin])

        def fr(s):
            return tl.move('translate', [(t, f'{s * -far * j} 0') for j, (t, _) in enumerate(frames)], 'discrete')
        body = ''.join(group(b, far * j, 0) if j else b for j, (_, b) in enumerate(frames))
        return group(mv(1) + group(rt(1) + group(fr(1) + up(body) + group(fr(-1) + group(rt(-1) + group(mv(-1) + core))))))
    return f


# ---------------------------------------------------------------- 雪球化成雪花：点一下，九十九片飘走
def flakes(c, top, b):
    H = b.get('height', 372)
    a = [rect(0, 0, CW, H, GREEN, 18)]
    cx, cy = 142, 150
    pts = sorted((math.hypot(19.2 * (q + r / 2), 16.6 * r), 19.2 * (q + r / 2), 16.6 * r) for q in range(-7, 8) for r in range(-7, 8))[1:100]
    star = lambda ps: path(''.join(f'M{num(cx + x - 8, 1)},{num(cy + y, 1)}h16m-12,-7l8,14m0,-14l-8,14' for _, x, y in ps), '#FFFFFF', 3, cap='round')  # noqa: E731
    a.append(group(path('M-11,0 H11 M-5.5,-9.6 L5.5,9.6 M5.5,-9.6 L-5.5,9.6', '#FFD766', 4.5, cap='round'), cx, cy))
    a.append(path(f'M34,{H - 72} H{CW - 34}', '#3B8468', 3) + c.label(cx, H - 27, b['keep'], 29, '#FFD766', 900) + c.label(430, H - 27, b['give'], 29, '#FFFFFF', 900))
    c.add(group(''.join(a), TX, top))
    # 每一波都是球里随机的一把，整把平移过去，落在一起就看不出球的形状
    rnd = random.Random(21)
    rnd.shuffle(pts)
    waves = [pts[i::7] for i in range(7)]
    goal = [(262, -16), (318, 14), (286, 6), (300, -8), (270, 18), (330, -20), (308, 24)]
    layers = [glide([(0, 0, 0), (0.12 * i, 0, 0), (0.12 * i + 0.7, gx * 0.55, gy * 0.5 - 16, OUT), (0.12 * i + 1.7, gx, gy, EASE)], star(w)) for i, (w, (gx, gy)) in enumerate(zip(waves, goal))]
    c.over.append(group(once(ClickTL(2.7), star(pts) + button(c, 430, cy, 252, b['push'], 64, 30), [(hot(0, 0, CW, H, 'flake'), layers)]), TX, top))
    c.story(3)
    return H


BLOCKS = {'cola': cola, 'nuns': nuns, 'pinball': pinball, 'meet': meet, 'chocolate': chocolate, 'doors': doors,
          'empty_chair': empty_chair, 'quiet': quiet, 'compound': compound, 'flakes': flakes}
SCREENS = {'knock': knock, 'slope': slope}
