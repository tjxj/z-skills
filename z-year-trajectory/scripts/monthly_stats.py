#!/usr/bin/env python3
"""把一年的明细表（xls / xlsx / csv）汇总成按月统计，给年度轨迹长图用。

适合任何「一行一条记录、带日期」的表：公众号后台导出的阅读数据、记账流水、跑步记录、读书清单。

    python3 monthly_stats.py 数据目录或文件... -o stats.json
    python3 monthly_stats.py data/*.xls --metric 阅读人数 --year 2026 -o stats.json

自动识别：
- 表头行：前 10 行里同时出现「日期列」和「数值列」的那一行
- 日期列：发表日期 / 发表时间 / 日期 / 时间 / date
- 标题列：内容标题 / 标题 / 名称 / title
- 数值列：--metric 指定；不指定时依次找 阅读人数 / 阅读 / 金额 / 数量 / 距离 / value
- 没有数值列的清单（读书、观影）按条数算，一行记 1

输出 stats.json：每月条数、合计、中位数、最高的一条（带标题和日期），全年合计和前 10 名。
每个数字都带 source（来自哪个文件），方便长图逐条标出处。
"""
import argparse
import glob
import json
import os
import statistics
import sys

import pandas as pd

DATE_KEYS = ['发表日期', '发表时间', '日期', '时间', 'date', 'Date']
TITLE_KEYS = ['内容标题', '标题', '名称', '书名', 'title', 'Title']
METRIC_KEYS = ['阅读人数', '阅读', '金额', '数量', '距离', 'value', 'Value']
EXTRA_KEYS = ['分享人数', '阅读后关注人数', '送达人数']


def find_col(cols, keys):
    for k in keys:
        for c in cols:
            if str(c).strip() == k:
                return c
    for k in keys:
        for c in cols:
            if k in str(c):
                return c
    return None


def read_table(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == '.csv':
        raw = pd.read_csv(path, header=None, dtype=str)
    else:
        raw = pd.read_excel(path, header=None, dtype=str)
    for i in range(min(10, len(raw))):
        row = [str(v).strip() for v in raw.iloc[i].tolist()]
        if find_col(row, DATE_KEYS) is not None and (find_col(row, METRIC_KEYS) is not None or find_col(row, TITLE_KEYS) is not None):
            df = raw.iloc[i + 1:].copy()
            df.columns = row
            return df.dropna(how='all')
    raise SystemExit(f'{path}: 前 10 行里找不到表头（需要日期列）')


def parse_date(v):
    s = str(v).strip().split('.')[0]
    if s.isdigit() and len(s) == 8:
        return pd.Timestamp(f'{s[:4]}-{s[4:6]}-{s[6:]}')
    try:
        return pd.Timestamp(s)
    except Exception:
        return pd.NaT


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('inputs', nargs='+', help='文件或目录')
    ap.add_argument('--metric', help='要按月汇总的数值列，默认自动找')
    ap.add_argument('--year', type=int, help='只保留这一年')
    ap.add_argument('--top', type=int, default=10)
    ap.add_argument('-o', '--out', default='stats.json')
    a = ap.parse_args()

    files = []
    for p in a.inputs:
        if os.path.isdir(p):
            for ext in ('xls', 'xlsx', 'csv'):
                files += glob.glob(os.path.join(p, f'*.{ext}'))
        else:
            files += glob.glob(p)
    files = sorted(set(files))
    if not files:
        sys.exit('没有找到 xls / xlsx / csv 文件')

    rows = []
    metric_name = a.metric
    for f in files:
        df = read_table(f)
        cols = list(df.columns)
        dc = find_col(cols, DATE_KEYS)
        tc = find_col(cols, TITLE_KEYS)
        mc = find_col(cols, [a.metric]) if a.metric else find_col(cols, METRIC_KEYS)
        if a.metric and mc is None:
            sys.exit(f'{f}: 找不到「{a.metric}」这一列')
        name = str(mc) if mc is not None else '条数'
        if metric_name and not a.metric and (metric_name == '条数') != (name == '条数'):
            sys.exit(f'{f}: 有的表带数值列、有的不带，请分开汇总，或用 --metric 指定')
        metric_name = metric_name or name
        extras = {k: find_col(cols, [k]) for k in EXTRA_KEYS}
        for _, r in df.iterrows():
            d = parse_date(r[dc])
            if pd.isna(d):
                continue
            try:
                v = float(str(r[mc]).replace(',', '')) if mc is not None else 1.0
            except ValueError:
                continue
            item = {'date': d.strftime('%Y-%m-%d'), 'month': d.strftime('%Y-%m'), 'value': v,
                    'title': ' '.join(str(r[tc]).split()) if tc else '', 'source': os.path.basename(f)}
            for k, c in extras.items():
                if c is not None:
                    try:
                        item[k] = float(str(r[c]).replace(',', ''))
                    except ValueError:
                        pass
            rows.append(item)

    if a.year:
        rows = [r for r in rows if r['date'].startswith(str(a.year))]
    if not rows:
        sys.exit('没有可用的数据行')

    def num(x):
        return int(x) if float(x).is_integer() else round(x, 2)

    months = []
    for m in sorted({r['month'] for r in rows}):
        rs = [r for r in rows if r['month'] == m]
        best = max(rs, key=lambda r: r['value'])
        entry = {'month': m, 'count': len(rs), 'sum': num(sum(r['value'] for r in rs)),
                 'median': num(statistics.median(r['value'] for r in rs)),
                 'max': {'value': num(best['value']), 'title': best['title'], 'date': best['date']},
                 'source': sorted({r['source'] for r in rs})}
        for k in EXTRA_KEYS:
            vals = [r[k] for r in rs if k in r]
            if vals:
                entry[k] = num(sum(vals)) if k != '送达人数' else {'min': num(min(vals)), 'max': num(max(vals))}
        months.append(entry)

    top = sorted(rows, key=lambda r: -r['value'])[:a.top]
    out = {'metric': metric_name, 'files': [os.path.basename(f) for f in files],
           'total': {'count': len(rows), 'sum': num(sum(r['value'] for r in rows)),
                     'median': num(statistics.median(r['value'] for r in rows))},
           'months': months,
           'top': [{k: (num(v) if isinstance(v, float) else v) for k, v in r.items() if k != 'month'} for r in top]}
    for k in EXTRA_KEYS:
        if k != '送达人数' and any(k in r for r in rows):
            out['total'][k] = num(sum(r.get(k, 0) for r in rows))
    with open(a.out, 'w', encoding='utf-8') as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(f'{len(files)} 个文件，{len(rows)} 行，{len(months)} 个月 → {a.out}')
    for m in months:
        print(f"  {m['month']}  {m['count']:>3} 条  合计 {m['sum']:>10}  中位 {m['median']:>8}  最高 {m['max']['value']}")


if __name__ == '__main__':
    main()
