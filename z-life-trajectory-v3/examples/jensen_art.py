"""黄仁勋长图的插画。BLOCKS 里的函数当作普通块用，SCREENS 里的函数接管整屏。

能点的插画分两层：底图走 c.add，按钮、热区和点中之后的动画走 c.over，这样永远盖在最上面。
"""
import math
import random
import re

from core import EASE, IN, OUT, RX, SH, SPINE, TX, Track, circ, group, loop, loop_t, n, num, path, phase_by, rect
from play import seal_layer
from props import bust, chip, floor, moon, mug, pill, stars, tag
from screens import board, led, spine
from tap import RED, TAP, TAP_INK, Clock, ClickTL, again, boom, button, fade, finger, flash, flip, glide, hot, nest, once, pop, slide, stay, toss, turn

CW = RX - TX          # 插画宽 584


# ---------------------------------------------------------------- 每天十个单词：三张翻牌
def words(c, top, b):
    """cards = [[英文, 中文, 后来怎么用上的]…]，点一张翻一张。"""
    T, tl, ch, gap, cards = c.T, ClickTL(1.6), 122, 14, b['cards']
    out = ''
    for i, (en, zh, line) in enumerate(cards):
        y = top + i * (ch + gap)
        c.add(rect(TX + 5, y + 6, CW, ch, T['RULE2'], 16))
        front = (rect(TX, y, CW, ch, TAP, 16, stroke=TAP_INK, sw=4) + c.text(TX + 28, y + 78, en, 54, TAP_INK, 900)
                 + c.text(RX - 92, y + 72, '翻过来', 26, TAP_INK, 800, anchor='end') + finger(RX - 54, y + 40, 0.85))
        back = (rect(TX, y, CW, ch, '#FFFFFF', 16, stroke=T['INK'], sw=4) + c.text(TX + 26, y + 55, zh, 42, T['ACCENT'], 900)
                + c.text(TX + 26 + c.tw(zh, 42, 900) + 18, y + 53, en, 26, T['GRAY2'], 700) + c.text(TX + 27, y + 98, line, 28, T['INK'], 700))
        out += flip(tl, TX + CW / 2, y + ch / 2, front, back, hot(TX, y, CW, ch, f'word{i}'), seal_layer(c, b.get('seal'), 0.7, (i, len(cards))))
    c.over.append(out)
    return len(cards) * (ch + gap) - gap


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
    bar = circ(474, dn, 37, '#0F1424', stroke='#8C96B8', sw=5) + circ(474, dn, 23, 'none', stroke='#55608A', sw=4) + circ(474, dn, 7, '#E3E6F0')
    arm = path(f'M474,{f + 62} V{dn}', '#EDC39B', 13, cap='round')
    a.append(group(loop_t('translate', f'0 0;0 {up - dn};0 {up - dn};0 0', 2.8, times=kt, splines=ks) + arm + bar)
             + path(f'M486,{f + 14} H462 V{f + 40} H486 Z', fill='#5C8A6A') + rect(330, f + 40, 206, 16, '#C65D3B', 7) + rect(350, f + 56, 12, 40, '#55608A') + path(f'M462,{f + 56} h24 v12 h-24 Z', fill='#26304C'))
    a += [c.label(130, H - 22, '他教室友认字', 26, '#F6E3B8', 800), c.label(446, H - 22, '室友教他卧推', 26, '#F6E3B8', 800)]
    c.add(group(''.join(a), TX, top))
    return H


