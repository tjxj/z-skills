"""点一下就动：公众号里能用的点击交互。

公众号会删掉脚本和 id，点击只剩一种写法能用：动画写 begin="click"，读者点中的元素在它里面，它就开演。
所以每个互动都是一摞嵌套的 <g>：最里面是透明的热区，外面一层套一层，各演各的。规矩有四条。

1. 热区放最里层、画在最上面，谁盖住它谁就把点击吃掉。
2. 点之前是一张完整的静态图，点之后也停在一张完整的静态图上，不点也读得完。
3. 揭晓的内容先放在画布右边 1000 的地方，点中之后整组往左挪 1000。透明度为 0 的东西照样挡点击，放远才安全。
4. 二选一、三选一点过一次就锁住：外层的 visibility 变成 hidden，热区跟着失效，揭晓内容自己写了 visible，不受影响。
"""
from core import EASE, INF, OUT, TL, circ, group, loop_t, n, num, path, rect

TAP, TAP_D, TAP_INK, RED = '#F2B705', '#B88700', '#1E2430', '#B8322A'      # 黄色只给能点的东西和点亮的灯
AWAY, G = 1000, 99999
CLICK = 'begin="click" fill="freeze" restart="whenNotActive"'
SHIFT = f'<animateTransform attributeName="transform" type="translate" values="-{AWAY} 0;-{AWAY} 0" dur="0.1s" {CLICK}/>'


class ClickTL(TL):
    """写法和 TL 一样，点了才走，走一遍停在最后一帧。只能挂在热区的祖先上。"""

    def _tail(self, ps, mode=None):
        return super()._tail(ps, mode).replace(INF, CLICK)


def hot(x, y, w, h, tag):
    """透明热区。手机上 1 个单位约 0.48 像素，宽高都要 92 以上手指才点得准。"""
    return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="#000" fill-opacity="0" data-tap="{tag}"/>'


def lift(s):
    """揭晓内容放到画布外，并且不跟着外层一起隐藏。"""
    return f'<g visibility="visible" transform="translate({AWAY} 0)">{s}</g>' if s else ''


def stay(s):
    return s


# ---------------------------------------------------------------- 层：点中之后各演各的
# 每个层都是 (tl, up, core) -> str：up 是 lift 或 stay，core 是更里面的层，最里面是热区
def now(inner):
    """点中立刻出现。"""
    return lambda tl, up, core: up(inner) + core


def fade(t, inner, d=0.3):
    """t 秒淡入。"""
    return lambda tl, up, core: group(tl.anim('opacity', [(0, 0), (t, 0), (t + d, 1)]) + up(inner) + core, op=0)


def pop(t, x, y, inner):
    """t 秒绕 (x,y) 弹出来，inner 用绝对坐标画。"""
    def f(tl, up, core):
        cx = x + (AWAY if up is lift else 0)
        sc = tl.move('scale', [(0, '0.01'), (t, '0.01'), (t + 0.18, '1.14', OUT), (t + 0.42, '1', EASE)])
        op = tl.anim('opacity', [(0, 0), (t, 0), (t + 0.02, 1)])
        return (f'<g transform="translate({n(cx)} {n(y)})"><g opacity="0">{op}{sc}'
                f'<g transform="translate({n(-cx)} {n(-y)})">{up(inner)}{core}</g></g></g>')
    return f


def draw(t0, t1, ln, inner, ease=EASE):
    """描边从头画到尾。inner 里的线写 dash=f'{ln + 2} 99999'。"""
    return lambda tl, up, core: ('<g stroke-dashoffset="0">' + tl.anim('stroke-dashoffset', [
        (0, round(ln + 3)), (t0, round(ln + 3)), (t1, 0, ease)]) + up(inner) + core + '</g>')


def glide(pts, inner, mode=None):
    """按 pts=[(秒, dx, dy, 可选缓动)…] 平移。更里面的层反着挪，互相抵消。"""
    def f(tl, up, core):
        def go(s):
            return tl.move('translate', [(p[0], f'{n(s * p[1])} {n(s * p[2])}', *p[3:]) for p in pts], mode)
        return group(go(1) + up(inner) + group(go(-1) + core))
    return f


def slide(t0, t1, dx, dy, inner, ease=EASE):
    """从 (dx,dy) 滑回原位。"""
    return glide([(0, dx, dy), (t0, dx, dy), (t1, 0, 0, ease)], inner)


def turn(pts, cx, cy, inner):
    """按 pts=[(秒, 角度, 可选缓动)…] 绕 (cx,cy) 转。"""
    def f(tl, up, core):
        x = cx + (AWAY if up is lift else 0)

        def go(s, at):
            return tl.move('rotate', [(p[0], f'{n(s * p[1])} {n(at)} {n(cy)}', *p[2:]) for p in pts])
        return group(go(1, x) + up(inner) + group(go(-1, x) + core))
    return f


