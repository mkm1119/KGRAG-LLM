#!/usr/bin/env python3
"""'자료의 결합' 문항(spec이 vs_cri, apr_state, 시각으로 준 agg, diff)의 정답을 원자료에서 다시 구해 대조한다(연구자 검토용).
make_eval.py를 쓰지 않는다. 승인은 한강홍수통제소 원본 CSV에서 순차번호로 찾고, 측정값은 정규화 CSV, 제한수위는 별표 3 원문에서 읽는다.
정답의 숫자 목록(gold_numbers)과 다시 구한 숫자 목록이 같은지 본다.
사용: python3 qa/eval/verify_join.py e141 e160"""
import csv, gzip, json, os, re, sys
from datetime import datetime, timedelta
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(H, '..', '..'); N = os.path.join(B, '03_normalized')
CODE = {'충주댐': '1003110', '소양강댐': '1012110', '횡성댐': '1006110', '광동댐': '1001210'}
K = {'수위': 'DATA1', '저수량': 'DATA2', '강우량': 'DATA3', '유입량': 'DATA4', '총방류량': 'DATA6', '저수율': 'DATA7'}
a, b = sys.argv[1], sys.argv[2]; nor = {}
for f in ('kwater_mywater_hydr_H_wide.csv.gz', 'kwater_mywater_hydr_H_aligned_wide.csv.gz'):
    for r in csv.DictReader(gzip.open(os.path.join(N, f), 'rt', encoding='utf-8-sig')):
        nor.setdefault((r['DAM_CD'], r['SDATE_raw']), r)
lab = lambda d: (d - timedelta(days=1)).strftime('%Y%m%d') + '24' if d.hour == 0 else d.strftime('%Y%m%d%H')
at = lambda dam, var, t: float([v for c, v in nor[(CODE[dam], lab(t))].items() if c.startswith(K[var])][0])
APR = {r['순차번호'].strip(): r for r in csv.DictReader(open(os.path.join(B, '01_raw', 'FloodControl', '환경부_한강홍수통제소_홍수예보_댐방류승인_20220727.csv'), encoding='cp949'))}
annex = open(os.path.join(N, 'law_admrul_annex_000300_text.txt'), encoding='utf-8').read()
CRI = {re.sub(r'\s+', '', m.group(1)): float(m.group(2)) for m in re.finditer(r'│([^│┌┐└┘├┤┬┴┼─]*댐)\s*│\s*([\d.]+)', annex)}
P = lambda s: datetime.strptime(s, '%Y-%m-%d %H:%M'); bad = 0
for x in json.load(open(os.path.join(H, 'gold.json'), encoding='utf-8')):
    sp = x['spec']
    if not (a <= x['id'] <= b):
        continue
    if sp[0] == 'vs_cri':
        lv = at(sp[1], '수위', P(sp[2])); got = [lv, CRI[sp[1]], round(abs(lv - CRI[sp[1]]), 4)]; more = '수위 %s, 별표 3 %s' % (lv, CRI[sp[1]])
    elif sp[0] == 'apr_state':
        _, dam, seqs, vs = sp[:4]; flag = sp[4] if len(sp) > 4 else None; got = []; more = []
        for q in seqs:
            r = APR[str(q)]; assert r['관측소코드'].strip() == CODE[dam]; t = P(r['방류시작시간'].strip())
            ts = [t] if t.minute == 0 else [t.replace(minute=0), t.replace(minute=0) + timedelta(hours=1)]
            ns = [at(dam, v, u) for u in ts for v in vs]; got += ns; more.append('순차번호 %s: 승인 %s, 시작 %s, %s㎥/s' % (q, r['승인년월일시분'].strip(), r['방류시작시간'].strip(), r['접수방류량'].strip()))
            if flag == 'cri':
                got += [CRI[dam], round(abs(ns[0] - CRI[dam]), 4)]
            if flag == 'amount':
                got += [float(r['접수방류량']), round(abs(ns[0] - float(r['접수방류량'])), 4)]
        more = ' / '.join(more)
    elif sp[0] == 'agg':
        _, dam, var, t0, t1, fn = sp; t = P(t0); xs = []
        while t < P(t1):
            xs.append(at(dam, var, t)); t += timedelta(hours=1)
        got = [round({'max': max(xs), 'min': min(xs), 'mean': sum(xs) / len(xs), 'sum': sum(xs)}[fn], 4)]; more = '%s ~ %s(끝 시각 제외), 값 %d개' % (t0, t1, len(xs))
    elif sp[0] == 'diff':
        p, q = at(sp[1], sp[2], P(sp[3])), at(sp[1], sp[2], P(sp[4])); got = [p, q, round(q - p, 4)]; more = ''
    else:
        continue
    ok = sorted(round(v, 4) for v in got) == sorted(round(v, 4) for v in x['gold_numbers']); bad += not ok
    print(x['id'], '일치' if ok else '불일치', '|', sp[0], '| 정답', x['gold_numbers'], '| 다시 구함', got, '|', more)
print('불일치', bad)