# ---------------------------------------------------------------- 乒乓球：点一下扣杀
def pingpong(c, top, b):
    H, g = b.get('height', 330), 214
    a = [rect(0, 0, CW, H, '#E9DFCC', 18), floor(CW, g, H, '#CDB38C')]
    rnd = random.Random(3)
    cols = ['#C65D3B', '#2C6E6A', '#3E5C8A', '#D4A24C', '#8C5E86', '#7D8F47']
    for r in range(3):
        for k in range(15):
            x, y = 24 + k * 37 + (18 if r % 2 else 0), 26 + r * 30
            a.append(circ(x, y, 11, '#E8C6A5' if rnd.random() < 0.6 else '#D9A87C') + path(f'M{x - 15},{y + 27} q0,-15 15,-15 q15,0 15,15 Z', fill=rnd.choice(cols)))
    a.append(rect(0, 106, CW, 12, '#1E2430'))
    legs = lambda x, y, w: path(f'M{x - w},{y - 4} H{x + w} V{y + 44} H{x + 5} V{y + 12} H{x - 5} V{y + 44} H{x - w} Z', fill='#1E2430')  # noqa: E731
    for x, y, look, sc, dur, kw in ((112, 218, 'curl', 0.62, 3.1, dict(cloth='#3E5C8A', cloth_d='#2D4569')), (52, 232, 'east', 0.76, 2.2, dict(cloth='#C65D3B', cloth_d='#9A4327')),
                                    (476, 218, 'boy', 0.62, 3.4, dict(cloth='#7D8F47', cloth_d='#5F6E33')), (534, 232, 'suit', 0.76, 2.6, dict(cloth='#8C5E86', cloth_d='#6B4466'))):
        a.append(legs(x, y, 24 if sc < 0.7 else 30) + bust(x, y, look, dur, 4, sc, arms=False, collar='tee', **kw))
    a += [path('M142,196 H442 L494,244 H90 Z', '#FFFFFF', 4, fill='#2C6E6A', join='round'), path('M292,196 V244', '#FFFFFF', 3), path('M90,244 H494 V255 H90 Z', fill='#1F514E'),
          path('M126,255 V288 M458,255 V288', '#1E2430', 9, cap='round'), path('M292,164 V248', '#1E2430', 5), path('M289,168 H295 V242 H289 Z', fill='#FFFFFF')]
    a.append(path('M274,0 L284,40 L300,40 L310,0 Z', fill='#3E5C8A') + circ(292, 62, 34, '#C98A4B', stroke='#1E2430', sw=4) + circ(292, 62, 25, 'none', stroke='#F0CFA0', sw=3) + c.label(292, 77, '3', 40, '#FFFFFF', 900))
    c.add(group(''.join(a), TX, top))

    def paddle(x, y, col):
        return path(f'M{x - 6},{y + 20} h12 v28 q-6,5 -12,0 Z', '#1E2430', 3, fill='#D9A86C') + path(f'M{x},{y - 27} q26,0 26,25 q-2,22 -19,26 h-14 q-17,-4 -19,-26 q0,-25 26,-25 Z', '#1E2430', 4, fill=col)
    bx, by, ty = 122, 140, 216
    ball = lambda x, y: circ(x, y, 10, '#FFFFFF', stroke='#1E2430', sw=3)  # noqa: E731
    burst = path(''.join(f'M{num(bx + 26 * math.cos(v), 1)},{num(by + 26 * math.sin(v), 1)} L{num(bx + 48 * math.cos(v), 1)},{num(by + 48 * math.sin(v), 1)}' for v in (k * math.pi / 5 for k in range(10))), RED, 7, cap='round')
    trail = path(f'M{bx + 26},{by + 8} L356,{ty - 6}', '#FFFFFF', 7, cap='round', dash='26 12')
    # 抛球 0.55 秒，扣杀 0.2 秒过网，弹出右边，再从左边回到手里
    fly = [(0, 0, 0), (0.28, 0, -58, OUT), (0.55, 0, 0, IN), (0.75, 378 - bx, ty - by), (1.05, CW + 60 - bx, 60 - by), (1.06, -bx - 60, 0), (2.2, -bx - 60, 0), (2.6, 0, 0, OUT)]
    layers = [glide(fly, ball(bx, by)), turn([(0, 0), (0.4, -34, EASE), (0.55, 30, IN), (0.9, 0, EASE)], 88, 222, paddle(88, 182, '#C65D3B')),
              turn([(0, 0), (0.95, 0), (1.12, 46, OUT), (1.6, 0, EASE)], 498, 220, paddle(498, 180, '#1E2430')),
              flash(0.55, 0.78, burst + trail), flash(1.0, 2.0, tag(c, 292, 148, '扣杀得分！', RED, size=40, h=64, pad=24, anchor='middle')), *seal_layer(c, b.get('seal'), 1.2, at=(TX, top))]
    tl = ClickTL(2.7)
    c.over.append(group(button(c, 292, H - 38, 210, '扣杀', 58, 30) + again(tl, layers, hot(0, 0, CW, H, 'smash')), TX, top))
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


