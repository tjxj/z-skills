#!/usr/bin/env python3
"""把长图录成 3:4 竖屏视频（1080x1440、30fps、无声）。镜头停稳后这一屏才开演，演完再滑向下一屏。

    python3 record.py spec.json --plan                     # 只打印时间表：每屏几秒到、停多久
    python3 record.py spec.json -o life.mp4 --test 2,9.5   # 只截这几个时刻，存到 life_test/
    python3 record.py spec.json -o life.mp4 --jobs 6       # 正式录，6 路一起渲染

录完会得到：life.mp4 原画、life-cover.jpg 封面（取自视频第一屏）、life-beats.txt 卡点表；
原画超过 --phone-mb（默认 30）时，再压一份同尺寸的 life-phone.mp4，方便传到手机。
每屏停多久按这一屏的字数和动画长度算。想手动指定，在那一屏写 "hold": 秒数（封面写在 cover 里）。
视频不带音轨，配乐和配音在剪辑软件里加，卡点表里有每屏的时刻。依赖：playwright、ffmpeg。
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import lifeline  # noqa: E402
from core import SERIF, THEMES  # noqa: E402

COLOR = ('scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,'
         'setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709')


# ---------------------------------------------------------------- 时间表
def holds_of(spec, info):
    """每屏停多久：读得完字，也等得到动画演完。"""
    raw = [spec['cover']] + spec['screens']
    out = []
    for i, (scr, s) in enumerate(zip(raw, info)):
        if 'hold' in scr:
            out.append(float(scr['hold']))
            continue
        if scr.get('type') == 'chapter':
            h = max(3.6, s['story'] + 1.0)
        elif i == 0:
            h = s['story'] + 1.4
        else:
            h = max(4.6, 1.8 + 0.062 * s['hanzi'], s['story'] + 1.5)
        out.append(min(12.5, h))
    if 'hold' not in raw[-1]:
        out[-1] += 1.8
    return out


def plan(holds, glide):
    """arrive[i] 第 i 屏停稳的时刻，leave[i] 第 i 屏开始滑走的时刻，再加总时长。"""
    arrive, leave, t = [0.0], [], 0.0
    for h in holds[:-1]:
        t += h
        leave.append(t)
        t += glide
        arrive.append(t)
    return arrive, leave, t + holds[-1]


def ease(x):
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def ypos(t, arrive, leave):
    for i, lv in enumerate(leave):
        if t < lv:
            return 1000.0 * i
        if t < arrive[i + 1]:
            return 1000.0 * (i + ease((t - lv) / (arrive[i + 1] - lv)))
    return 1000.0 * (len(arrive) - 1)


def beats(arrive, leave, total, info):
    rows = [f'总长 {total:.1f} 秒，{len(arrive)} 屏', '屏   到达     离开     停留   标题']
    for i, s in enumerate(info):
        end = leave[i] if i < len(leave) else total
        rows.append(f'{i:02d}  {arrive[i]:6.2f}  {end:7.2f}  {end - arrive[i]:6.2f}   {s["title"]}')
    return '\n'.join(rows)


def video_build(spec, base, font, glide):
    info = lifeline.build(spec, base, font)['screens']
    holds = holds_of(spec, info)
    arrive, leave, total = plan(holds, glide)
    begin = [0.0] + [lv - 0.1 for lv in leave]
    r = lifeline.build(spec, base, font, dict(begin=begin, lead=glide + 0.2, lead0=0.4, hold=holds, glide=glide))
    return r, arrive, leave, total


# ---------------------------------------------------------------- 渲染
def page_html(svg, w, h, paper):
    head = svg.index('>') + 1
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>html,body{{margin:0;overflow:hidden;background:{paper}}}</style></head><body>'
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 750 1000" width="{w}" height="{h}" preserveAspectRatio="xMidYMin slice" '
            f'style="display:block;font-family:{SERIF}">' + svg[head:] + '</body></html>')


def shoot(html, w, h, frames, sink):
    """frames = [(时刻, y)…]，每帧交给 sink(序号, jpeg)。"""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--disable-gpu'])      # 多路同时跑时，走 GPU 会丢画面
        pg = br.new_page(viewport={'width': w, 'height': h}, device_scale_factor=1)
        pg.set_content(html, wait_until='load')
        pg.evaluate('document.fonts.ready.then(()=>1)')
        pg.evaluate('document.querySelector("svg").pauseAnimations()')
        for i, (t, y) in enumerate(frames):
            pg.evaluate(f'(()=>{{const s=document.querySelector("svg");s.setAttribute("viewBox","0 {y:.2f} 750 1000");s.setCurrentTime({t:.4f});}})()')
            sink(i, pg.screenshot(type='jpeg', quality=96))
        br.close()


def render_part(job):
    """渲染一段，直接编码成一个小 mp4。"""
    html, w, h, frames, fps, crf, out = job
    ff = subprocess.Popen([shutil.which('ffmpeg'), '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(fps), '-c:v', 'mjpeg', '-i', '-',
                           '-vf', COLOR, '-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf), '-r', str(fps), out], stdin=subprocess.PIPE)
    shoot(html, w, h, frames, lambda i, jpg: ff.stdin.write(jpg))
    ff.stdin.close()
    if ff.wait():
        raise RuntimeError('ffmpeg 编码失败：' + out)
    return out


def run(*cmd):
    subprocess.run([shutil.which('ffmpeg'), '-y', '-loglevel', 'error', *cmd], check=True)


def phone_copy(src, dst, total, mb):
    """两遍编码，把体积压到 mb 以内，尺寸不变。"""
    rate = int(mb * 0.94 * 8192 / total)
    log = os.path.join(tempfile.mkdtemp(prefix='lifeline_'), 'pass')
    common = ['-i', src, '-c:v', 'libx264', '-preset', 'slow', '-b:v', f'{rate}k', '-maxrate', f'{rate * 2}k', '-bufsize', f'{rate * 4}k', '-passlogfile', log]
    run(*common, '-pass', '1', '-an', '-f', 'null', os.devnull)
    run(*common, '-pass', '2', '-an', '-movflags', '+faststart', dst)
    shutil.rmtree(os.path.dirname(log), ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('spec')
    ap.add_argument('-o', '--out', help='输出 mp4，默认和 spec 同名')
    ap.add_argument('--font', help='量字宽用的字体文件')
    ap.add_argument('--glide', type=float, default=1.4, help='每次切屏滑几秒，默认 1.4')
    ap.add_argument('--fps', type=int, default=30)
    ap.add_argument('--width', type=int, default=1080, help='视频宽度，高度按 3:4 算')
    ap.add_argument('--crf', type=int, default=16)
    ap.add_argument('--jobs', type=int, default=max(1, min(6, (os.cpu_count() or 2) // 2)), help='几路一起渲染')
    ap.add_argument('--phone-mb', type=float, default=30, help='原画超过这个体积（MB）就再压一份手机版，0 表示不压')
    ap.add_argument('--plan', action='store_true', help='只打印时间表')
    ap.add_argument('--test', help='逗号分隔的秒数：只截这几个时刻')
    a = ap.parse_args()

    spec_path = os.path.abspath(a.spec)
    spec, base = json.load(open(spec_path, encoding='utf-8')), os.path.dirname(spec_path)
    out = os.path.abspath(a.out or os.path.splitext(spec_path)[0] + '.mp4')
    stem = os.path.splitext(out)[0]
    w, h = a.width, a.width * 4 // 3
    r, arrive, leave, total = video_build(spec, base, a.font, a.glide)
    table = beats(arrive, leave, total, r['screens'])
    print(table)
    for e in r['errs']:
        print('  [错误] ' + e)
    if a.plan:
        return
    html = page_html(r['svg'], w, h, {**THEMES[spec.get('theme', 'terra')], **spec.get('colors', {})}['PAPER'])
    os.makedirs(os.path.dirname(out), exist_ok=True)

    if a.test:
        d = stem + '_test'
        os.makedirs(d, exist_ok=True)
        ts = [float(x) for x in a.test.split(',') if x]

        def save(i, jpg):
            path = os.path.join(d, f't{ts[i]:06.2f}.jpg')
            open(path, 'wb').write(jpg)
            print('  ', path)
        shoot(html, w, h, [(t, ypos(t, arrive, leave)) for t in ts], save)
        return

    if not shutil.which('ffmpeg'):
        sys.exit('找不到 ffmpeg')
    t0, count = time.time(), int(round(total * a.fps))
    frames = [(f / a.fps, ypos(f / a.fps, arrive, leave)) for f in range(count)]
    tmp = tempfile.mkdtemp(prefix='lifeline_')
    step = -(-count // max(1, a.jobs))
    jobs = [(html, w, h, frames[k:k + step], a.fps, a.crf, os.path.join(tmp, f'{k // step:02d}.mp4')) for k in range(0, count, step)]
    with ProcessPoolExecutor(len(jobs)) as ex:
        parts = list(ex.map(render_part, jobs))
    lst = os.path.join(tmp, 'parts.txt')
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    run('-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', out)
    shutil.rmtree(tmp, ignore_errors=True)
    mb = os.path.getsize(out) / 1048576
    print(f'written {out}  {total:.1f}s  {w}x{h}  {mb:.1f}MB  用了 {time.time() - t0:.0f}s')
    open(stem + '-beats.txt', 'w', encoding='utf-8').write(table + '\n')
    shoot(html, w, h, [(leave[0] - 0.3 if leave else total - 0.3, 0.0)], lambda i, jpg: open(stem + '-cover.jpg', 'wb').write(jpg))
    print(f'written {stem}-cover.jpg、{stem}-beats.txt')
    if a.phone_mb and mb > a.phone_mb:
        phone_copy(out, stem + '-phone.mp4', total, a.phone_mb)
        print(f'written {stem}-phone.mp4  {os.path.getsize(stem + "-phone.mp4") / 1048576:.1f}MB')


if __name__ == '__main__':
    main()
