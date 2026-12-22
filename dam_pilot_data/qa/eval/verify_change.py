#!/usr/bin/env python3
"""'변화와 차이' 문항(spec이 diff, aggdiff, agg range)의 정답을 원자료에서 다시 구해 대조한다(연구자 검토용).
make_eval.py, tools.py를 쓰지 않고 정규화 CSV를 직접 읽는다. 하루는 그 날짜 00:00~23:00의 정시 값 24개로 본다.
사용: python3 qa/eval/verify_change.py e061 e080"""
import csv, gzip, json, os, sys
from datetime import datetime, timedelta
H = os.path.dirname(os.path.abspath(__file__)); N = os.path.join(H, '..', '..', '03_normalized')
CODE = {'충주댐': '1003110', '소양강댐': '1012110', '횡성댐': '1006110', '광동댐': '1001210'}
K = {'수위': 'DATA1', '저수량': 'DATA2', '강우량': 'DATA3', '유입량': 'DATA4', '총방류량': 'DATA6', '저수율': 'DATA7'}
a, b = sys.argv[1], sys.argv[2]; nor = {}
for f in ('kwater_mywater_hydr_H_wide.csv.gz', 'kwater_mywater_hydr_H_aligned_wide.csv.gz'):
    for r in csv.DictReader(gzip.open(os.path.join(N, f), 'rt', encoding='utf-8-sig')):
        nor.setdefault((r['DAM_CD'], r['SDATE_raw']), r)
lab = lambda d: (d - timedelta(days=1)).strftime('%Y%m%d') + '24' if d.hour == 0 else d.strftime('%Y%m%d%H')


def at(dam, var, t):
    r = nor[(CODE[dam], lab(t))]; return float([r[c] for c in r if c.startswith(K[var])][0])


def days(dam, var, d0, d1):
    t = datetime.strptime(d0, '%Y-%m-%d'); end = datetime.strptime(d1, '%Y-%m-%d') + timedelta(days=1); xs = []
    while t < end:
        xs.append((t, at(dam, var, t))); t += timedelta(hours=1)
    return xs


bad = 0; P = lambda s: datetime.strptime(s, '%Y-%m-%d %H:%M'); close = lambda x, y: all(abs(p - q) < 1e-9 for p, q in zip(x, y)) and len(x) == len(y)
for x in json.load(open(os.path.join(H, 'gold.json'), encoding='utf-8')):
    sp = x['spec']
    if not (a <= x['id'] <= b):
        continue
    if sp[0] == 'diff':
        _, dam, var, t1, t2 = sp[:5]; p, q = at(dam, var, P(t1)), at(dam, var, P(t2)); got = [p, q, abs(round(q - p, 4)) if 'abs' in sp[5:] else round(q - p, 4)]; more = ''
    elif sp[0] == 'aggdiff':
        _, dam, v1, v2, d0, d1, fn = sp[:7]; m = lambda v: sum(w for _, w in days(dam, v, d0, d1)) / len(days(dam, v, d0, d1))
        p, q = round(m(v1), 4), round(m(v2), 4); got = [p, q, round(p - q, 4) if 'signed' in sp[7:] else abs(round(p - q, 4))]; more = '값 %d개씩' % len(days(dam, v1, d0, d1))
    elif sp[0] == 'agg' and sp[5] == 'range':
        _, dam, var, d0, d1, fn = sp; xs = days(dam, var, d0, d1); hi = max(xs, key=lambda p: p[1]); lo = min(xs, key=lambda p: p[1]); got = [round(hi[1] - lo[1], 4)]
        more = '최대 %s (%s) − 최소 %s (%s), 값 %d개' % (hi[1], hi[0].strftime('%m-%d %H시'), lo[1], lo[0].strftime('%m-%d %H시'), len(xs))
    else:
        continue
    ok = close(got, x['gold_numbers']); bad += not ok
    print(x['id'], '일치' if ok else '불일치', '| 정답', x['gold_numbers'], '| 다시 구함', got, '|', more)
print('불일치', bad)