# ---------------------------------------------------------------- 洗碗：五个盘子，点一下洗一个
def dishes(c, top, b):
    H, N = b.get('height', 372), 5
    a = [rect(0, 0, CW, H, '#2B3350', 18)]
    tiles = ''.join(f'M0,{y} H{CW} ' for y in range(34, 240, 36)) + ''.join(f'M{x},0 V240 ' for x in range(36, CW, 48))
    a.append(path(tiles.strip(), '#39436A', 2.5))
    kx, ky = 500, 62
    a += [circ(kx, ky, 42, '#FFFDF4', stroke='#0F1424', sw=6), path(f'M{kx},{ky - 33} v7 M{kx},{ky + 26} v7 M{kx - 33},{ky} h7 M{kx + 26},{ky} h7', '#5F636B', 4, cap='round'),
          group(path('M0,0 V-18', '#1E2430', 6, cap='round', tf='rotate(300)') + group(loop_t('rotate', '0;360', 4) + path('M0,0 V-27', '#C65D3B', 4, cap='round')) + circ(0, 0, 5, '#1E2430'), kx, ky)]
    a.append(bust(276, 252, 'east', 3.2, 3.2, 1.16, arms=False, cloth='#C65D3B', cloth_d='#9A4327', collar='shirt'))
    a.append(path('M246,252 V196 Q246,190 252,190 H300 Q306,190 306,196 V252 Z', fill='#FFFDF4') + path('M252,190 L244,166 M300,190 L308,166', '#FFFDF4', 5))
    a += [rect(0, 246, CW, 24, '#AEB8C8'), rect(0, 246, CW, 6, '#D8DEE8'), floor(CW, 270, H, '#79859C'),
          path('M170,254 H414 L396,342 H188 Z', fill='#5A6680'), path('M182,272 H402 L390,334 H194 Z', fill='#8FC9D6')]
    a.append(path('M392,246 V176 q0,-24 -24,-24 q-24,0 -24,24 v10', '#D8DEE8', 11, cap='round', join='round'))
    a.append(path('M344,192 V272', '#CFEFF5', 6, cap='round', dash='10 9', inner=loop('stroke-dashoffset', '0;-38', 0.8)))
    a.append(path('M222,214 Q214,250 236,276 M330,214 Q338,250 316,276', '#C65D3B', 22, cap='round'))
    foam = ''.join(circ(x, y, r, '#FFFFFF', op=0.94) for x, y, r in ((206, 274, 18), (236, 266, 23), (272, 274, 18), (308, 266, 23), (346, 274, 19), (376, 270, 18), (222, 290, 14), (292, 290, 15), (362, 290, 13)))
    a.append(group(loop_t('translate', '0 0;0 4;0 0', 2.4) + foam))
    a += [c.label(84, H - 60, '要洗的', 25, '#FFFFFF', 800), c.label(500, H - 60, '洗好的', 25, '#FFFFFF', 800), c.label(26, 58, "Denny's", 34, '#FFD977', 900, anchor='start'),
          c.label(26, 92, '波特兰 · 夜班', 24, '#D8D2C4', 700, anchor='start')]
    c.add(group(''.join(a), TX, top))

    def plate(x, y, w=112, dirty=False):
        s = f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(w / 2)}" ry="10" fill="#FFFFFF" stroke="#5F6B85" stroke-width="2.5"/>'
        return s + (path(f'M{n(x - 24)},{n(y - 1)} q9,-6 17,0 t17,0', '#B5743B', 5, cap='round') if dirty else '')
    tl, steps, btn = ClickTL(1.3), '', button(c, 292, H - 36, 330, '点五下，替他洗完', 56, 28)
    for k in reversed(range(N)):           # 最上面那只先洗，先画的压在底下
        lx, ly, ry = 84 + (3 if k % 2 else -3), 240 - 16 * (N - 1 - k), 240 - 19 * k
        rx = 500 + (3 if k % 2 else -3)
        go = [(0, lx - rx, ly - ry), (0.22, 276 - rx, 196 - ry, EASE), (0.36, 276 - rx, 280 - ry), (0.5, 262 - rx, 276 - ry), (0.64, 290 - rx, 280 - ry), (0.78, 276 - rx, 196 - ry), (1.0, 0, 0, EASE)]
        smear = path(f'M{rx - 24},{ry - 1} q9,-6 17,0 t17,0', '#B5743B', 5, cap='round')
        layers = [glide(go, plate(rx, ry)), glide(go[:4] + [(0.51, 3000, 0)], smear), boom(0.38, 276, 262, 24, 84, '#FFFFFF', 7)]
        if k == N - 1:
            layers.append(pop(1.0, 292, H - 36, tag(c, 292, H - 36, '收工，回去读书', '#FFFDF4', ink=TAP_INK, size=30, h=54, pad=26, anchor='middle')))
        steps += once(tl, plate(lx, ly, dirty=True) + (btn if k == N - 1 else ''), [(hot(0, 0, CW, H, f'plate{k}'), layers + seal_layer(c, b.get('seal'), 0.9, (k, N), at=(TX, top)))])
    c.over.append(group(steps, TX, top))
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
    c.add(tl.ripple(SPINE, Y(cap_y), t1, 20, 74, ceo['color'], 6, 0.9))
    c.story(6)
    led(c, Y(918), scr['_next'][1], scr['_next'][0])


