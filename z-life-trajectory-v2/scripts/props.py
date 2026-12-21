"""场景里反复用到的道具：人物半身像、热气、咖啡、星月、云、树、飞机、芯片、硬币、信封、报纸……

全部是返回 SVG 字符串的函数，坐标是局部坐标，外面用 group(…, x, y) 摆放。
"""
import math
import random

from core import circ, el, group, loop, loop_t, n, num, path, rect


# ---------------------------------------------------------------- 人
LOOKS = {
    'east': dict(cloth='#3E5C8A', cloth_d='#2E4669', skin='#EDC39B', skin_d='#D9A87C', hair='#17130F', style='part', collar='shirt'),
    'curl': dict(cloth='#7D8F47', cloth_d='#5F6F33', skin='#F3CFB2', skin_d='#DDB08E', hair='#4B2F1F', style='curl', collar='tee'),
    'suit': dict(cloth='#8C5E86', cloth_d='#6C4468', skin='#F4D3BA', skin_d='#E0B496', hair='#9A6A3C', style='short', collar='tie'),
    'boy': dict(cloth='#B5543A', cloth_d='#8E3E29', skin='#F5D3B8', skin_d='#E2B392', hair='#6B4A2E', style='part', collar='tee'),
    'old': dict(cloth='#2F3B45', cloth_d='#1D5A45', skin='#F3CDB3', skin_d='#DFAF92', hair='#E3E0D8', style='short', collar='tie', glasses=True),
    'woman': dict(cloth='#C9797A', cloth_d='#A65A5C', skin='#F5D3B8', skin_d='#E2B392', hair='#5A3A26', style='long', collar='tee'),
}


def bust(x, y, look='east', dur=4.2, swing=2.5, s=1.0, arms=True, **over):
    """正面半身人，y 是桌面（或窗台）高度，头顶在 y-152*s。没有五官，靠发型、眼镜和衣领区分。"""
    k = dict(LOOKS[look] if isinstance(look, str) else look, **over)
    cloth, cd, skin, sd, hair, style = k['cloth'], k['cloth_d'], k['skin'], k['skin_d'], k['hair'], k.get('style')
    g = []
    if style == 'long':
        g.append(path('M-31,-112 Q-36,-150 0,-151 Q36,-150 31,-112 L36,-62 Q18,-54 0,-54 Q-18,-54 -36,-62 Z', fill=hair))
    g.append(path('M-56,4 V-34 Q-56,-66 -24,-74 L24,-74 Q56,-66 56,-34 V4 Z', fill=cloth))
    h = [rect(-10, -92, 20, 28, sd, 9), circ(-26, -112, 5.5, sd), circ(26, -112, 5.5, sd),
         path('M-26,-122 Q-26,-142 0,-142 Q26,-142 26,-122 V-106 Q26,-82 0,-82 Q-26,-82 -26,-106 Z', fill=skin)]
    if style == 'part':
        h.append(path('M-29,-108 Q-34,-150 2,-152 Q36,-150 29,-108 Q27,-122 20,-128 Q2,-124 -10,-134 Q-22,-128 -25,-120 Z', fill=hair))
    elif style == 'curl':
        h += [circ(hx, hy, hr, hair) for hx, hy, hr in ((-22, -130, 11), (-10, -141, 12), (6, -143, 12), (20, -133, 11), (27, -120, 7), (-28, -119, 7))]
    elif style == 'long':
        h.append(path('M-29,-104 Q-34,-149 2,-151 Q34,-149 29,-104 Q24,-126 4,-132 Q-18,-128 -29,-104 Z', fill=hair))
    elif style == 'bald':
        h.append(path('M-28,-108 Q-32,-122 -25,-130 Q-26,-116 -24,-108 Z M28,-108 Q32,-122 25,-130 Q26,-116 24,-108 Z', fill=hair))
    else:
        h.append(path('M-28,-112 Q-30,-148 0,-149 Q30,-148 28,-112 Q24,-128 14,-131 H-14 Q-24,-128 -28,-112 Z', fill=hair))
    if k.get('glasses'):
        h.append(path('M-21,-113 h16 v10 q0,4 -4,4 h-8 q-4,0 -4,-4 Z M5,-113 h16 v10 q0,4 -4,4 h-8 q-4,0 -4,-4 Z M-5,-109 h10', '#3A342E', 3, fill='#FFFFFF', join='round'))
    sway = loop_t('rotate', f'{-swing} 0 -84;{swing} 0 -84;{-swing} 0 -84', dur, times='0;0.5;1', splines='0.4 0 0.6 1;0.4 0 0.6 1') if swing else ''
    g.append(group(sway + ''.join(h)))
    collar = k.get('collar')
    if collar == 'shirt':
        g.append(path('M-17,-75 L0,-52 L17,-75 L26,-70 L12,-44 L0,-56 L-12,-44 L-26,-70 Z', fill='#FFFFFF'))
    elif collar == 'tie':
        g.append(path('M-16,-75 L0,-48 L16,-75 Z', fill='#FFFFFF') + path('M-4,-66 h8 l4,34 l-8,10 l-8,-10 Z', fill=cd))
    elif collar == 'jacket':
        g.append(path('M-15,-76 L0,-58 L15,-76 Z', fill='#2B2B2F') + path('M0,-58 V2 M-26,-73 L-6,-40 L0,-48 M26,-73 L6,-40 L0,-48', cd, 5, join='round'))
    else:
        g.append(path('M-17,-75 Q0,-52 17,-75', cd, 7, cap='round'))
    if arms:
        g.append(path('M-38,-46 V-27 Q-38,-17 -28,-17 H-16 M38,-46 V-27 Q38,-17 28,-17 H16', cd, 4.5, cap='round', join='round'))
        g.append(rect(-19, -16, 19, 14, skin, 7) + rect(1, -16, 19, 14, sd, 7))
    return group(''.join(g), x, y, tf=None if s == 1 else f'scale({num(s, 3)})')


