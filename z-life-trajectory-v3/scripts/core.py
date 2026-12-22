"""z-life-trajectory-v3 的底层：常量、配色、字宽测量、时间轴、轨道、画笔。

坐标系：整张图宽 750，每屏高 1000。线路在 x=78，正文从 x=118 到 x=702。
公众号正文在手机上约 358px 宽，这里写的 27 号字到手机上约 13px，所以全局最小字号定为 18。
"""
import math
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import icons as ICONS  # noqa: E402

W, SH = 750, 1000
SPINE, TX, RX = 78, 118, 702
PX0, PX1 = 30, 720                       # 站牌左右边
CONTENT_TOP, CONTENT_BOTTOM = 232, 896   # 内容区：站牌以下、报站屏以上
LED_Y = 918
MIN_FONT = 18
SERIF = "'Source Han Serif SC','Source Han Serif SC VF','Noto Serif SC','Noto Serif CJK SC','Songti SC',serif"
MONO = "'SF Mono',Menlo,Consolas,monospace"
INF = 'repeatCount="indefinite"'
EASE = (0.42, 0.0, 0.58, 1.0)
OUT = (0.16, 0.84, 0.3, 1.0)
IN = (0.6, 0.0, 0.9, 0.5)

_WARM = dict(PAPER='#F7F3EA', INK='#1E2430', GRAY='#5F636B', GRAY2='#8B877F', GRAY3='#A39E94', RULE='#E2D9C8',
             RULE2='#D8CFBF', WHITE='#FFFFFF', GOLD='#D4A24C', DARK='#1E2430', DGRAY='#B4B8BF', DLINE='#323A4A',
             WATER='#E9DFCC', DWATER='#2C3446', DOT='#E6DED0', DDOT='#2A3242', TRACK='#E6DDCD', CARD2='#EFE6D6',
             GHOST='#C9BFAE', DIM='#B3AA9B', DSHADE='#10151F', DCARD='#273042', DCARDL='#3A4252')
_GREEN = dict(PAPER='#F4F4EB', INK='#14211C', GRAY='#535F58', GRAY2='#7C877F', GRAY3='#9DA69E', RULE='#DDE0D3',
              RULE2='#CACFBF', WHITE='#FFFFFF', GOLD='#C9A24A', DARK='#13231C', DGRAY='#AEB9B1', DLINE='#2B3F35',
              WATER='#E1E5D8', DWATER='#22352C', DOT='#E0E3D6', DDOT='#1E3128', TRACK='#DDE1D3', CARD2='#E9ECDF',
              GHOST='#BEC6B8', DIM='#A7B0A4', DSHADE='#0B1611', DCARD='#1F342A', DCARDL='#33493E')
THEMES = {
    'terra': dict(_WARM, ACCENT='#C65D3B', ACCENT_L='#D97757', ACCENT_P='#F2DCD0', SECOND='#2C6E6A', DACCENT='#E58A63',
                  BENCH='#E8C6B5', BENCH2='#D9A892', FLOW='#FFF3EA'),
    'indigo': dict(_WARM, ACCENT='#2F4A8A', ACCENT_L='#4A68B0', ACCENT_P='#DCE3F2', SECOND='#C2703D', DACCENT='#8FA8E0',
                   BENCH='#C9D3EA', BENCH2='#A9B8DC', FLOW='#EEF2FB'),
    'jade': dict(_WARM, ACCENT='#2C6E5A', ACCENT_L='#3E8A72', ACCENT_P='#D5E8DF', SECOND='#C65D3B', DACCENT='#7CC2A8',
                 BENCH='#C3DDD1', BENCH2='#9CC5B3', FLOW='#EAF5EF'),
    'crimson': dict(_WARM, ACCENT='#A8322D', ACCENT_L='#C4493F', ACCENT_P='#F1D6D2', SECOND='#2F4A8A', DACCENT='#E0827A',
                    BENCH='#E9C2BC', BENCH2='#D89C94', FLOW='#FBEDEB'),
    'ledger': dict(_GREEN, ACCENT='#1D5A45', ACCENT_L='#3B8468', ACCENT_P='#D2E3D8', SECOND='#A9822F', DACCENT='#DDB962',
                   BENCH='#C4DACD', BENCH2='#9FC2B0', FLOW='#EAF5EF'),
}
NO_LINE_START = set('，。、：；！？）》」』”’%…,.;:!?)')
FONT_CANDIDATES = [
    '~/Library/Fonts/SourceHanSerifSC-VF.ttf', '~/Library/Fonts/SourceHanSerifSC-VF.otf', '/Library/Fonts/SourceHanSerifSC-VF.ttf',
    '~/Library/Fonts/SourceHanSerifSC-Heavy.otf', '~/Library/Fonts/SourceHanSerifSC-Bold.otf', '~/Library/Fonts/SourceHanSerifSC-Regular.otf',
    '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc', '/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc',
    '/usr/share/fonts/noto-cjk/NotoSerifCJK-Regular.ttc', '/System/Library/Fonts/Supplemental/Songti.ttc',
    'C:/Windows/Fonts/simsun.ttc',
]