# ---------------------------------------------------------------- 方块塞不进三角孔：点多少次都塞不进
def square_peg(c, top, b):
    H, T, by = b.get('height', 372), c.T, 212
    a = [rect(0, 0, CW, H, '#EFE4D0', 18), floor(CW, by, H, '#3E5C8A'), rect(0, by, CW, 12, '#6D8BBB')]
    for x in (168, 416):
        a.append(path(f'M{x - 60},{by + 14} H{x + 60} L{x},{by + 92} Z', '#1C2C49', 6, fill='#22365A', join='round'))
    a += [tag(c, 22, 40, b['left'], '#C65D3B', size=25, h=40), tag(c, CW - 22, 40, b['right'], '#2C6E6A', size=25, h=40, anchor='end')]
    c.add(group(''.join(a), TX, top))
    s, qx, qy, tx, ty = 46, 168, 116, 416, by + 52
    quad = (rect(qx - s, qy - s, 2 * s, 2 * s, '#C65D3B', 6, stroke=T['INK'], sw=5)
            + path(f'M{n(qx - s / 3)},{qy - s} v{2 * s} M{n(qx + s / 3)},{qy - s} v{2 * s} M{qx - s},{n(qy - s / 3)} h{2 * s} M{qx - s},{n(qy + s / 3)} h{2 * s}', '#F2B79C', 2.5)
            + rect(qx - 41, qy - 20, 82, 40, '#FFFDF4', 6) + c.label(qx, qy + 11, 'NV1', 30, T['INK'], 900))
    tri = path(f'M{tx - 54},{ty - 40} h108 l-54,74 Z', T['INK'], 5, fill='#3B8F87', join='round') + c.label(tx, ty - 11, '对手', 27, '#FFFFFF', 900)
    dn = by - s - qy
    tl = ClickTL(2.6)
    bump = lambda t, d: [(t, 0, 0), (t + 0.22, 0, dn, IN), (t + 0.42, d, -14, OUT), (t + 0.55, 0, 0, EASE)]  # noqa: E731
    pos = [(0, 0, 0)] + bump(0.05, 10)[1:] + bump(0.72, -12) + bump(1.4, 0)
    ang = [(0, 0), (0.27, 0), (0.45, 12, OUT), (0.6, 0), (0.94, 0), (1.12, -16, OUT), (1.27, 0), (1.62, 0), (1.8, 9, OUT), (1.95, 0)]
    move = toss(pos, ang, qx, qy, quad)
    bad = pop(1.95, qx + 84, qy - 54, circ(qx + 84, qy - 54, 27, RED) + path(f'M{qx + 74},{qy - 64} l20,20 m0,-20 l-20,20', '#FFFFFF', 7, cap='round'))
    left = again(tl, [move, boom(0.27, qx, by + 4, 20, 80, '#FFFFFF', 6), boom(0.94, qx, by + 4, 20, 80, '#FFFFFF', 6), bad, *seal_layer(c, b.get('seal'), 2.1, at=(TX, top))], hot(0, 60, 292, H - 60, 'peg'))
    tl2 = ClickTL(1.1)
    good = circ(tx + 78, ty - 60, 27, '#2C6E6A', stroke='#FFFFFF', sw=3) + path(f'M{tx + 67},{ty - 60} l8,9 l14,-17', '#FFFFFF', 7, cap='round', join='round')
    right = once(tl2, group(tri, 0, 116 - ty) + button(c, 416, H - 34, 236, '放三角形', 56, 28, breathe=False), [(hot(292, 60, 292, H - 60, 'tri'), [slide(0, 0.45, 0, 116 - ty, tri, IN), boom(0.45, tx, by + 6, 20, 84, '#FFFFFF', 6), pop(0.55, tx + 78, ty - 60, good)])])
    c.over.append(group(button(c, 168, H - 34, 236, '再塞一次', 56, 28) + left + right, TX, top))
    return H