def steam(x, y, begin=0.0, color='#FFFFFF'):
    out = ''
    for j, dx in enumerate((-4, 4)):
        b = begin + j * 0.6
        out += path(f'M{n(x + dx)},{n(y)} q-5,-7 0,-14 q5,-7 0,-14', color, 3, cap='round', op=0.55,
                    inner=loop_t('translate', '0 4;0 -10', 2.4, b) + loop('opacity', '0;0.75;0', 2.4, b))
    return out


def mug(x, y, begin=0.0, cup='#FFFFFF'):
    return (steam(x, y - 22, begin) + path(f'M{n(x + 11)},{n(y - 14)} q11,0 9,7 q-2,6 -10,4', cup, 3.5)
            + path(f'M{n(x - 13)},{n(y - 19)} h26 v15 q0,4 -5,4 h-16 q-5,0 -5,-4 Z', fill=cup) + rect(x - 13, y - 19, 26, 4, '#5A3A28', 2))


# ---------------------------------------------------------------- 天气和自然
def stars(pts, color='#FFF6DD', seed=11):
    rnd = random.Random(seed)
    out = []
    for x, y in pts:
        r = rnd.choice([1.8, 2.2, 2.8])
        out.append(circ(x, y, r, color, loop('opacity', '0.9;0.15;0.9', 2 + rnd.random() * 2.4, rnd.random() * 2), op=0.9))
    return ''.join(out)


def moon(x, y, r=25, color='#F4E6BD', spot='#E2CF9C'):
    return (circ(x, y, r * 1.5, color, op=0.12) + circ(x, y, r, color) + circ(x - r * 0.36, y - r * 0.24, r * 0.2, spot)
            + circ(x + r * 0.28, y + r * 0.32, r * 0.14, spot))


def cloud(x, y, s=1.0, fill='#FFFFFF', op=1.0):
    return group(path('M-34,14 Q-52,14 -50,0 Q-48,-12 -34,-11 Q-30,-30 -8,-28 Q8,-27 13,-14 Q32,-20 40,-4 Q46,14 26,14 Z', fill=fill, op=op), x, y,
                 tf=None if s == 1 else f'scale({num(s, 2)})')


def tree(x, y, s=1.0, leaf='#5E8C61', dark='#47704C', trunk='#7A5236'):
    """圆冠树，y 是地面。"""
    return group(rect(-5, -34, 10, 34, trunk) + circ(0, -58, 32, leaf) + circ(-20, -42, 20, leaf) + circ(21, -42, 19, dark) + circ(8, -66, 18, dark, op=0.5),
                 x, y, tf=None if s == 1 else f'scale({num(s, 2)})')


def pine(x, y, s=1.0, leaf='#3F6F58', trunk='#6B4A33'):
    return group(rect(-4, -12, 8, 12, trunk) + path('M0,-86 L20,-52 H11 L27,-28 H15 L32,-10 H-32 L-15,-28 H-27 L-11,-52 H-20 Z', fill=leaf),
                 x, y, tf=None if s == 1 else f'scale({num(s, 2)})')


def palm(x, y, s=1.0, leaf='#4E8A5E', trunk='#8A5F3C'):
    fr = ''.join(path(f'M0,-84 Q{a},{b} {c},{d}', leaf, 9, cap='round') for a, b, c, d in
                 ((-20, -112, -46, -88), (20, -112, 46, -88), (-14, -100, -36, -62), (14, -100, 36, -62), (-4, -118, -14, -124)))
    return group(path('M0,0 Q-8,-40 0,-84', trunk, 8, cap='round') + fr, x, y, tf=None if s == 1 else f'scale({num(s, 2)})')


