#!/usr/bin/env python3
"""'세기와 찾기' 문항(spec이 count, best)의 정답을 원자료에서 다시 구해 대조한다(연구자 검토용).
make_eval.py, tools.py를 쓰지 않고 정규화 CSV를 직접 읽는다. 하루는 그 날짜 00:00~23:00의 정시 값 24개로 본다.
기준값 가까이에 있는 묶음과 1·2위의 차이도 함께 보여 준다.
사용: python3 qa/eval/verify_count.py e081 e100"""
import csv, gzip, json, operator, os, sys
from datetime import datetime, timedelta
H = os.path.dirname(os.path.abspath(__file__)); N = os.path.join(H, '..', '..', '03_normalized')
CODE = {'충주댐': '1003110', '소양강댐': '1012110', '횡성댐': '1006110', '광동댐': '1001210'}
K = {'수위': 'DATA1', '저수량': 'DATA2', '강우량': 'DATA3', '유입량': 'DATA4', '총방류량': 'DATA6', '저수율': 'DATA7'}
OPS = {'>': operator.gt, '>=': operator.ge, '<': operator.lt, '<=': operator.le}
a, b = sys.argv[1], sys.argv[2]; nor = {}
for f in ('kwater_mywater_hydr_H_wide.csv.gz', 'kwater_mywater_hydr_H_aligned_wide.csv.gz'):
    for r in csv.DictReader(gzip.open(os.path.join(N, f), 'rt', encoding='utf-8-sig')):
        nor.setdefault((r['DAM_CD'], r['SDATE_raw']), r)
lab = lambda d: (d - timedelta(days=1)).strftime('%Y%m%d') + '24' if d.hour == 0 else d.strftime('%Y%m%d%H')
FMT = {'day': '%Y-%m-%d', 'month': '%Y-%m', 'year': '%Y'}


def groups(dam, var, d0, d1, every, fn):
    t = datetime.strptime(d0, '%Y-%m-%d'); end = datetime.strptime(d1, '%Y-%m-%d') + timedelta(days=1); g = {}; miss = 0
    while t < end:
        r = nor.get((CODE[dam], lab(t))); v = [r[c] for c in r if c.startswith(K[var])][0] if r else ''
        if v == '':
            miss += 1
        else:
            g.setdefault(t.strftime(FMT[every]), []).append(float(v))
        t += timedelta(hours=1)
    F = {'sum': sum, 'mean': lambda x: sum(x) / len(x), 'max': max, 'min': min, 'range': lambda x: max(x) - min(x)}[fn]
    return {k: round(F(v), 4) for k, v in g.items()}, miss


bad = 0
for x in json.load(open(os.path.join(H, 'gold.json'), encoding='utf-8')):
    sp = x['spec']
    if not (a <= x['id'] <= b) or sp[0] not in ('count', 'best'):
        continue
    if sp[0] == 'count':
        _, dam, var, d0, d1, every, fn, op, thr = sp; g, miss = groups(dam, var, d0, d1, every, fn); hit = [k for k in sorted(g) if OPS[op](g[k], thr)]
        near = sorted(((abs(v - thr), k, v) for k, v in g.items() if not OPS[op](v, thr)))[:2]
        ok = len(hit) == x['gold_numbers'][0]
        more = '묶음 %d개, 빈 값 %d | 기준 %s %s | 기준에 못 미친 것 가운데 가장 가까운 것: %s' % (len(g), miss, op, thr, ', '.join('%s=%s' % (k, v) for _, k, v in near))
        got = len(hit)
    else:
        _, dam, var, d0, d1, every, fn, which = sp; g, miss = groups(dam, var, d0, d1, every, fn); rank = sorted(g, key=lambda k: g[k], reverse=which == 'max')
        ok = abs(g[rank[0]] - x['gold_numbers'][0]) < 1e-9 and x['gold'].startswith(rank[0]); got = '%s=%s' % (rank[0], g[rank[0]])
        more = '묶음 %d개, 빈 값 %d | 2위 %s=%s' % (len(g), miss, rank[1], g[rank[1]])
    bad += not ok
    print(x['id'], '일치' if ok else '불일치', '| 정답', x['gold'][:28], '| 다시 구함', got, '|', more)
print('불일치', bad)