# ---------------------------------------------------------------- 第一块 GPU
def gpu_chip(c, top, b):
    H = b.get('height', 258)
    a = [rect(0, 0, CW, H, '#17231F', 18), path(''.join(f'M0,{y} H{CW} ' for y in range(28, H, 28)) + ''.join(f'M{x},0 V{H} ' for x in range(28, CW, 28)), '#1F302A', 1.6)]
    cx, cy = 292, 120
    # 左边线框三角形流进来，右边变成填色的
    d = 'M-22,16 L0,-20 L22,16 Z'
    cols = ['#76B900', '#D4A24C', '#E58A63', '#7CC2A8']
    for i in range(6):
        beg = i * 0.6
        y = cy + (-40, 8, 52, -16, 34, -48)[i]
        a.append(group(loop_t('translate', f'34 {y};{cx - 96} {cy}', 3.6, beg) + loop('opacity', '0;1;1;0', 3.6, beg, '0;0.16;0.9;1') + path(d, '#8FA59B', 3, join='round'), 60 + 20 * i, y, op=0))
        a.append(group(loop_t('translate', f'{cx + 96} {cy};{CW - 34} {y}', 3.6, beg + 1.8) + loop('opacity', '0;1;1;0', 3.6, beg + 1.8, '0;0.1;0.84;1') + path(d, '#FFFFFF', 2.5, fill=cols[i % 4], join='round'), CW - 60 - 20 * i, y, op=0))
    a.append(chip(cx - 100, cy - 74, 200, 148, fill='#0E1613', core='#26352F', pins=10, rx=14))
    a.append(rect(cx - 76, cy - 56, 152, 112, 'none', 10, stroke='#76B900', sw=3, inner=loop('opacity', '1;0.25;1', 2.2)))
    a.append(c.label(cx, cy - 11, 'GeForce', 30, '#FFFFFF', 900) + c.label(cx, cy + 38, '256', 52, '#A6E22E', 900))
    a += [c.label(22, 38, '三角形进去', 25, '#AFC2B8', 800, anchor='start'), c.label(CW - 22, 38, '画面出来', 25, '#AFC2B8', 800, anchor='end'),
          c.label(cx, H - 20, b['caption'], 27, '#FFFFFF', 800)]
    c.add(group(''.join(a), TX, top))
    return H


