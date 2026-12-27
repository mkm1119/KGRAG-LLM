#!/usr/bin/env python3
"""표본 대조. make_gold.py를 쓰지 않고 원자료의 시각 라벨(YYYYMMDDHH, 01~24)로 직접 찾아 다시 계산한다.
표본: 유형마다 한 문항, random.seed(20261228). 사용: python3 verify_sample.py"""
import csv, gzip, os, calendar
N = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '03_normalized')
R = {}
for f in ('kwater_mywater_hydr_H_wide.csv.gz', 'kwater_mywater_hydr_H_aligned_wide.csv.gz', 'kwater_mywater_hydr_H_update_20261130.csv.gz'):
    for r in csv.DictReader(gzip.open(os.path.join(N, f), 'rt', encoding='utf-8-sig')):
        R.setdefault((r['DAM_CD'], r['SDATE_raw']), r)
C = {'충주': '1003110', '소양강': '1012110', '횡성': '1006110', '광동': '1001210'}
K = {'수위': 'DATA1_수위(EL.m)', '강우': 'DATA3_강우량(mm)', '유입': 'DATA4_유입량(CMS)', '방류': 'DATA6_총방류량(CMS)', '저수율': 'DATA7_저수율(%)'}


def labels_of_day(y, m, d):
    """그 날 00시~23시의 라벨. 00시는 전날의 24."""
    py, pm, pd = (y, m, d - 1) if d > 1 else ((y, m - 1, calendar.monthrange(y, m - 1)[1]) if m > 1 else (y - 1, 12, 31))
    return ['%04d%02d%02d24' % (py, pm, pd)] + ['%04d%02d%02d%02d' % (y, m, d, h) for h in range(1, 24)]


def day_vals(dam, var, y, m, d):
    return [float(R[(C[dam], l)][K[var]]) for l in labels_of_day(y, m, d) if (C[dam], l) in R and R[(C[dam], l)][K[var]] != '']


def days(y, m0=1, m1=12):
    return [(y, m, d) for m in range(m0, m1 + 1) for d in range(1, calendar.monthrange(y, m)[1] + 1)]


