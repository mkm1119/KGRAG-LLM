#!/usr/bin/env python3
"""'기간 집계' 문항(spec이 agg이고 기간을 날짜로 준 것)의 정답을 원자료에서 다시 계산해 대조한다(연구자 검토용).
make_eval.py, tools.py를 쓰지 않고 정규화 CSV를 직접 읽는다. 하루는 그 날짜 00:00~23:00의 정시 값 24개로 본다.
사용: python3 qa/eval/verify_agg.py e041 e050"""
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
bad = 0
for x in json.load(open(os.path.join(H, 'gold.json'), encoding='utf-8')):
    sp = x['spec']
    if not (a <= x['id'] <= b) or sp[0] != 'agg' or ' ' in sp[3]:
        continue
    _, dam, var, d0, d1, fn = sp
    t = datetime.strptime(d0, '%Y-%m-%d'); end = datetime.strptime(d1, '%Y-%m-%d') + timedelta(days=1); xs = []; miss = 0
    while t < end:
        r = nor.get((CODE[dam], lab(t))); v = [r[c] for c in r if c.startswith(K[var])][0] if r else ''
        if v == '':
            miss += 1
        else:
            xs.append((t, float(v)))
        t += timedelta(hours=1)
    vs = [v for _, v in xs]
    val = {'sum': sum(vs), 'mean': sum(vs) / len(vs), 'max': max(vs), 'min': min(vs), 'range': max(vs) - min(vs)}[fn]
    when = [p[0].strftime('%m-%d %H시') for p in xs if p[1] == val] if fn in ('max', 'min') else []
    ok = abs(round(val, 4) - x['gold_numbers'][0]) < 1e-9; bad += not ok
    print(x['id'], '일치' if ok else '불일치', '| 정답', x['gold_numbers'][0], '| 다시 계산', round(val, 4), fn, '| 값', len(vs), '개, 빈 값', miss,
          '| 그 값이 나온 시각 %d개: %s%s' % (len(when), when[0], ' ~ ' + when[-1] if len(when) > 1 else '') if when else '')
print('불일치', bad)
