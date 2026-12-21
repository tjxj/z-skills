#!/usr/bin/env python3
"""把事实表 facts.json（可选再加 stats.json）排成 lifeline 能渲染的 spec.json。

    python3 make_spec.py facts.json --stats stats.json -o spec.json
    python3 lifeline.py build spec.json -o year.svg --strict

规则：
- 每条事实都要有 source，没有出处的条目直接报错（--allow-unsourced 才放行）
- 出处会在每个节点下面印一行浅灰小字「出处：…」
- 版面顺序：封面 → 月度曲线 → 各章节 → Flag 兑现 → 行业对照 → 深色大数字屏 → 收尾
facts.json 的字段见 references/facts.md，完整例子见 templates/facts.example.json。
"""
import argparse
import json
import sys

ERRORS = []


def need_source(obj, where, allow):
    if obj.get('source'):
        return
    msg = f'{where} 缺少 source：{obj.get("title") or obj.get("text") or obj}'
    if allow:
        print('提醒：' + msg, file=sys.stderr)
    else:
        ERRORS.append(msg)


def src(s):
    return {'text': f'出处：{s}', 'style': 'faint'}


def item_block(it):
    """章节里的一条事实 → station / compact / card。"""
    style = it.get('style', 'station')
    detail = list(it.get('lines', []))
    b = {'type': style, 'year': it.get('date', ''), 'title': it['title']}
    if style == 'compact':
        b['lines'] = [src(it['source'])] if it.get('source') else detail[:1]
    elif style == 'card':
        b['icon'] = it.get('icon', 'bulb')
        b['icon_scale'] = it.get('icon_scale', 1.05)
        if it.get('icon_label'):
            b['icon_label'] = it['icon_label']
        b['lines'] = detail[:2]
        if it.get('source'):
            b['note'] = f'出处：{it["source"]}'
    else:
        keep = 1 if it.get('source') else 2
        lines = detail[:keep]
        if it.get('source'):
            lines.append(src(it['source']))
        if lines:
            b['lines'] = lines
        if it.get('icon'):
            b['icon'] = it['icon']
    if it.get('major') and style != 'card':
        b['kind'] = 'major'
    return b


def month_of(m):
    """'2026-04' / 4 / '04' → 4"""
    s = str(m)
    return int(s.split('-')[-1]) if '-' in s else int(s)


def fmt_num(v, digits):
    """保留 digits 位小数，只去掉小数点后面多余的 0（30 不能变成 3）"""
    s = f'{v:.{digits}f}'
    return s.rstrip('0').rstrip('.') if '.' in s else s


def metric_screen(metric, stats):
    months = metric.get('months')
    if not months and stats:
        key = metric.get('field', 'sum')
        months = [{'month': month_of(m['month']), 'value': m[key]} for m in stats['months']]
    if not months:
        return None
    div = metric.get('divisor', 1)
    digits = metric.get('digits', 1)
    unit = metric.get('unit', '')
    items = []
    for m in months:
        mo = month_of(m['month'])
        v = m['value'] / div
        label = m.get('label') or (fmt_num(v, digits) if div != 1 else f'{v:g}')
        items.append({'t': mo, 'v': round(v, 3), 'label': label, 'note': f'{mo}月'})
    last = max(i['t'] for i in items)
    ticks = [[1, '1 月'], [4, '4 月'], [7, '7 月'], [10, '10 月']]
    ticks = [t for t in ticks if t[0] <= last]
    bars = {'type': 'bars', 'height': metric.get('height', 520),
            'axis': {'from': 0, 'to': max(12.6, last + 0.6), 'ticks': ticks}, 'items': items}
    ev = metric.get('event')
    if ev:
        bars['event'] = {'t': month_of(ev['month']), 'lines': ev['lines'][:2]}
        if ev.get('level'):
            bars['event']['level'] = ev['level']
    if metric.get('inset'):
        bars['inset'] = metric['inset']
    blocks = []
    tot = metric.get('total')
    if tot:
        # 合计放在柱子上方：最高的柱子靠左时，左上角的 inset 会被挡住
        blocks.append({'type': 'bigstat', 'value': str(tot['value']), 'unit': tot.get('unit', ''),
                       'size': tot.get('size', 84), 'accent': True, 'line_size': 19, 'lines': tot.get('lines', [])[:2]})
        bars['height'] = metric.get('height', 400)
    blocks.append(bars)
    notes = list(metric.get('notes', []))
    if metric.get('note'):
        notes.append(metric['note'])
    if notes or metric.get('source'):
        lines = list(notes)
        if metric.get('source'):
            lines.append(src(metric['source']))
        blocks.append({'type': 'text', 'lines': lines, 'size': 17})
    return {'era': metric.get('era', ''), 'title': metric.get('title', '每月数据'),
            'sub': metric.get('sub', f'单位：{unit}' if unit else ''), 'blocks': blocks}