out = []
def chk(qid, mine, gold_has):
    import json
    g = [x for x in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gold_run1.json'))) if x['번호'] == qid][0]['정답']
    ok = all(s in g for s in gold_has)
    out.append((qid, mine, g[:90], '일치' if ok else '불일치')); print(qid, '|', mine, '|', g[:90], '|', '일치' if ok else '불일치')


f4 = lambda x: ('%.4f' % x).rstrip('0').rstrip('.')
# E01-07: 라벨 2023071518
a, b = R[(C['충주'], '2023071518')][K['수위']], R[(C['소양강'], '2023071518')][K['수위']]
chk('E01-07', '원자료 라벨 2023071518: 충주 %s, 소양강 %s' % (a, b), [f4(float(a)), f4(float(b))])
# E02-07
x = [v for d in days(2022) for v in day_vals('횡성', '저수율', *d)]
chk('E02-07', '값 %d개의 평균 %s' % (len(x), f4(sum(x) / len(x))), [f4(sum(x) / len(x))])
# E03-09
i, o = sum(day_vals('충주', '유입', 2022, 8, 8)) * 3600 / 1e6, sum(day_vals('충주', '방류', 2022, 8, 8)) * 3600 / 1e6
chk('E03-09', '유입 %s, 방류 %s, 차이 %s' % (f4(i), f4(o), f4(i - o)), [f4(i), f4(o)])
# E04-10
c = sum(1 for d in days(2019) if sum(day_vals('광동', '방류', *d)) > sum(day_vals('광동', '유입', *d)))
chk('E04-10', '%d일' % c, ['%d일' % c])
# E05-02
ap = [r for r in csv.DictReader(open(os.path.join(N, 'approval_records_clean_v2.csv'), encoding='utf-8-sig'))]
r = [r for r in ap if r['관측소코드'] == C['충주'] and r['승인년월일시분'].startswith('2020-08-02')]
chk('E05-02', '승인 기록 %d행, 접수방류량 %s' % (len(r), r[0]['접수방류량']), [r[0]['접수방류량']])
# E07-09: 소양강 2020-08-05 승인 2020-08-05 15:00 ~ 2020-08-16 00:00 (두 끝 포함)
r = [r for r in ap if r['관측소코드'] == C['소양강'] and r['승인년월일시분'].startswith('2020-08-05')][0]
ls = ['20200805%02d' % h for h in range(15, 25)] + ['202008%02d%02d' % (d, h) for d in range(6, 16) for h in range(1, 25)]
v = sum(float(R[(C['소양강'], l)][K['방류']]) for l in ls) * 3600 / 1e6
chk('E07-09', '승인 기록의 기간 %s ~ %s, 라벨 %d개, %s 백만㎥' % (r['방류시작시간'], r['방류종료시간'], len(ls), f4(v)), [f4(v)])
# E08-09, E09-08
op = [r for r in csv.DictReader(open(os.path.join(N, 'operation_from_remarks_v2.csv'), encoding='utf-8-sig')) if r['operation_created'] == 'Y']
import collections
c = collections.Counter(r['operationTime'][:10] for r in op if r['댐'] == '소양강')
chk('E08-09', '같은 날 둘 이상: %s' % [d for d in c if c[d] > 1], [d for d in c if c[d] > 1])
c = collections.Counter(r['순차번호'] for r in op if r['댐'] == '충주'); m = max(c.values())
top = [(s, [r['승인년월일시분'][:10] for r in ap if r['순차번호'] == s][0]) for s in c if c[s] == m]
chk('E09-08', '운영행위 %d건인 승인: %s' % (m, top), [t[1] for t in top])
# E10-03: 2022-06-21 00시 = 라벨 2022062024
a = float(R[(C['횡성'], '2022062024')][K['수위']])
chk('E10-03', '라벨 2022062024 수위 %s, 178.2 - 수위 = %s' % (a, f4(178.2 - a)), [f4(178.2 - a)])
# N1-1
s = {d: sum(v for dd in days(2020, 8, 8) for v in day_vals(d, '강우', *dd)) for d in C}
chk('N1-1', ', '.join('%s %s' % (d, f4(v)) for d, v in s.items()), [f4(v) for v in s.values()] + [max(s, key=s.get)])
# N2-3
x = day_vals('횡성', '유입', 2022, 8, 9)
chk('N2-3', '200 이상 %d개, 최댓값 %s' % (sum(v >= 200 for v in x), f4(max(x))), ['%d시간' % sum(v >= 200 for v in x), f4(max(x))])
# N3-3
ys = {y: sum(v for d in days(y) for v in day_vals('횡성', '유입', *d)) * 3600 / 1e6 for y in range(2018, 2024)}
chk('N3-3', ', '.join('%d %.1f' % kv for kv in ys.items()), [('%.1f' % v).rstrip('0').rstrip('.') for v in ys.values()])
# N4-1
x = sum(len(day_vals('충주', '수위', *d)) for d in days(2020))
chk('N4-1', '값이 있는 시각 %d / 8784' % x, ['%d시간' % (8784 - x)])
# N5-3
x = max(v for m_ in ((6, 21, 30), (7, 1, 31), (8, 1, 31), (9, 1, 20)) for d in range(m_[1], m_[2] + 1) for v in day_vals('횡성', '수위', 2022, m_[0], d))
chk('N5-3', '2022-06-21~09-20 최고 수위 %s (제한수위 178.2)' % x, [f4(x)])
w = csv.writer(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'verify_sample_result.csv'), 'w', newline='', encoding='utf-8-sig'))
w.writerow(['번호', '따로 다시 계산한 값', '정답(앞부분)', '결과']); w.writerows(out)