# ---------------------------------------------------------------- 小工具
def n(v):
    if isinstance(v, float):
        s = '%.1f' % v
        return '0' if s in ('-0.0', '0.0') else (s[:-2] if s.endswith('.0') else s)
    return str(v)


def num(v, p=4):
    s = f'{v:.{p}f}'.rstrip('0').rstrip('.')
    return '0' if s in ('', '-0') else s


def esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


_SHORT = {'sw': 'stroke-width', 'cap': 'stroke-linecap', 'join': 'stroke-linejoin', 'dash': 'stroke-dasharray',
          'off': 'stroke-dashoffset', 'op': 'opacity', 'tf': 'transform'}


def el(tag, inner='', **kw):
    """拼一个 SVG 元素。sw/cap/join/dash/off/op/tf 是常用属性的缩写。"""
    a = ' '.join(f'{_SHORT.get(k, k)}="{v if isinstance(v, str) else n(v)}"' for k, v in kw.items() if v is not None)
    return f'<{tag} {a}>{inner}</{tag}>' if inner else f'<{tag} {a}/>'


def rect(x, y, w, h, fill, rx=None, inner='', **kw):
    return el('rect', inner, x=x, y=y, width=w, height=h, rx=rx, fill=fill, **kw)


def circ(x, y, r, fill, inner='', **kw):
    return el('circle', inner, cx=x, cy=y, r=r, fill=fill, **kw)


def path(d, stroke=None, sw=None, fill='none', inner='', **kw):
    return el('path', inner, d=d, fill=fill, stroke=stroke, sw=sw, **kw)


def group(inner, x=None, y=None, tf=None, **kw):
    if x is not None:
        tf = f'translate({n(x)} {n(y or 0)})' + (f' {tf}' if tf else '')
    return el('g', inner, tf=tf, **kw) if (tf or kw) else f'<g>{inner}</g>'


def loop(attr, values, dur, begin=0.0, times=None, mode=None, splines=None):
    """小循环动画：闪烁、呼吸这类，读者什么时候看都行。"""
    s = f'<animate attributeName="{attr}" values="{values}"'
    if times:
        s += f' keyTimes="{times}"'
    if splines:
        s += f' calcMode="spline" keySplines="{splines}"'
    elif mode:
        s += f' calcMode="{mode}"'
    s += f' dur="{num(dur, 2)}s"'
    if begin:
        s += f' begin="{num(begin, 2)}s"'
    return s + f' {INF}/>'


def loop_t(kind, values, dur, begin=0.0, times=None, splines=None, mode=None):
    s = f'<animateTransform attributeName="transform" type="{kind}" values="{values}"'
    if times:
        s += f' keyTimes="{times}"'
    if splines:
        s += f' calcMode="spline" keySplines="{splines}"'
    elif mode:
        s += f' calcMode="{mode}"'
    s += f' dur="{num(dur, 2)}s"'
    if begin:
        s += f' begin="{num(begin, 2)}s"'
    return s + f' {INF}/>'