def chapter_screen(ch, allow):
    blocks = []
    for it in ch.get('items', []):
        need_source(it, f'章节「{ch.get("title")}」', allow)
        blocks.append(item_block(it))
    for b in ch.get('blocks_after', []):
        blocks.append(b)
    q = ch.get('quote')
    if q:
        need_source({'source': q.get('cite'), 'title': '引语'}, f'章节「{ch.get("title")}」的引语', allow)
        blocks.append({'type': 'quote', 'lead': q.get('lead', ''), 'lines': q['lines'][:3], 'cite': q.get('cite', '')})
    s = {'era': ch.get('era', ''), 'title': ch['title'], 'blocks': blocks}
    if ch.get('sub'):
        s['sub'] = ch['sub']
    return s


def flags_screen(fl, allow):
    blocks = [{'type': 'compare', 'vs': fl.get('vs', '→'),
               'left': {'big': f'{fl["planned"]} 个', 'size': 64, 'title': fl.get('left_title', '年初立的 Flag'),
                        'sub': fl.get('left_sub', '')},
               'right': {'big': f'{fl["done"]} 个', 'size': 64, 'title': fl.get('right_title', '年底兑现'),
                         'sub': fl.get('right_sub', '')},
               'verdict': 'right'}]
    for it in fl.get('done_items', [])[:3]:
        need_source(it, 'Flag 兑现', allow)
        blocks.append({'type': 'compact', 'year': it.get('date', '兑现'), 'title': it['text'],
                       'lines': [src(it['source'])] if it.get('source') else []})
    missed = fl.get('missed_items', [])
    if missed:
        blocks.append({'type': 'text', 'size': 17,
                       'lines': [{'text': '没做成：' + '、'.join(missed[:6]), 'style': 'faint'}]})
    for it in fl.get('unplanned', [])[:2]:
        need_source(it, '计划外收获', allow)
        blocks.append({'type': 'compact', 'year': it.get('date', '计划外'), 'title': it['text'],
                       'lines': [src(it['source'])] if it.get('source') else []})
    need_source({'source': fl.get('source'), 'title': 'Flag 清单'}, 'Flag 屏', allow)
    s = {'era': fl.get('era', '年初 → 年底'), 'title': fl.get('title', 'Flag 兑现了几个'), 'blocks': blocks}
    if fl.get('sub'):
        s['sub'] = fl['sub']
    return s


def industry_screens(ind, allow):
    pairs = ind.get('pairs', [])
    out = []
    per = ind.get('per_screen', 4)
    for k in range(0, len(pairs), per):
        blocks = []
        for p in pairs[k:k + per]:
            need_source(p, '行业对照', allow)
            lines = [{'text': '我：' + p['me'], 'style': 'bold'}] if p.get('me') else []
            if p.get('source'):
                lines.append(src(p['source']))
            blocks.append({'type': 'station', 'year': p.get('date', ''), 'title': p['world'],
                           'lines': lines, **({'kind': 'major'} if p.get('major') else {})})
        s = {'era': ind.get('era', ''), 'title': ind.get('title', '同一年，行业在发生什么') if k == 0 else ind.get('title2', '行业对照（续）'),
             'blocks': blocks}
        if ind.get('sub') and k == 0:
            s['sub'] = ind['sub']
        out.append(s)
    return out


def peak_screen(pk, allow):
    need_source(pk, '深色大数字屏', allow)
    blocks = [{'type': 'bigstat', 'value': pk['value'], 'unit': pk.get('unit', ''), 'size': pk.get('size', 110),
               'accent': True, 'lines': pk.get('lines', [])[:3]}]
    for b in pk.get('blocks_after', []):
        blocks.append(b)
    if pk.get('source'):
        blocks.append({'type': 'text', 'size': 17, 'lines': [src(pk['source'])]})
    s = {'era': pk.get('era', ''), 'title': pk.get('title', ''), 'dark': True, 'blocks': blocks}
    if pk.get('sub'):
        s['sub'] = pk['sub']
    if not s['title']:
        s.pop('title')
    return s