# ---------------------------------------------------------------- CPU 和 GPU 赛跑
def race(c, top, b):
    H, T, ck = b.get('height', 424), c.T, Clock(6.6)
    PH, p, s = H - 78, 30, 25
    a = [rect(0, 0, 284, PH, '#EFE4D0', 18), rect(300, 0, 284, PH, '#17231F', 18)]
    cells = [(r, k) for r in range(8) for k in range(8)]
    lx, gx = 142 - 7 * p // 2, 442 - 7 * p // 2
    a += [path(''.join(f'M{lx - 12 + p * k},{66 + p * r}h{s}' for r, k in cells), '#D9CBB0', s),
          path(''.join(f'M{gx - 12 + p * k},{66 + p * r}h{s}' for r, k in cells), '#2C4038', s)]
    a += [c.label(142, 40, 'CPU', 34, T['INK'], 900), c.label(442, 40, 'GPU', 34, '#FFFFFF', 900)]
    a += [c.label(142, PH - 18, '一格一格算，6 秒', 25, T['INK'], 800), c.label(442, PH - 18, '一起算，眨眼就完', 25, '#FFFFFF', 800)]
    c.add(group(''.join(a), TX, top))
    run = ''.join(path(f'M{lx - 12 + p * k},{66 + p * r}h{s}', '#C65D3B', s, dash=ck.on(0.3 + 0.094 * i)) for i, (r, k) in enumerate(cells))
    rnd = random.Random(5)
    mix = cells[:]
    rnd.shuffle(mix)
    run += ''.join(path(''.join(f'M{gx - 12 + p * k},{66 + p * r}h{s}' for r, k in mix[j::4]), ('#A6E22E', '#76B900', '#8FD14F', '#C5F06B')[j], s, dash=ck.on(0.3 + 0.07 * j)) for j in range(4))
    cover_l = path(f'M20,{PH - 26} H264', '#EFE4D0', 38, dash=ck.off(6.3)) + path(f'M320,{PH - 26} H564', '#17231F', 38, dash=ck.off(0.62))
    core = nest(ClickTL(6.6), seal_layer(c, b.get('seal'), 1.0, at=(TX, top)), hot(0, 0, CW, H, 'race'), up=stay)
    c.over.append(group(button(c, 292, H - 36, 300, '开跑，看谁快', 60, 30) + ck.wrap(run + cover_l + core), TX, top))
    return H


# ---------------------------------------------------------------- 让 AlexNet 认三张图
LEOPARD = ['..............', '..##......##..', '.#oo#....#oo#.', '.#o########o#.', '..#oxooooxo#..', '..#oooxxooo#..', '.#xo##oo##ox#.', '.#oo#eooe#oo#.', '.#xooooooooox#', '.#ooow##wooo#.', '..#xow##wox#..', '..#ooowwooo#..', '...##oooo##...', '.....####.....']
SHIP = ['ssssssssssssss', 'ssssssssssssss', 'sssssssssswwss', 'ssyyggrrsswwss', 'ssyyggrrsswwws', 'ssrryyggsswwws', 'ssrryyggsswwws', 'ssggrryysswwws', 'hhhhhhhhhhhhhh', 'shhhhhhhhhhhhs', 'sshhhhhhhhhhss', 'bbbbbbbbbbbbbb', 'bbbbbbbbbbbbbb', 'bbbbbbbbbbbbbb']
CHERRY = ['...kk....kk...', '..kkwwwwwwkk..', '..kwwkwwwwwk..', '..kwwwwwwkwk..', '...wkwwwwkw...', '...wwwwwwwt...', '.rrrwwkkwrrrr.', 'rrrrrwwwrrrrrr', 'rhrrrr..rhrrrr', 'rrrrrr..rrrrrr', '.rrrr....rrrr.', '..............', '..............', '..............']
PIX = {'o': '#E9B04A', 'x': '#7A4A1C', '#': '#3A2616', 'w': '#FFFDF4', 'e': '#FFF3D6', 'k': '#1E2430', 'r': '#C0302B', 'h': '#F3A79B', 't': '#4E7A3A', 'y': '#D4A24C', 'g': '#2C6E6A', 'b': '#3E6C8C'}