def ripple(x, y, r0, r1, color, dur, begin=0.0, sw=3, op=0.85):
    """一圈圈往外荡的圆环。半径动画不在公众号的名单里，用缩放代替。"""
    ring = circ(0, 0, r1, 'none', loop('opacity', f'{num(op, 2)};0', dur, begin), stroke=color, sw=sw, op=0)
    return group(group(loop_t('scale', f'{num(r0 / r1, 3)};1', dur, begin) + ring), x, y)


def put(txt, anim):
    """把动画塞进一个 <text>。"""
    return txt[:-len('</text>')] + anim + '</text>'


# ---------------------------------------------------------------- 字宽测量
class Meter:
    def __init__(self, font=None):
        self.path, self._fonts = None, {}
        try:
            from PIL import ImageFont  # noqa: F401
            for p in [font, os.environ.get('LIFELINE_FONT')] + FONT_CANDIDATES:
                if p and os.path.exists(os.path.expanduser(p)):
                    self.path = os.path.expanduser(p)
                    break
        except ImportError:
            pass

    def _font(self, weight):
        f = self._fonts.get(weight)
        if f is None:
            from PIL import ImageFont
            f = ImageFont.truetype(self.path, size=100)
            try:
                f.set_variation_by_axes([weight])
            except Exception:
                pass
            self._fonts[weight] = f
        return f

    def width(self, s, size, weight=400):
        # Pillow 读可变字体时把数字 1 量窄了约四分之一，浏览器里数字等宽，按 0 的宽度算
        s = str(s).replace('1', '0')
        if self.path:
            return self._font(int(weight or 400)).getlength(s) * size / 100.0
        w = 0.0
        for ch in s:
            o = ord(ch)
            w += 1.0 if o >= 0x2E80 else (0.3 if ch in " il.,:;|!'’" else (0.68 if ch.isupper() else 0.56))
        return w * size * (1.03 if (weight or 400) >= 700 else 1.0)

    def _greedy(self, s, size, weight, width):
        toks = re.findall(r"[A-Za-z0-9$][A-Za-z0-9.,%$+\-/·'’&]*|\s+|.", s)
        lines, cur = [], ''
        for t in toks:
            cand = cur + t
            if not cur.strip() or self.width(cand.rstrip(), size, weight) <= width or t in NO_LINE_START:
                cur = cand
            else:
                lines.append(cur.rstrip())
                cur = t.lstrip()
        if cur.strip():
            lines.append(cur.rstrip())
        return lines or ['']

    def wrap(self, s, size, weight, width):
        if self.width(s, size, weight) <= width:
            return [s]
        lines = self._greedy(s, size, weight, width)
        if len(lines) > 1:
            target = self.width(s, size, weight) / len(lines) * 1.08
            bal = self._greedy(s, size, weight, min(width, target))
            if len(bal) == len(lines):
                lines = bal
        return lines


# ---------------------------------------------------------------- 缓动
def _bez(m, a, b):
    return 3 * (1 - m) ** 2 * m * a + 3 * (1 - m) * m * m * b + m ** 3


def _solve(f, target):
    lo, hi = 0.0, 1.0
    for _ in range(40):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if f(m) < target else (lo, m)
    return (lo + hi) / 2


def bez_prog(x, s=EASE):
    """时间过了 x 时缓动曲线走到哪。"""
    return _bez(_solve(lambda m: _bez(m, s[0], s[2]), x), s[1], s[3])


# ---------------------------------------------------------------- 时间轴
HOLD = 3.0  # 动画演完后多停几秒再重来，读者随手滑到哪一屏，看到完整画面的机会更大