def ending_screen(en, year, allow):
    blocks = []
    for it in en.get('items', []):
        need_source(it, '收尾屏', allow)
        blocks.append(item_block(it))
    t = en['terminus']
    need_source(t, '终点', allow)
    tl = list(t.get('lines', []))[:1]
    if t.get('source'):
        tl.append(src(t['source']))
    blocks.append({'type': 'terminus', 'year': t.get('date', ''), 'title': t['title'], 'lines': tl})
    lb = en.get('lifebar')
    if lb:
        segs = []
        for sg in lb['segments']:
            segs.append({'from': sg['from'], 'to': sg['to'], 'label': sg['label'], **({'accent': True} if sg.get('accent') else {})})
        ticks = lb.get('ticks') or [[1, '1 月'], [4, '4 月'], [7, '7 月'], [10, '10 月'], [lb.get('end', 13), lb.get('end_label', '年底')]]
        blocks.append({'type': 'lifebar', 'title': lb['title'], 'start': lb.get('start', 1), 'end': lb.get('end', 13),
                       'segments': segs, 'ticks': ticks})
    s = {'era': en.get('era', ''), 'title': en['title'], 'blocks': blocks}
    if en.get('sub'):
        s['sub'] = en['sub']
    return s


def cover_of(f):
    c = dict(f['cover'])
    c.setdefault('name', f['person'])
    c.setdefault('subtitle', f'的 {f["year"]} 年度轨迹')
    c.setdefault('years', str(f['year']))
    c.setdefault('map_title', '年度线路图')
    c.setdefault('hint', '往下，逐月细看')
    if 'stops' not in c:
        stops = []
        for ch in f.get('chapters', []):
            for it in ch.get('items', []):
                if it.get('stop'):
                    st = {'year': it.get('date', ''), 'label': it['stop']}
                    if it.get('major'):
                        st['kind'] = 'major'
                    stops.append(st)
        for it in f.get('ending', {}).get('items', []):
            if it.get('stop'):
                stops.append({'year': it.get('date', ''), 'label': it['stop']})
        t = f.get('ending', {}).get('terminus')
        if t and t.get('stop'):
            stops.append({'year': t.get('date', ''), 'label': t['stop'], 'kind': 'end'})
        if len(stops) > 15:
            majors = [s for s in stops if s.get('kind') in ('major', 'end')]
            rest = [s for s in stops if s not in majors]
            keep = majors + rest[:15 - len(majors)]
            stops = [s for s in stops if s in keep]
        c['stops'] = stops
    c.setdefault('map_note', f'{len(c["stops"])} 站 · 12 个月')
    return c


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('facts')
    ap.add_argument('--stats', help='monthly_stats.py 的输出')
    ap.add_argument('-o', '--out', default='spec.json')
    ap.add_argument('--allow-unsourced', action='store_true')
    a = ap.parse_args()

    f = json.load(open(a.facts, encoding='utf-8'))
    stats = json.load(open(a.stats, encoding='utf-8')) if a.stats else None
    allow = a.allow_unsourced

    screens = []
    if f.get('metric'):
        s = metric_screen(f['metric'], stats)
        if s:
            screens.append(s)
    order = f.get('order') or ['chapters', 'flags', 'industry', 'peak', 'ending']
    for part in order:
        if part == 'chapters':
            for ch in f.get('chapters', []):
                screens.append(chapter_screen(ch, allow))
        elif part == 'flags' and f.get('flags'):
            screens.append(flags_screen(f['flags'], allow))
        elif part == 'industry' and f.get('industry'):
            screens += industry_screens(f['industry'], allow)
        elif part == 'peak' and f.get('peak'):
            screens.append(peak_screen(f['peak'], allow))
        elif part == 'ending' and f.get('ending'):
            screens.append(ending_screen(f['ending'], f['year'], allow))

    if ERRORS:
        print('这些事实没有出处，先补上 source 再排版：', file=sys.stderr)
        for e in ERRORS:
            print('  - ' + e, file=sys.stderr)
        sys.exit(2)

    spec = {'person': f['person'], 'theme': f.get('theme', 'terra'), 'forbid': f.get('forbid', []),
            'sources': f.get('sources', '')[:40], 'cover': cover_of(f), 'screens': screens}
    if f.get('colors'):
        spec['colors'] = f['colors']
    with open(a.out, 'w', encoding='utf-8') as fh:
        json.dump(spec, fh, ensure_ascii=False, indent=1)
    print(f'封面 + {len(screens)} 屏 → {a.out}')


if __name__ == '__main__':
    main()