def toss(pts, spin, cx, cy, inner):
    """一边按 pts 平移，一边按 spin=[(秒, 角度, 可选缓动)…] 绕自己的中心 (cx,cy) 转。"""
    def f(tl, up, core):
        x = cx + (AWAY if up is lift else 0)

        def mv(s):
            return tl.move('translate', [(p[0], f'{n(s * p[1])} {n(s * p[2])}', *p[3:]) for p in pts])

        def rt(s):
            return tl.move('rotate', [(p[0], f'{n(s * p[1])} {n(x)} {n(cy)}', *p[2:]) for p in spin])
        return group(mv(1) + group(rt(1) + up(inner) + group(rt(-1) + group(mv(-1) + core))))
    return f


def reel(t, dur, frames, far=2000):
    """几帧轮流露面：t 秒开始，dur 秒放完，之后全部收走。靠平移换帧，不碰透明度，放在哪一层都行。"""
    def f(tl, up, core):
        ks = [(0, far)] * (t > 0) + [(t + dur * j / len(frames), -far * j) for j in range(len(frames))] + [(t + dur, far)]

        def go(s):
            return tl.move('translate', [(a, f'{s * v} 0') for a, v in ks], 'discrete')
        body = ''.join(group(fr, far * j, 0) if j else fr for j, fr in enumerate(frames))
        off = f'<g transform="translate({far} 0)">', f'<g transform="translate(-{far} 0)">'
        return off[0] + go(1) + up(body) + off[1] + go(-1) + core + '</g></g>'
    return f


def flash(a, b, inner):
    """只在 a 到 b 秒之间露面。"""
    return reel(a, b - a, [inner])


def boom(t, x, y, r0, r1, color, sw=6, dur=0.4):
    """t 秒荡开一圈圆环，四帧放完。"""
    return reel(t, dur, [circ(x, y, r0 + (r1 - r0) * q, 'none', stroke=color, sw=num(sw * (1 - 0.7 * q), 1)) for q in (0.1, 0.55, 0.82, 1)])


def ride(track, pts, inner):
    """让 inner 沿轨道走，inner 用绝对坐标画在起点上，轨道从 0,0 开始。"""
    return lambda tl, up, core: tl.ride(track, pts, (0, 0), up(inner) + core, turn=False)


def nest(tl, layers, core, up=lift):
    for layer in reversed(layers):
        core = layer(tl, up, core)
    return core


def once(tl, prompt, options):
    """几选一：options=[(热区, 层)…]，点中一个，其余全部失效，prompt 随即消失。"""
    return ('<g visibility="visible"><set attributeName="visibility" to="hidden" begin="click" fill="freeze"/>' + prompt
            + ''.join(group(SHIFT + nest(tl, layers, h)) for h, layers in options) + '</g>')


def again(tl, layers, core):
    """可以反复点：静止时停在演完的样子，点一下从头演一遍。"""
    return nest(tl, layers, core, stay)


# ---------------------------------------------------------------- 钟：一个动画带动一整屏
class Clock:
    """时间钟。外层 <g> 上一个 stroke-dashoffset 动画，里面所有描边靠 dasharray 决定自己几秒出现、几秒消失。

    how='again' 静止时是演完的样子，'once' 静止时是点之前的样子，'loop' 自动循环，演完停 3 秒。
    """

    def __init__(self, T, R=1000):
        self.T, self.R = T, R

    def wrap(self, inner, how='again'):
        top = num(self.R * self.T, 1)
        if how == 'loop':
            tail = (f'values="{top};1;1" keyTimes="0;{num(self.T / (self.T + 3), 3)};1" dur="{num(self.T + 3, 2)}s" {INF}')
        else:
            tail = f'values="{top};1" dur="{num(self.T, 2)}s" {CLICK}'
        return f'<g stroke-dashoffset="{top if how == "once" else 1}"><animate attributeName="stroke-dashoffset" {tail}/>{inner}</g>'

    def on(self, t):
        """t 秒出现并留下，沿路径擦出来，速度 R 单位/秒。"""
        return f'{num(self.R * (self.T - t), 1)} {G}'

    def off(self, t):
        """到 t 秒才从头往后擦掉，用来做盖在内容上的面纱。"""
        return f'0 {num(self.R * (self.T - t), 1)} {G} {G}'

    def between(self, a, b):
        """只在 a 到 b 秒之间看得见，用平头线。"""
        return f'0 {num(self.R * (self.T - b), 1)} {num(self.R * (b - a), 1)} {G}'