def waves(x0, x1, y, h, color, dur=5.0, amp=6, step=44, op=None, r=0, begin=0):
    """一层水面：上沿原地起伏，两头不出界，下面填满到 y+h。r 是底部两个圆角。"""
    k = max(2, round((x1 - x0) / step))
    half = (x1 - x0) / k
    foot = f'V{n(y + h - r)} ' + (f'q0,{r} {-r},{r} H{n(x0 + r)} q{-r},0 {-r},{-r} Z' if r else f'H{n(x0)} Z')
    shape = lambda v: f'M{n(x0)},{n(y)} q{num(half / 2, 2)},{v} {num(half, 2)},0 ' + f't{num(half, 2)},0 ' * (k - 1) + foot  # noqa: E731
    return path(shape(-amp), fill=color, op=op, inner=loop('d', f'{shape(-amp)};{shape(amp)};{shape(-amp)}', dur, begin, '0;0.5;1', splines='0.4 0 0.6 1;0.4 0 0.6 1'))


def floor(w, y, h, color, r=18):
    """插画卡片的地面：从 y 一直铺到底边 h，底部两个角跟着卡片圆角走。"""
    return path(f'M0,{n(y)} H{n(w)} V{n(h - r)} q0,{r} {-r},{r} H{r} q{-r},0 {-r},{-r} Z', fill=color)


# ---------------------------------------------------------------- 交通
def plane(s=1.0, color='#FFFFFF', edge='#1E2430'):
    """朝右飞的客机，中心在 (0,0)。"""
    return group(path('M34,0 Q34,-7 22,-7 H8 L-10,-34 H-20 L-10,-7 H-24 L-34,-18 H-40 L-36,0 L-40,18 H-34 L-24,7 H-10 L-20,34 H-10 L8,7 H22 Q34,7 34,0 Z', edge, 3, fill=color, join='round')
                 + path('M20,-3 h5 M-6,-1.5 h20', edge, 2.4, cap='round', dash='3 5'), tf=None if s == 1 else f'scale({num(s, 2)})')


# ---------------------------------------------------------------- 物件
def chip(x, y, w, h, fill='#2B3A33', core='#3D5248', pin='#D4A24C', pins=9, rx=12):
    """芯片：四边金手指、中间一块核心。左上角在 (x,y)。"""
    sx, sy = w / pins, h / pins
    leg = ''.join(f'M{n(x + sx * (i + 0.5))},{n(y - 12)} v{n(h + 24)} ' for i in range(pins)) + ''.join(f'M{n(x - 12)},{n(y + sy * (i + 0.5))} h{n(w + 24)} ' for i in range(pins))
    return path(leg.strip(), pin, 5.5) + rect(x, y, w, h, fill, rx) + rect(x + w * 0.13, y + h * 0.13, w * 0.74, h * 0.74, core, rx * 0.7)


def coin(x, y, r, s, size, fill='#D4A24C', ink='#1E2430'):
    return circ(x, y, r, fill, stroke=ink, sw=3.5) + el('text', s, x=x, y=y + size * 0.36, font_size=size, fill=ink, font_weight='900', text_anchor='middle').replace('font_', 'font-').replace('text_', 'text-')


def envelope(x, y, w, h, fill='#FFFDF6', ink='#1E2430'):
    return rect(x, y, w, h, fill, 6, stroke=ink, sw=3) + path(f'M{n(x + 3)},{n(y + 4)} L{n(x + w / 2)},{n(y + h * 0.56)} L{n(x + w - 3)},{n(y + 4)}', ink, 3, join='round')


def paper_roll(s=1.0, ink='#1E2430'):
    """卷起来的报纸，中心在 (0,0)。"""
    return group(rect(-22, -8, 44, 16, '#FBF8EE', 8, stroke=ink, sw=3) + path('M-10,-3 h22 M-10,3 h16', ink, 2, op=0.6) + rect(-4, -9.5, 7, 19, '#B5543A', 2),
                 tf=None if s == 1 else f'scale({num(s, 2)})')


def pill(c, x, y, s, fill, size=23, ink='#FFFFFF', h=36, pad=17, edge='#FFFFFF'):
    """圆角标签，中心在 (x,y)。"""
    w = c.tw(s, size, 800) + pad * 2
    return rect(x - w / 2, y - h / 2, w, h, fill, h / 2, stroke=edge, sw=3 if edge else None) + c.label(x, y + size * 0.36, s, size, ink, 800)


def tag(c, x, y, s, fill, ink='#FFFFFF', size=24, h=38, pad=14, anchor='start'):
    """方角标签，y 是中线。"""
    w = c.tw(s, size, 800) + pad * 2
    x = x if anchor == 'start' else (x - w if anchor == 'end' else x - w / 2)
    return rect(x, y - h / 2, w, h, fill, 8) + c.label(x + w / 2, y + size * 0.36, s, size, ink, 800)


def rays(x, y, r0, r1, k=12, color='#D4A24C', w=4, dur=9):
    d = ''.join(f'M{n(r0 * math.cos(a))},{n(r0 * math.sin(a))} L{n(r1 * math.cos(a))},{n(r1 * math.sin(a))} ' for a in (2 * math.pi * i / k for i in range(k)))
    return group(path(d.strip(), color, w, cap='round', inner=loop_t('rotate', '0;360', dur)), x, y)
