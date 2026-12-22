#!/usr/bin/env python3
"""'방류 승인' 문항(spec이 apr_count, apr_list, apr_pick)의 정답을 받아 둔 원본 파일에서 다시 구해 대조한다(연구자 검토용).
make_eval.py와 정리본(approval_records_clean.csv)을 쓰지 않고, 한강홍수통제소가 공개한 원본 CSV(cp949)를 직접 읽는다.
원본에는 순차번호만 다르고 나머지가 모두 같은 행이 7쌍 있다(정리본에서는 하나로 줄였고 approval_preprocess_log.csv에 적혀 있음). 여기서도 하나로 본다.
사용: python3 qa/eval/verify_apr.py e101 e120"""
import csv, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(H, '..', '..', '01_raw', 'FloodControl', '환경부_한강홍수통제소_홍수예보_댐방류승인_20220727.csv')
CODE = {'충주댐': '1003110', '소양강댐': '1012110', '횡성댐': '1006110', '광동댐': '1001210'}
rows = list(csv.DictReader(open(RAW, encoding='cp949')))
K = rows[0].keys()
col = lambda name: [k for k in K if name in k][0]
C_CODE, C_APR, C_START, C_AMT = col('관측소코드'), col('승인'), col('방류시작'), col('접수방류량')
day = lambda s: re.sub(r'[^0-9]', '', s)[:8]                       # 날짜의 숫자 8자리
a, b = sys.argv[1], sys.argv[2]; bad = 0
print('원본 파일의 열:', list(K), '| 전체', len(rows), '행')
for x in json.load(open(os.path.join(H, 'gold.json'), encoding='utf-8')):
    sp = x['spec']
    if not (a <= x['id'] <= b) or sp[0] not in ('apr_count', 'apr_list', 'apr_pick'):
        continue
    dam, d0, d1 = sp[1], sp[2].replace('-', ''), sp[3].replace('-', '')
    rs = sorted((r for r in rows if r[C_CODE].strip() == CODE[dam] and d0 <= day(r[C_APR]) <= d1), key=lambda r: day(r[C_APR]))
    if sp[0] == 'apr_list' and len(sp) > 4:
        rs = [r for r in rs if (float(r[C_AMT]) >= sp[4][1] if isinstance(sp[4], list) else float(r[C_AMT]) == sp[4])]
    if sp[0] == 'apr_pick':
        if sp[4] == 'maxamount':
            m = max(float(r[C_AMT]) for r in rs); rs = [r for r in rs if float(r[C_AMT]) == m]
        else:
            d = (min if sp[4] == 'first' else max)(day(r[C_APR]) for r in rs); rs = [r for r in rs if day(r[C_APR]) == d]
    seen = set(); uniq = []                                           # 순차번호만 다르고 나머지가 모두 같은 행(원본의 중복)은 하나로 본다
    for r in rs:
        key = tuple(v for k, v in r.items() if '순차번호' not in k)
        if key not in seen:
            seen.add(key); uniq.append(r)
    dup = len(rs) - len(uniq); rs = uniq
    g = x['gold']
    if sp[0] == 'apr_count':
        ok = int(re.match(r'(\d+)건', g).group(1)) == len(rs)
    else:                                                             # 건수, 승인일, 접수방류량이 정답 문장에 그대로 있는지
        n = len(re.findall(r'승인일 ', g)); days = re.findall(r'승인일 (\d{4}-\d{2}-\d{2})', g); amts = [float(v) for v in re.findall(r'접수방류량 ([\d.]+)', g)]
        ok = n == len(rs) and [d.replace('-', '') for d in days] == [day(r[C_APR]) for r in rs] and sorted(amts) == sorted(float(r[C_AMT]) for r in rs)
    bad += not ok
    print(x['id'], '일치' if ok else '불일치', '|', sp[0], '| 원본에서 찾은 %d건%s:' % (len(rs), '(완전히 같은 중복 행 %d개는 뺌)' % dup if dup else ''), '; '.join('%s 승인, 시작 %s, %s' % (r[C_APR].strip(), r[C_START].strip(), r[C_AMT].strip()) for r in rs[:6]) + (' …' if len(rs) > 6 else ''))
print('불일치', bad)
