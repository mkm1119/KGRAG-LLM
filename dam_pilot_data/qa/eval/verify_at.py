#!/usr/bin/env python3
"""'특정 시각의 값' 문항의 정답을 원자료의 해당 시각 행과 대조한다(연구자 검토용). make_eval.py, tools.py를 쓰지 않고 파일을 직접 읽는다.
원응답(JSON)은 01_raw/KWater/mywater_aligned_raw.tar.gz를 푼 폴더를 둘째 인자로 주면 함께 본다(승인 연계 기간만 들어 있음).
시각 표기 YYYYMMDDHH(HH=01~24)는 '그 날짜 0시 + HH시간'으로 읽는다. 1시간 앞뒤 값도 함께 보여 준다.
사용: python3 qa/eval/verify_at.py e021 e030 [원응답 폴더]"""
import csv, glob, gzip, json, os, sys
from datetime import datetime, timedelta
H = os.path.dirname(os.path.abspath(__file__)); N = os.path.join(H, '..', '..', '03_normalized')
CODE = {'충주댐': '1003110', '소양강댐': '1012110', '횡성댐': '1006110', '광동댐': '1001210'}
K = {'수위': 'DATA1', '저수량': 'DATA2', '강우량': 'DATA3', '유입량': 'DATA4', '총방류량': 'DATA6', '저수율': 'DATA7'}
a, b = sys.argv[1], sys.argv[2]; raw = {}
if len(sys.argv) > 3:
    for f in glob.glob(os.path.join(sys.argv[3], '*', '*.json')):
        for r in json.load(open(f, encoding='utf-8')).get('list', []):
            raw[(r['DAM_CD'], r['SDATE'])] = r
nor = {}
for f in ('kwater_mywater_hydr_H_wide.csv.gz', 'kwater_mywater_hydr_H_aligned_wide.csv.gz'):
    for r in csv.DictReader(gzip.open(os.path.join(N, f), 'rt', encoding='utf-8-sig')):
        nor.setdefault((r['DAM_CD'], r['SDATE_raw']), r)
lab = lambda d: (d - timedelta(days=1)).strftime('%Y%m%d') + '24' if d.hour == 0 else d.strftime('%Y%m%d%H')
g = lambda r, v: float([r[c] for c in r if c.startswith(K[v])][0])
bad = 0
for x in json.load(open(os.path.join(H, 'gold.json'), encoding='utf-8')):
    if not (a <= x['id'] <= b) or x['spec'][0] != 'at':
        continue
    _, dam, vs, t = x['spec']; d = datetime.strptime(t, '%Y-%m-%d %H:%M'); k = (CODE[dam], lab(d))
    ks = [k] if d.minute == 0 else [k, (CODE[dam], lab(d.replace(minute=0) + timedelta(hours=1)))]   # 정각이 아니면 앞뒤 정시 두 값
    n = [g(nor[q], v) for q in ks for v in vs] if all(q in nor for q in ks) else None
    w = [float(raw[q][K[v]]) for q in ks for v in vs] if all(q in raw for q in ks) else None
    ok = n == x['gold_numbers'] and (w is None or w == x['gold_numbers']); bad += not ok
    nb = [[g(nor[(CODE[dam], lab(d + timedelta(hours=h)))], v) for v in vs] for h in (-1, 1) if (CODE[dam], lab(d + timedelta(hours=h))) in nor]
    print(x['id'], '일치' if ok else '불일치', '| 표기', k[1], '| 정답', x['gold_numbers'], '| 정규화', n, '| 원응답', w if w is not None else '압축본에 없음', '| 앞뒤 1시간', nb)
print('불일치', bad)