class TL:
    """一条循环时间轴，所有时刻用秒写。

    元素的基础属性要写成最终状态，动画只负责从头演一遍再停在最终状态，这样动画被过滤掉也是一张完整的静态图。
    lead 是录视频时留给切屏的开场静止，begin 是这一屏开演的秒数，公众号版两个都是 0。
    """

    def __init__(self, T, lead=0.0, begin=0.0):
        self.T, self.lead, self.begin = float(T) + lead, lead, begin

    @property
    def end(self):
        """从开演算起，这条时间轴最后一刻（重新开始前）。"""
        return self.T - self.lead

    def k(self, t):
        return max(0.0, min(1.0, (t + self.lead) / self.T))

    def _pts(self, pts):
        ps = [(self.k(p[0]), p[1], p[2] if len(p) > 2 else None) for p in pts]
        if ps[0][0] > 0:
            ps.insert(0, (0.0, ps[0][1], None))
        if ps[-1][0] < 1:
            ps.append((1.0, ps[-1][1], None))
        return ps

    def _tail(self, ps, mode=None):
        s = f'keyTimes="{";".join(num(p[0]) for p in ps)}"'
        if any(p[2] for p in ps[1:]):
            sp = ';'.join(' '.join(num(x, 3) for x in (p[2] or (0, 0, 1, 1))) for p in ps[1:])
            s += f' calcMode="spline" keySplines="{sp}"'
        elif mode:
            s += f' calcMode="{mode}"'
        s += f' dur="{num(self.T, 2)}s"'
        if self.begin:
            s += f' begin="{num(self.begin, 2)}s"'
        return s + ' ' + INF

    def anim(self, attr, pts, mode=None):
        """pts = [(秒, 值, 可选缓动)…]"""
        ps = self._pts(pts)
        return f'<animate attributeName="{attr}" values="{";".join(n(p[1]) for p in ps)}" {self._tail(ps, mode)}/>'

    def move(self, kind, pts, mode=None):
        ps = self._pts(pts)
        return (f'<animateTransform attributeName="transform" type="{kind}" values="{";".join(str(p[1]) for p in ps)}" '
                f'{self._tail(ps, mode)}/>')

    # —— 常用套路
    def show(self, t, inner, fade=0.25, out=True, **kw):
        """t 秒时淡入，循环结束前淡出。"""
        pts = [(0, 0), (t, 0), (t + fade, 1)]
        if out:
            pts += [(self.end - 0.5, 1), (self.end - 0.1, 0)]
        return group(self.anim('opacity', pts) + inner, **kw)

    def pop(self, x, y, t, inner, out=True):
        """t 秒时弹出来，inner 以 (0,0) 为中心画。"""
        pts = [(0, '0'), (t, '0'), (t + 0.18, '1.14', OUT), (t + 0.42, '1', EASE)]
        if out:
            pts += [(self.end - 0.35, '1'), (self.end - 0.1, '0')]
        return group(group(self.move('scale', pts) + inner), x, y)

    def ripple(self, x, y, t, r0, r1, color, sw=3, dur=0.7, op=0.95):
        """t 秒时荡开一圈圆环。"""
        s0 = num(r0 / r1, 3)
        ring = circ(0, 0, r1, 'none', stroke=color, sw=sw)
        fade = self.anim('opacity', [(0, 0), (max(0, t - 0.02), 0), (t, op), (t + dur, 0)])
        return group(f'<g opacity="0">{fade}{self.move("scale", [(0, s0), (t, s0), (t + dur, 1, OUT)])}{ring}</g>', x, y)

    def grow(self, t0, t1, ln, ease=EASE, out=True):
        """给一段长 ln 的描边用：从 0 长到满。配合 dash="ln ln+4" 用。"""
        pts = [(0, n(ln + 1)), (t0, n(ln + 1)), (t1, 0, ease)]
        if out:
            pts += [(self.end - 0.5, 0), (self.end - 0.05, n(ln + 1), EASE)]
        return self.anim('stroke-dashoffset', pts)

    def ride(self, track, pts, base, inner, turn=True):
        """让 inner 沿 track 走。pts = [(秒, 走过的长度, 缓动)…]，base 是静态渲染时停的位置。
        直道一个关键帧，弯道拆成小步；只用平移和旋转两种动画，公众号里最稳。"""
        kf = []
        for i, p in enumerate(pts):
            e = p[2] if len(p) > 2 else None
            if i == 0 or track.straight(pts[i - 1][1], p[1]):
                kf.append((p[0], *track.at(p[1]), e))
                continue
            t0, s0 = pts[i - 1][:2]
            m = min(36, max(12, math.ceil(abs(p[1] - s0) / 13)))
            for j in range(1, m + 1):
                pr = bez_prog(j / m, e or (0, 0, 1, 1))
                kf.append((t0 + (p[0] - t0) * j / m, *track.at(s0 + (p[1] - s0) * pr), None))
        bx, by = base
        mv = self.move('translate', [(t, f'{num(x - bx, 1)} {num(y - by, 1)}', e) for t, x, y, _, e in kf])
        ang = [(t, num(h, 1)) for t, _, _, h, _ in kf]
        ang = [v for i, v in enumerate(ang) if i in (0, len(ang) - 1) or not ang[i - 1][1] == v[1] == ang[i + 1][1]]
        if turn and len({v for _, v in ang}) > 1:
            inner = f'<g>{self.move("rotate", ang)}{inner}</g>'
        return f'<g transform="translate({n(bx)} {n(by)})"><g>{mv}{inner}</g></g>'