def photos(c, top, b):
    """三张照片，点一张让它认一张。items = [[图, 它的答案, 说明, 对不对]…]"""
    H, tl = b.get('height', 296), ClickTL(1.6)
    a = [rect(0, 0, CW, H, '#1D2A45', 18), c.label(292, 32, b['title'], 25, '#CFD8EA', 700)]
    art = {'leopard': (LEOPARD, '#A9C48F'), 'ship': (SHIP, '#BFD9E6'), 'cherry': (CHERRY, '#CFE3C4')}
    out = ''
    for i, (name, ans, note, ok) in enumerate(b['items']):
        x = 24 + i * 188
        px0, py0 = x + 3, 46
        rows, bg = art[name]
        a.append(rect(px0, py0, 154, 154, bg, 8, stroke='#FFFFFF', sw=6))
        for ch in sorted(set(''.join(rows)) - {'.', 's'}):
            col = PIX[ch] if not (name == 'ship' and ch in 'rh') else {'r': '#C65D3B', 'h': '#A8322D'}[ch]
            px = ''.join(f'M{px0 + 11 * m.start()},{num(py0 + 5.5 + 11 * r, 1)}h{11 * len(m.group())}' for r, row in enumerate(rows) for m in re.finditer(re.escape(ch) + '+', row))
            a.append(path(px, col, 11.4))
        a.append(rect(px0, py0, 154, 154, 'none', 8, stroke='#FFFFFF', sw=6))
        cx = x + 80
        prompt = button(c, cx, 250, 156, '认一下', 58, 27, breathe=i == 0)
        scan = path(f'M{px0 + 5},{py0 + 4} h144', TAP, 7, cap='round')
        mark = circ(px0 + 148, py0 + 148, 23, '#2C6E6A' if ok else TAP, stroke='#FFFFFF', sw=4) + (path(f'M{px0 + 138},{py0 + 148} l7,8 l13,-15', '#FFFFFF', 6, cap='round', join='round') if ok else c.label(px0 + 148, py0 + 159, '?', 32, TAP_INK, 900))
        text = c.label(cx, 244, ans, c.fit(ans, 34, 900, 172), '#FFFFFF' if ok else '#FFD977', 900) + c.label(cx, 277, note, c.fit(note, 23, 700, 176, lo=20), '#CFD8EA', 700)
        out += once(tl, prompt, [(hot(x - 4, 40, 170, H - 46, f'photo{i}'), [glide([(0, 0, 0), (0.45, 0, 146, EASE), (0.85, 0, 0, EASE), (0.86, 3000, 0)], scan),
                                                                            fade(0.9, text), pop(0.95, px0 + 148, py0 + 148, mark), *seal_layer(c, b.get('seal'), 1.1, (i, 3), at=(TX, top))])])
    c.add(group(''.join(a), TX, top))
    c.over.append(group(out, TX, top))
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
    c.add(tl.ripple(SPINE, Y(go_y), t1, 18, 70, '#FFC457', 6, 0.9))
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


BLOCKS = {'words': words, 'dorm': dorm, 'pingpong': pingpong, 'snake': snake, 'dishes': dishes, 'square_peg': square_peg,
          'gpu_chip': gpu_chip, 'race': race, 'photos': photos}
SCREENS = {'diner': diner, 'suspended': suspended}