class Run:
    """里程钟：keys=[(秒, 走到哪, 可选缓动)…]，静止时停在终点。线、站点、站名、列车都跟着同一个里程走。"""

    def __init__(self, tl, L, keys):
        self.tl, self.L, self.keys = tl, L, keys

    def wrap(self, inner):
        kf = [(k[0], num(self.L - k[1] + 1, 1), *k[2:]) for k in self.keys]
        return '<g stroke-dashoffset="1">' + self.tl.anim('stroke-dashoffset', kf) + inner + '</g>'

    def seg(self, c0):
        """起点在里程 c0 的一段线。"""
        return f'{num(self.L - c0 + 1, 1)} {G}'

    def stop(self, s0):
        """里程 s0 的站点，画成 h0.1 的圆头线。"""
        return f'{num(self.L - s0 + 1.2, 1)} {G}'

    def car(self, a, b):
        """全线路径上只露出 [车头位置+a, 车头位置+b] 这一截，a<b≤0。"""
        return f'0 {num(self.L + 1 + a, 1)} {num(b - a, 1)} {G}'

    def veil(self, s0, w):
        """盖住站名的面纱，车到里程 s0 时从左往右揭开。"""
        return f'0 {num(max(self.L + 1 - s0, w + 5), 1)} {G} {G}'


def strip(tl, frames, times, gap=1000):
    """数字条：最后一帧是静止画面，前面的帧排在画布左边外面，到点整条右移。"""
    k = len(frames) - 1
    body = ''.join(s if j == k else group(s, (j - k) * gap, 0) for j, s in enumerate(frames))
    return tl.move('translate', [(t, f'{(k - j) * gap} 0') for j, t in enumerate(times)], 'discrete') + body


def flip(tl, cx, cy, front, back, h, rest=()):
    """翻牌：绕 x=cx 压扁再展开，半程换面。rest 是翻过去之后还要出现的层。"""
    sc = f'<animateTransform attributeName="transform" type="scale" values="1 1;0.02 1;1 1" keyTimes="0;0.5;1" dur="0.4s" {CLICK}/>'
    half = f'<animate attributeName="opacity" values="0;1;1" keyTimes="0;0.5;1" calcMode="discrete" dur="0.4s" {CLICK}/>'
    inner = group(SHIFT + group(half + lift(back) + nest(tl, list(rest), h), op=0))
    body = f'<g visibility="visible"><set attributeName="visibility" to="hidden" begin="click+0.2s" fill="freeze"/>{front}{inner}</g>'
    return f'<g transform="translate({n(cx)} {n(cy)})"><g>{sc}<g transform="translate({n(-cx)} {n(-cy)})">{body}</g></g></g>'


# ---------------------------------------------------------------- 小部件
def finger(x, y, s=1.0):
    """小手，指尖在 (x,y)。"""
    d = ('M-7,8 a7,7 0 0 1 14,0 V27 q1,-4 6,-4 q6,0 6,6 q1,-4 6,-4 q6,0 6,6 q1,-3 5,-3 q6,0 6,7 V52 q0,16 -16,16 '
         'H8 q-8,0 -13,-7 L-20,41 q-4,-6 1,-9 q5,-3 9,2 L-7,39 Z')
    return group(path(d, TAP_INK, 4, fill='#FFFFFF', join='round'), x, y, tf=None if s == 1 else f'scale({num(s, 2)})')


def button(c, x, y, w, s, h=66, size=30, breathe=True):
    """黄按钮，中心在 (x,y)。整张图里只有能点的东西用这个黄。"""
    lw = c.tw(s, size, 900)
    if lw + 74 > w:
        c.warn(f'按钮放不下「{s}」，宽 {w}，要 {round(lw + 74)}')
    tx = -(lw + 44) / 2
    body = (rect(-w / 2, -h / 2 + 6, w, h, TAP_D, h / 2) + rect(-w / 2, -h / 2, w, h, TAP, h / 2, stroke=TAP_INK, sw=3.5)
            + c.label(tx, size * 0.36, s, size, TAP_INK, 900, 'start') + finger(tx + lw + 28, -12, 0.62))
    br = loop_t('scale', '1;1.045;1', 1.6, times='0;0.5;1', splines='0.4 0 0.6 1;0.4 0 0.6 1') if breathe else ''
    return group(group(br + body), x, y)


def seal(c, x, y, s, r=46, rot=-14, color=RED):
    """双圈印章，一到三个字横排，四个字排成两行。小章只留一圈，章名用两个字最清楚。"""
    ls = [s[:2], s[2:]] if len(s) == 4 else [s]
    size = {1: 46, 2: 32, 3: 25}.get(len(ls[0]), 20) * r / 50 * (0.86 if len(ls) == 2 else 1)
    small = size < 18
    size = max(size, 18)
    tx = ''.join(c.label(0, size * (0.36 if len(ls) == 1 else -0.12 + 1.02 * i), t, size, color, 900) for i, t in enumerate(ls))
    return (f'<g transform="translate({n(x)} {n(y)}) rotate({rot})">' + circ(0, 0, r, 'none', stroke=color, sw=num(r * 0.11, 1))
            + ('' if small else circ(0, 0, num(r * 0.83, 1), 'none', stroke=color, sw=2)) + tx + '</g>')