class Track:
    """把 M L H V Q 和半圆 A 组成的路径拉成折线，按走过的长度取坐标和朝向。"""

    def __init__(self, d):
        pts = []
        for cmd, body in re.findall(r'([MLHVAQ])([^MLHVAQ]*)', d):
            v = [float(x) for x in re.findall(r'-?[\d.]+', body)]
            x, y = pts[-1] if pts else (0.0, 0.0)
            if cmd in 'ML':
                pts.append((v[0], v[1]))
            elif cmd == 'H':
                pts.append((v[0], y))
            elif cmd == 'V':
                pts.append((x, v[0]))
            elif cmd == 'Q':
                pts += [((1 - u) ** 2 * x + 2 * (1 - u) * u * v[0] + u * u * v[2],
                         (1 - u) ** 2 * y + 2 * (1 - u) * u * v[1] + u * u * v[3]) for u in (j / 16 for j in range(1, 17))]
            else:
                cx, cy = (x + v[5]) / 2, (y + v[6]) / 2
                a0, sw = math.atan2(y - cy, x - cx), math.pi if v[4] else -math.pi
                pts += [(cx + v[0] * math.cos(a0 + sw * j / 48), cy + v[0] * math.sin(a0 + sw * j / 48)) for j in range(1, 49)]
        self.pts, self.cum, self.head = [pts[0]], [0.0], []
        for q in pts[1:]:
            o = self.pts[-1]
            ln = math.hypot(q[0] - o[0], q[1] - o[1])
            if ln < 1e-6:
                continue
            h = math.degrees(math.atan2(q[1] - o[1], q[0] - o[0]))
            while self.head and h - self.head[-1] > 180:
                h -= 360
            while self.head and h - self.head[-1] < -180:
                h += 360
            self.pts.append(q)
            self.cum.append(self.cum[-1] + ln)
            self.head.append(h)
        self.total = self.cum[-1]

    def _seg(self, s):
        i = 0
        while i < len(self.head) - 1 and s > self.cum[i + 1] + 1e-6:
            i += 1
        return i

    def at(self, s):
        s = max(0.0, min(self.total, s))
        i = self._seg(s)
        f = (s - self.cum[i]) / (self.cum[i + 1] - self.cum[i])
        (x0, y0), (x1, y1) = self.pts[i], self.pts[i + 1]
        return x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, self.head[i]

    def straight(self, a, b):
        a, b = sorted((max(0.0, a), max(0.0, b)))
        i, j = self._seg(a), self._seg(b)
        return all(abs(h - self.head[i]) < 1e-6 for h in self.head[i:j + 1])


def run_times(lengths, t0, base=0.28, speed=520.0, pause=0.08):
    """站间加减速、到站停一拍。返回每站的 (到达, 发车) 秒数。"""
    arr, dep, t = [t0], [t0], t0
    for ln in lengths:
        t += base + ln / speed
        arr.append(t)
        t += pause
        dep.append(t)
    return arr, dep


# ---------------------------------------------------------------- 画笔
class Ctx:
    """块函数和定制插画拿到的画笔。"""
    W, SH, SPINE, TX, RX, PX0, PX1, MONO, SERIF = W, SH, SPINE, TX, RX, PX0, PX1, MONO, SERIF

    def __init__(self, theme, meter, line):
        self.T, self.m, self.line = theme, meter, line
        self.buf, self.warns = [], []
        self.over, self.goal = [], None      # over 画在所有屏的上面，goal 是终点那张车票的坐标
        self.ta = '他'                       # 引擎自带句子里的人称
        self.measuring = self.dark = False
        self.screen = self.y0 = 0
        self.ph = line['phases'][0] if line.get('phases') else {}
        self.begin = self.lead = self.min_T = 0.0    # 录视频时由引擎填
        self.story_end = 0.0
        self.rnd = random.Random(7)

    # —— 颜色（随深浅屏切换）
    @property
    def fg(self):
        return self.T['PAPER'] if self.dark else self.T['INK']

    @property
    def muted(self):
        return self.T['DGRAY'] if self.dark else self.T['GRAY']

    @property
    def faint(self):
        return '#8A92A0' if self.dark else self.T['GRAY2']

    @property
    def acc(self):
        return self.T['DACCENT'] if self.dark else self.T['ACCENT']

    @property
    def bg(self):
        return self.T['DARK'] if self.dark else self.T['PAPER']

    @property
    def card_fill(self):
        return self.T['DCARD'] if self.dark else self.T['WHITE']

    @property
    def card_stroke(self):
        return self.T['DCARDL'] if self.dark else self.T['RULE2']

    @property
    def pc(self):
        """当前人生阶段的线路色。"""
        return self.ph.get('color', self.acc)

    @property
    def pt(self):
        """当前阶段的文字色（线路色太浅时用 phase.text 指定深一点的）。"""
        return self.T['DACCENT'] if self.dark else self.ph.get('text', self.pc)

    # —— 输出
    def add(self, *ss):
        self.buf += ss

    def warn(self, msg):
        if not self.measuring:
            self.warns.append(f'[屏 {self.screen:02d}] {msg}')

    def timeline(self, T):
        """要讲一段过程的动画都从这里拿时间轴：演完后多停 HOLD 秒，录视频时会自动等画面到位再开演。"""
        return TL(max(T + HOLD, self.min_T), self.lead, self.begin)

    def story(self, t):
        """登记这一屏的故事讲到第几秒才算完，录视频时至少停到那一刻。"""
        self.story_end = max(self.story_end, t)

    # —— 文字
    def tw(self, s, size, weight=400, ls=0, family=None):
        s = str(s)
        if family == MONO:
            return len(s) * size * 0.6 + ls * len(s)
        return self.m.width(s, size, weight) + ls * len(s)

    def fit(self, s, size, weight, width, lo=20, ls=0):
        """放不下就缩字号，最小缩到 lo。"""
        while size > lo and self.tw(s, size, weight, ls) > width:
            size -= 1
        return size

    def wrap(self, s, size, weight, width):
        return self.m.wrap(str(s), size, weight, width)

    def wrap_lines(self, lines, size, weight, width):
        out = []
        for s in ([lines] if isinstance(lines, str) else (lines or [])):
            out += self.wrap(s, size, weight, width)
        return out

    def lines_of(self, v, size, weight, width):
        """标题：写成列表就按你给的断行，写成字符串就自动折行。"""
        if isinstance(v, list):
            return [str(x) for x in v]
        return self.wrap(v, size, weight, width) if v else []

    def text(self, x, y, s, size, fill, weight=None, anchor=None, ls=None, family=None, opacity=None, limit=None, left=30, extra=''):
        s = str(s)
        if not s:
            return ''
        a = [f'x="{n(x)}"', f'y="{n(y)}"', f'font-size="{n(size)}"', f'fill="{fill}"']
        if weight:
            a.append(f'font-weight="{weight}"')
        if anchor:
            a.append(f'text-anchor="{anchor}"')
        if ls is not None:
            a.append(f'letter-spacing="{ls}"')
        if family:
            a.append(f'font-family="{family}"')
        if opacity is not None:
            a.append(f'opacity="{opacity}"')
        wdt = self.tw(s, size, weight or 400, ls or 0, family)
        x0, x1 = (x - wdt, x) if anchor == 'end' else ((x - wdt / 2, x + wdt / 2) if anchor == 'middle' else (x, x + wdt))
        lim = RX if limit is None else limit
        if x1 > lim + 0.5 or x0 < left - 0.5:
            self.warn(f'OVERFLOW 文字出界 {s!r}（{x0:.0f}→{x1:.0f}，左界 {left}，右界 {lim:.0f}）')
        return f'<text {" ".join(a)}{extra}>{esc(s)}</text>'

    def label(self, x, y, s, size, fill, weight=None, anchor='middle', **kw):
        """场景里用的文字：坐标是局部的，不查左右界。"""
        kw.setdefault('limit', 9999)
        kw.setdefault('left', -9999)
        return self.text(x, y, s, size, fill, weight, anchor=anchor, **kw)

    def styled(self, item):
        """文字行：字符串 = 普通；{"text":…, "style":"bold|accent|faint|second"}。"""
        if isinstance(item, dict):
            st = item.get('style', 'normal')
            col = {'bold': self.fg, 'accent': self.acc, 'faint': self.faint, 'second': self.T['SECOND'], 'phase': self.pt}.get(st, self.muted)
            return item.get('text', ''), col, (800 if st in ('bold', 'accent', 'second', 'phase') else 500)
        return str(item), self.muted, 500

    # —— 小部件
    def pulse(self, x, y, color=None, r0=13, r1=30, dur=2.6, begin=0.0, sw=2.5):
        color = color or self.acc
        return ripple(x, y, r0, r1, color, dur, begin, sw)

    def marker(self, x, y, kind='stop', color=None):
        bg, fg = (self.T['DARK'], self.T['PAPER']) if self.dark else (self.T['PAPER'], self.T['INK'])
        if kind == 'major':
            self.add(self.pulse(x, y, color or self.pc, 15, 34), circ(x, y, 16, fg), circ(x, y, 6.5, color or self.pc))
        elif kind == 'end':
            self.add(rect(x - 27, y - 7, 54, 14, fg, 3))
        else:
            self.add(circ(x, y, 11, bg, stroke=fg, sw=4))

    def stub(self, y):
        """从线路伸一根短线到卡片边，再点一个站。"""
        self.add(path(f'M{SPINE + 10},{n(y)} H{TX}', self.fg, 3))
        self.marker(SPINE, y)

    def card(self, x, y, w, h, fill=None, stroke=None, rx=16):
        self.add(rect(x, y, w, h, fill or self.card_fill, rx, stroke=stroke or self.card_stroke, sw=2))

    def icon(self, name, cx, cy, scale=1.0, still=False):
        """画一个小图标。still=True 只要静止的样子，返回字符串，不直接画上去。"""
        try:
            s = ICONS.draw(name, self.T, cx, cy, scale, self.dark)
        except KeyError as e:
            self.warn(str(e))
            return ''
        if still:
            return re.sub(r'<animate(?:Transform)?\b[^>]*/>', '', s)
        self.add(s)
        return ''


# ---------------------------------------------------------------- 人生阶段
def phase_at(line, at):
    for p in line['phases']:
        if at < p['to'] - 1e-6:
            return p
    return line['phases'][-1]


def phase_by(line, pid):
    for p in line['phases']:
        if p['id'] == pid:
            return p
    raise SystemExit(f'没有这个阶段 id：{pid}（line.phases 里有：{"、".join(p["id"] for p in line["phases"])}）')


def years_between(a, b):
    """满多少年（小数年份的零头按 0.02 年容差）。"""
    return int(b - a + 0.02)
