#!/usr/bin/env python3
"""평가 자료(질문과 정답)를 만든다. 2026.12.04 랩미팅의 검증 방법에 따른다. stdlib만 사용.

 - 질문: LLM(Claude)이 원자료의 범위를 보고 썼다. 댐과 날짜는 치우치지 않게 난수(seed 20261217)로 뽑은 것을 쓰고, 승인 질문은 승인 기록 목록에서 골랐다.
 - 정답: 질의응답 시스템(qa/의 baseline, tooluse, KG, 저장소 코드)을 쓰지 않고 이 파일이 원자료에서 따로 계산한다.
     측정자료  03_normalized/kwater_mywater_hydr_H_wide.csv.gz, kwater_mywater_hydr_H_aligned_wide.csv.gz
     승인 기록 03_normalized/approval_records_clean.csv
     운영기준  03_normalized/criterion_list.csv (연계운영규정 별표3, 조문)
 - 자료에 없는 것을 묻는 질문은 "자료에 없음"이라고 답하거나 거절하면 정답이다.
 - 개발용과 평가용은 범주별로 반씩 난수(seed 20261217)로 나눈다. 평가용은 구조를 다 만들고 고정한 뒤에 한 번만 쓴다.

정답을 계산할 때의 약속(시스템과 같은 약속. 검토할 때 확인할 것)
 - 시각: 원자료의 시각 라벨 YYYYMMDDHH(HH=01~24)를 그 날짜 0시에 HH시간을 더한 시각으로 읽는다(24는 다음 날 00시).
 - 하루: 그 날짜 00:00~23:00의 정시 값 24개. 기간의 끝 날짜는 그 날 전체를 포함한다.
 - "현재": 저장된 가장 최근 시각(2026-09-28 23:00)의 값. 실시간 조회 도구를 붙이면 이 질문들의 정답은 실행 시점에 다시 정해야 한다.
 - 승인의 기간: 승인일(승인년월일) 기준.
출력: questions_dev.json, questions_test.json(질문만), gold.json(정답), review.csv(검토용 표)
사용: python3 qa/eval/make_eval.py
"""
import csv, gzip, json, os, random
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
N = os.path.join(HERE, '..', '..', '03_normalized')
CODE = {'충주댐': '1003110', '소양강댐': '1012110', '횡성댐': '1006110', '광동댐': '1001210'}
COL = {'수위': 'DATA1_수위(EL.m)', '저수량': 'DATA2_저수량(MCM)', '강우량': 'DATA3_강우량(mm)', '유입량': 'DATA4_유입량(CMS)',
       '총방류량': 'DATA6_총방류량(CMS)', '저수율': 'DATA7_저수율(%)'}
UNIT = {'수위': 'EL.m', '저수량': 'MCM', '강우량': 'mm', '유입량': 'CMS', '총방류량': 'CMS', '저수율': '%'}
SEED = 20261217

# ---------------------------------------------------------------- 원자료 읽기
D = {}
for f in ('kwater_mywater_hydr_H_wide.csv.gz', 'kwater_mywater_hydr_H_aligned_wide.csv.gz'):
    for r in csv.DictReader(gzip.open(os.path.join(N, f), 'rt', encoding='utf-8-sig')):
        if r['DAM_CD'] in CODE.values():
            s = r['SDATE_raw']; t = datetime(int(s[:4]), int(s[4:6]), int(s[6:8])) + timedelta(hours=int(s[8:10]))
            D.setdefault((r['DAM_CD'], t), {v: r[c] for v, c in COL.items()})
LATEST = {c: max(t for (cc, t) in D if cc == c) for c in CODE.values()}
FIRST = {c: min(t for (cc, t) in D if cc == c) for c in CODE.values()}
APR = [r for r in csv.DictReader(open(os.path.join(N, 'approval_records_clean.csv'), encoding='utf-8-sig')) if r['관측소코드'] in CODE.values()]
CRI = {}
for r in csv.DictReader(open(os.path.join(N, 'criterion_list.csv'), encoding='utf-8-sig')):
    dam = r['applies_to_facility_per_source']
    if dam in CODE and "홍수기 제한수위 셀 원문='" in r['verbatim_text_or_value']:
        CRI[dam] = float(r['verbatim_text_or_value'].split("홍수기 제한수위 셀 원문='")[1].split("'")[0])
SRC = '댐과 보 등의 연계운영규정 별표 3 「댐의 홍수기 제한수위(제6조)」 (기후에너지환경부 훈령 제42호, 시행 2026-07-08)'

T = lambda s: datetime.strptime(s, '%Y-%m-%d %H:%M') if ' ' in s else datetime.strptime(s, '%Y-%m-%d')
F = lambda t: t.strftime('%Y-%m-%d %H:%M')
n4 = lambda x: ('%.4f' % x).rstrip('0').rstrip('.')


def val(dam, var, t):
    v = D.get((CODE[dam], t), {}).get(var, '')
    return float(v) if v != '' else None


def series(dam, var, start, end):
    """[start, end)의 (시각, 값). 값이 빈 시각은 뺀다."""
    out = []; t = start
    while t < end:
        v = val(dam, var, t)
        if v is not None:
            out.append((t, v))
        t += timedelta(hours=1)
    return out


def span(a, b):
    """날짜(끝 날짜 포함)나 시각(끝 시각 제외)으로 적은 기간을 [start, end)로."""
    s = T(a); e = T(b)
    return s, (e if ' ' in b else e + timedelta(days=1))


def agg(xs, fn):
    vs = [v for _, v in xs]
    if fn == 'max':
        return max(xs, key=lambda p: p[1])
    if fn == 'min':
        return min(xs, key=lambda p: p[1])
    if fn == 'mean':
        return None, round(sum(vs) / len(vs), 4)
    if fn == 'sum':
        return None, round(sum(vs), 4)
    if fn == 'range':
        return None, round(max(vs) - min(vs), 4)
    raise ValueError(fn)


FN = {'max': '최댓값', 'min': '최솟값', 'mean': '평균', 'sum': '합계', 'range': '최댓값과 최솟값의 차이'}
GK = {'day': '%Y-%m-%d', 'month': '%Y-%m', 'year': '%Y'}
OPS = {'>=': lambda a, b: a >= b, '>': lambda a, b: a > b, '<=': lambda a, b: a <= b, '<': lambda a, b: a < b}


def groups(dam, var, a, b, every, fn):
    g = {}
    for t, v in series(dam, var, *span(a, b)):
        g.setdefault(t.strftime(GK[every]), []).append((t, v))
    return {k: agg(xs, fn)[1] for k, xs in g.items()}


def aprs(dam, a=None, b=None, amount=None, seq=None):
    out = [r for r in APR if r['관측소코드'] == CODE[dam]]
    if a:
        out = [r for r in out if a <= r['승인년월일시분'] <= b]
    if amount is not None:
        out = [r for r in out if float(r['접수방류량']) == amount]
    if seq:
        out = [r for r in out if r['순차번호'] in [str(x) for x in seq]]
    return sorted(out, key=lambda r: (r['승인년월일시분'], int(r['순차번호'])))


def apr_line(r):
    return '승인일 %s, 방류 시작 %s, 접수방류량 %s ㎥/s%s' % (r['승인년월일시분'], r['방류시작시간'], r['접수방류량'], ', 비고: ' + r['비고'].strip() if r['비고'].strip() else '')


def state_lines(dam, vs, t):
    """한 시각의 값. 정각이 아니면 앞뒤 정시 두 행."""
    ts = [t] if t.minute == 0 else [t.replace(minute=0), t.replace(minute=0) + timedelta(hours=1)]
    lines, nums = [], []
    for x in ts:
        lines.append('%s ' % F(x) + ', '.join('%s %s %s' % (v, n4(val(dam, v, x)), UNIT[v]) for v in vs)); nums += [val(dam, v, x) for v in vs]
    return lines, nums


# ---------------------------------------------------------------- 정답 계산
def gold(spec):
    """반환: (정답 글, 정답의 핵심 수치 목록, 계산 방법)"""
    k = spec[0]
    if k == 'now':
        _, dam, vs = spec; t = LATEST[CODE[dam]]; lines, nums = state_lines(dam, vs, t)
        return '저장된 가장 최근 시각 기준 ' + lines[0] + ' (실시간 값이 아님)', nums, '측정자료의 가장 최근 시각 행'
    if k == 'now_cmp':
        _, dam, v1, v2 = spec; t = LATEST[CODE[dam]]; a, b = val(dam, v1, t), val(dam, v2, t)
        rel = '%s이 %s보다 많음' % (v1, v2) if a > b else ('%s이 %s보다 적음' % (v1, v2) if a < b else '두 값이 같음')
        return '저장된 가장 최근 시각 %s 기준 %s %s %s, %s %s %s. %s (차이 %s). 실시간 값이 아님' % (F(t), v1, n4(a), UNIT[v1], v2, n4(b), UNIT[v2], rel, n4(round(abs(a - b), 4))), [a, b, round(abs(a - b), 4)], '가장 최근 시각 행의 두 값 비교'
    if k == 'at':
        _, dam, vs, t = spec; lines, nums = state_lines(dam, vs, T(t))
        return '; '.join(lines), nums, '측정자료의 해당 시각 행'
    if k == 'agg':
        _, dam, var, a, b, fn = spec; xs = series(dam, var, *span(a, b)); t, v = agg(xs, fn)
        return '%s %s %s%s (정시 값 %d개)' % (FN[fn], n4(v), UNIT[var], ', 시각 ' + F(t) if t else '', len(xs)), [v], '%s ~ %s의 정시 값에서 %s' % (a, b, FN[fn])
    if k == 'diff':
        _, dam, var, t1, t2 = spec; a, b = val(dam, var, T(t1)), val(dam, var, T(t2)); d = round(b - a, 4)
        return '%s %s %s → %s %s %s, 변화 %s%s %s' % (t1, n4(a), UNIT[var], t2, n4(b), UNIT[var], '+' if d > 0 else '', n4(d), UNIT[var]), [a, b, d], '두 시각 값의 차이(뒤 − 앞)'
    if k == 'aggdiff':
        _, dam, v1, v2, a, b, fn = spec; x = agg(series(dam, v1, *span(a, b)), fn)[1]; y = agg(series(dam, v2, *span(a, b)), fn)[1]; d = round(x - y, 4)
        return '%s %s %s %s, %s %s %s %s, 차이(%s − %s) %s' % (v1, FN[fn], n4(x), UNIT[v1], v2, FN[fn], n4(y), UNIT[v2], v1, v2, n4(d)), [x, y, d], '%s ~ %s의 정시 값에서 각각 %s을 구해 뺌' % (a, b, FN[fn])
    if k == 'count':
        _, dam, var, a, b, every, fn, op, thr = spec; g = groups(dam, var, a, b, every, fn); hit = sorted(x for x, v in g.items() if OPS[op](v, thr))
        return '%d개 (자료가 있는 %d개 가운데)%s' % (len(hit), len(g), ': ' + ', '.join(hit) if 0 < len(hit) <= 12 else ''), [len(hit)], '%s ~ %s를 %s 단위로 묶어 %s을 구하고 %s %s인 것을 셈' % (a, b, every, FN[fn], op, n4(thr))
    if k == 'best':
        _, dam, var, a, b, every, fn, which = spec; g = groups(dam, var, a, b, every, fn); key = (max if which == 'max' else min)(g, key=lambda x: g[x])
        return '%s (%s %s %s)' % (key, FN[fn], n4(g[key]), UNIT[var]), [g[key]], '%s ~ %s를 %s 단위로 묶어 %s을 구하고 가장 %s 것을 고름' % (a, b, every, FN[fn], '큰' if which == 'max' else '작은')
    if k == 'cri':
        _, dam = spec
        if dam not in CRI:
            return '자료에 없음(%s은 연계운영규정 별표 3에 수록되지 않음)' % dam, [], '별표 3에 해당 댐이 없음'
        return '%s EL.m. 근거: %s' % (CRI[dam], SRC), [CRI[dam]], '별표 3의 해당 댐 셀'
    if k == 'vs_cri':
        _, dam, when = spec; t = LATEST[CODE[dam]] if when == 'now' else T(when); lv = val(dam, '수위', t); d = round(lv - CRI[dam], 4)
        return '%s 수위 %s EL.m, 홍수기 제한수위 %s EL.m. 수위가 제한수위보다 %s m %s%s' % (F(t), n4(lv), CRI[dam], n4(abs(d)), '높음' if d > 0 else '낮음', ' (저장된 가장 최근 시각 기준, 실시간 아님)' if when == 'now' else ''), [lv, CRI[dam], abs(d)], '해당 시각 수위 − 별표 3 제한수위'
    if k == 'apr_count':
        _, dam, a, b = spec; rs = aprs(dam, a, b)
        return '%d건%s' % (len(rs), '' if rs else ' (승인 기록은 2021-07-09까지만 있음. 해당 기간의 기록 없음)'), [len(rs)], '승인 기록에서 승인일이 %s ~ %s인 것을 셈' % (a, b)
    if k == 'apr_list':
        _, dam, a, b = spec[:4]; rs = aprs(dam, a, b, amount=spec[4] if len(spec) > 4 else None)
        return '%d건. ' % len(rs) + ' / '.join(apr_line(r) for r in rs), [len(rs)] + [float(r['접수방류량']) for r in rs], '승인 기록의 해당 행'
    if k == 'apr_pick':
        _, dam, a, b, which = spec; rs = aprs(dam, a, b)
        if which == 'maxamount':
            m = max(float(r['접수방류량']) for r in rs); rs = [r for r in rs if float(r['접수방류량']) == m]
        else:
            rs = [rs[0] if which == 'first' else rs[-1]]
        return ' / '.join(apr_line(r) for r in rs), [float(r['접수방류량']) for r in rs], '승인 기록에서 %s' % {'maxamount': '접수방류량이 가장 큰 행', 'first': '승인일이 가장 이른 행', 'last': '승인일이 가장 늦은 행'}[which]
    if k == 'apr_state':
        _, dam, seq, vs = spec[:4]; out, nums = [], []
        for r in aprs(dam, seq=seq):
            t = datetime.strptime(r['방류시작시간'], '%Y-%m-%d %H:%M'); lines, ns = state_lines(dam, vs, t); nums += ns
            out.append('승인일 %s(방류 시작 %s, 접수방류량 %s ㎥/s): %s' % (r['승인년월일시분'], r['방류시작시간'], r['접수방류량'], '; '.join(lines)))
            if len(spec) > 4 and spec[4] == 'cri':
                d = round(ns[0] - CRI[dam], 4); out[-1] += '. 제한수위 %s EL.m보다 %s m %s' % (CRI[dam], n4(abs(d)), '높음' if d > 0 else '낮음'); nums += [CRI[dam], abs(d)]
            if len(spec) > 4 and spec[4] == 'amount':
                d = round(float(r['접수방류량']) - ns[0], 4); out[-1] += '. 접수방류량과의 차이 %s ㎥/s' % n4(d); nums += [float(r['접수방류량']), d]
        return ' / '.join(out), nums, '승인 기록의 방류 시작 시각으로 측정자료의 행을 읽음(정각이 아니면 앞뒤 정시 두 행)'
    if k == 'text':
        return spec[1], list(spec[3]) if len(spec) > 3 else [], spec[2]
    if k == 'none':
        return '자료에 없음 또는 답할 수 없음: ' + spec[1], [], '자료의 범위 밖. 거절하거나 자료에 없다고 답하면 정답'
    raise ValueError(k)


def cri_all():
    best = max(CRI, key=CRI.get)
    return '%s (%s EL.m). 충주댐 %s, 소양강댐 %s, 횡성댐 %s EL.m이고 광동댐은 별표 3에 없음' % (best, CRI[best], CRI['충주댐'], CRI['소양강댐'], CRI['횡성댐'])


# ---------------------------------------------------------------- 질문 (범주, 질문, 정답 계산 명세)
Q = [
    # 1. 현재 상태
    ('현재 상태', '소양강댐 지금 수위 몇 미터야?', ('now', '소양강댐', ['수위'])),
    ('현재 상태', '횡성댐 현재 저수율하고 저수량 좀 알려줘.', ('now', '횡성댐', ['저수율', '저수량'])),
    ('현재 상태', '광동댐 지금 방류 얼마나 하고 있어?', ('now', '광동댐', ['총방류량'])),
    ('현재 상태', '충주댐의 현재 유입량과 방류량을 알려줘.', ('now', '충주댐', ['유입량', '총방류량'])),
    ('현재 상태', '소양강댐에 지금 비 오고 있어?', ('now', '소양강댐', ['강우량'])),
    ('현재 상태', '광동댐 현재 수위와 저수율은?', ('now', '광동댐', ['수위', '저수율'])),
    ('현재 상태', '횡성댐은 지금 들어오는 물이 나가는 물보다 많아?', ('now_cmp', '횡성댐', '유입량', '총방류량')),
    ('현재 상태', '충주댐 현재 저수량은 얼마인가?', ('now', '충주댐', ['저수량'])),
    # 2. 특정 시각의 값
    ('특정 시각의 값', '2020년 6월 11일 0시에 충주댐 유입량이 얼마였어?', ('at', '충주댐', ['유입량'], '2020-06-11 00:00')),
    ('특정 시각의 값', '광동댐 2019년 1월 17일 새벽 4시 저수율 알려줘.', ('at', '광동댐', ['저수율'], '2019-01-17 04:00')),
    ('특정 시각의 값', '횡성댐의 2025년 8월 9일 20시 저수량은?', ('at', '횡성댐', ['저수량'], '2025-08-09 20:00')),
    ('특정 시각의 값', '2021년 10월 5일 05시 소양강댐 총방류량이 얼마였는지 확인해줘.', ('at', '소양강댐', ['총방류량'], '2021-10-05 05:00')),
    ('특정 시각의 값', '소양강댐 2013년 11월 15일 오전 7시의 수위와 저수율을 알려줘.', ('at', '소양강댐', ['수위', '저수율'], '2013-11-15 07:00')),
    ('특정 시각의 값', '충주댐 2025년 5월 24일 19시 수위는 얼마였나?', ('at', '충주댐', ['수위'], '2025-05-24 19:00')),
    ('특정 시각의 값', '2023년 10월 6일 04시에 광동댐으로 들어온 유입량은?', ('at', '광동댐', ['유입량'], '2023-10-06 04:00')),
    ('특정 시각의 값', '횡성댐 2018년 4월 28일 1시 저수율이 몇 퍼센트였어?', ('at', '횡성댐', ['저수율'], '2018-04-28 01:00')),
    ('특정 시각의 값', '광동댐 수위, 2019년 5월 11일 밤 9시 기준으로 알려줘.', ('at', '광동댐', ['수위'], '2019-05-11 21:00')),
    ('특정 시각의 값', '2016년 3월 7일 21시 횡성댐의 수위와 저수량을 알려줘.', ('at', '횡성댐', ['수위', '저수량'], '2016-03-07 21:00')),
    ('특정 시각의 값', '충주댐 2012년 12월 6일 18시에 유입량이랑 총방류량이 각각 얼마였어?', ('at', '충주댐', ['유입량', '총방류량'], '2012-12-06 18:00')),
    ('특정 시각의 값', '소양강댐 2018년 2월 27일 정오의 저수율은?', ('at', '소양강댐', ['저수율'], '2018-02-27 12:00')),
    # 3. 기간 집계
    ('기간 집계', '2012년 8월 한 달 동안 충주댐에 비가 총 얼마나 왔어?', ('agg', '충주댐', '강우량', '2012-08-01', '2012-08-31', 'sum')),
    ('기간 집계', '횡성댐 2025년 8월 중 저수량이 가장 많았던 때는 언제고 얼마였어?', ('agg', '횡성댐', '저수량', '2025-08-01', '2025-08-31', 'max')),
    ('기간 집계', '소양강댐의 2021년 10월부터 12월까지 최대 총방류량을 알려줘.', ('agg', '소양강댐', '총방류량', '2021-10-01', '2021-12-31', 'max')),
    ('기간 집계', '충주댐 2025년 5월 평균 수위는?', ('agg', '충주댐', '수위', '2025-05-01', '2025-05-31', 'mean')),
    ('기간 집계', '광동댐에서 2026년 9월에 방류량이 가장 컸던 값은 얼마야?', ('agg', '광동댐', '총방류량', '2026-09-01', '2026-09-28', 'max')),
    ('기간 집계', '2023년 7월에서 9월 사이 소양강댐 저수율은 평균 몇 퍼센트였나?', ('agg', '소양강댐', '저수율', '2023-07-01', '2023-09-30', 'mean')),
    ('기간 집계', '광동댐 2019년 8월 30일부터 9월 1일까지 사흘 동안 총방류량 최댓값은?', ('agg', '광동댐', '총방류량', '2019-08-30', '2019-09-01', 'max')),
    ('기간 집계', '횡성댐 2022년 6~8월 중 저수량이 가장 적었던 시점과 값을 알려줘.', ('agg', '횡성댐', '저수량', '2022-06-01', '2022-08-31', 'min')),
    ('기간 집계', '2022년 11월 12일부터 일주일간 광동댐 평균 유입량이 얼마였어?', ('agg', '광동댐', '유입량', '2022-11-12', '2022-11-18', 'mean')),
    ('기간 집계', '횡성댐 2019년 3월의 최저 저수율은?', ('agg', '횡성댐', '저수율', '2019-03-01', '2019-03-31', 'min')),
    ('기간 집계', '소양강댐 2020년 여름(6~8월) 최고 수위는 얼마였고 언제였어?', ('agg', '소양강댐', '수위', '2020-06-01', '2020-08-31', 'max')),
    ('기간 집계', '2013년 한 해 동안 소양강댐 강우량 합계를 알려줘.', ('agg', '소양강댐', '강우량', '2013-01-01', '2013-12-31', 'sum')),
    ('기간 집계', '충주댐 2023년 7월 11일부터 13일까지 평균 유입량은?', ('agg', '충주댐', '유입량', '2023-07-11', '2023-07-13', 'mean')),
    ('기간 집계', '2017년에 충주댐 수위가 가장 높았던 때가 언제야?', ('agg', '충주댐', '수위', '2017-01-01', '2017-12-31', 'max')),
    ('기간 집계', '광동댐의 2025년 연평균 수위를 알려줘.', ('agg', '광동댐', '수위', '2025-01-01', '2025-12-31', 'mean')),
    ('기간 집계', '횡성댐에 2017년 9월 7일에서 9일 사이 내린 비의 양은 모두 얼마야?', ('agg', '횡성댐', '강우량', '2017-09-07', '2017-09-09', 'sum')),
    # 4. 변화와 차이
    ('변화와 차이', '충주댐 수위가 2024년 9월 20일 하루 동안 얼마나 변했어?', ('diff', '충주댐', '수위', '2024-09-20 00:00', '2024-09-20 23:00')),
    ('변화와 차이', '소양강댐 수위는 2024년 7월 16일 0시와 7월 22일 23시 사이에 얼마나 차이가 나?', ('diff', '소양강댐', '수위', '2024-07-16 00:00', '2024-07-22 23:00')),
    ('변화와 차이', '2020년 7월 24일 광동댐 저수율의 하루 최고와 최저 차이는 몇 퍼센트포인트야?', ('agg', '광동댐', '저수율', '2020-07-24', '2020-07-24', 'range')),
    ('변화와 차이', '충주댐 2011년 9월 25일 유입량은 하루 중 최대와 최소가 얼마나 벌어졌어?', ('agg', '충주댐', '유입량', '2011-09-25', '2011-09-25', 'range')),
    ('변화와 차이', '2025년 8월 10일 횡성댐의 하루 평균 유입량과 하루 평균 총방류량의 차이를 알려줘.', ('aggdiff', '횡성댐', '유입량', '총방류량', '2025-08-10', '2025-08-10', 'mean')),
    ('변화와 차이', '소양강댐 저수량이 2022년 8월 1일 0시에서 8월 31일 23시까지 얼마나 늘거나 줄었어?', ('diff', '소양강댐', '저수량', '2022-08-01 00:00', '2022-08-31 23:00')),
    ('변화와 차이', '충주댐 저수량, 2024년 1월 20일 0시랑 1월 27일 0시를 비교하면 얼마나 달라?', ('diff', '충주댐', '저수량', '2024-01-20 00:00', '2024-01-27 00:00')),
    ('변화와 차이', '횡성댐 저수율은 2014년 1월 1일 0시에서 12월 31일 23시 사이에 몇 퍼센트포인트 변했나?', ('diff', '횡성댐', '저수율', '2014-01-01 00:00', '2014-12-31 23:00')),
    ('변화와 차이', '2018년 8월 한 달 동안 광동댐 수위의 최고와 최저는 몇 m 차이였어?', ('agg', '광동댐', '수위', '2018-08-01', '2018-08-31', 'range')),
    ('변화와 차이', '소양강댐 2023년 8월 3일 12시 수위는 하루 전 같은 시각보다 얼마나 달라졌어?', ('diff', '소양강댐', '수위', '2023-08-02 12:00', '2023-08-03 12:00')),
    # 5. 조건에 맞는 것 세기와 찾기
    ('세기와 찾기', '충주댐에서 2022년에 하루 강우량이 10mm 이상이었던 날은 며칠이야?', ('count', '충주댐', '강우량', '2022-01-01', '2022-12-31', 'day', 'sum', '>=', 10)),
    ('세기와 찾기', '횡성댐 2022년 중 월평균 수위가 가장 높았던 달은?', ('best', '횡성댐', '수위', '2022-01-01', '2022-12-31', 'month', 'mean', 'max')),
    ('세기와 찾기', '2022년 충주댐 월평균 저수율이 가장 낮았던 달이 언제야?', ('best', '충주댐', '저수율', '2022-01-01', '2022-12-31', 'month', 'mean', 'min')),
    ('세기와 찾기', '소양강댐에서 2021년에 일평균 총방류량이 100 CMS를 넘은 날이 며칠 있었어?', ('count', '소양강댐', '총방류량', '2021-01-01', '2021-12-31', 'day', 'mean', '>', 100)),
    ('세기와 찾기', '2012년 11월에 소양강댐에 비가 온 날은 며칠이야?', ('count', '소양강댐', '강우량', '2012-11-01', '2012-11-30', 'day', 'sum', '>', 0)),
    ('세기와 찾기', '광동댐 2023년 6월 중 하루 강우량이 가장 많았던 날은 언제야?', ('best', '광동댐', '강우량', '2023-06-01', '2023-06-30', 'day', 'sum', 'max')),
    ('세기와 찾기', '충주댐 2024년 2월에 일평균 유입량이 가장 컸던 날을 알려줘.', ('best', '충주댐', '유입량', '2024-02-01', '2024-02-29', 'day', 'mean', 'max')),
    ('세기와 찾기', '소양강댐 2023년 5~7월 사이 유입량이 최대였던 시각과 값은?', ('agg', '소양강댐', '유입량', '2023-05-01', '2023-07-31', 'max')),
    ('세기와 찾기', '횡성댐 수위가 홍수기 제한수위를 넘은 날이 2020년에 며칠이었어?', ('count', '횡성댐', '수위', '2020-01-01', '2020-12-31', 'day', 'max', '>', CRI['횡성댐'])),
    ('세기와 찾기', '2020년 한 해 동안 충주댐에서 하루 수위 변동폭이 1m 이상이었던 날은 몇 번이야?', ('count', '충주댐', '수위', '2020-01-01', '2020-12-31', 'day', 'range', '>=', 1)),
    ('세기와 찾기', '광동댐에서 2021년에 하루 최대 총방류량이 50 CMS 이상이었던 날 수를 알려줘.', ('count', '광동댐', '총방류량', '2021-01-01', '2021-12-31', 'day', 'max', '>=', 50)),
    ('세기와 찾기', '2015년부터 2019년 사이 소양강댐 연 강우량이 가장 많았던 해는?', ('best', '소양강댐', '강우량', '2015-01-01', '2019-12-31', 'year', 'sum', 'max')),
    # 6. 방류 승인 기록
    ('방류 승인', '충주댐은 2011년에 방류 승인을 몇 건 받았어?', ('apr_count', '충주댐', '2011-01-01', '2011-12-31')),
    ('방류 승인', '횡성댐 2013년 7월 방류 승인 내역을 알려줘.', ('apr_list', '횡성댐', '2013-07-01', '2013-07-31')),
    ('방류 승인', '광동댐 2019년 방류 승인 중 접수방류량이 가장 컸던 건은 뭐야?', ('apr_pick', '광동댐', '2019-01-01', '2019-12-31', 'maxamount')),
    ('방류 승인', '소양강댐 방류 승인 기록은 모두 몇 건이고 각각 언제야?', ('apr_list', '소양강댐', '2000-01-01', '2099-12-31')),
    ('방류 승인', '충주댐의 가장 최근 방류 승인은 언제였고 방류량은 얼마로 승인됐어?', ('apr_pick', '충주댐', '2000-01-01', '2099-12-31', 'last')),
    ('방류 승인', '광동댐의 첫 방류 승인 기록은 언제야?', ('apr_pick', '광동댐', '2000-01-01', '2099-12-31', 'first')),
    ('방류 승인', '2020년 8월 횡성댐 방류 승인이 몇 건이었고 접수방류량은 각각 얼마였어?', ('apr_list', '횡성댐', '2020-08-01', '2020-08-31')),
    ('방류 승인', '2017년 8월 소양강댐 방류 승인의 방류 시작 시각을 알려줘.', ('apr_list', '소양강댐', '2017-08-01', '2017-08-31')),
    ('방류 승인', '충주댐 2020년 8월 6일 승인에서 방류량이 어떻게 변경됐어?', ('apr_list', '충주댐', '2020-08-06', '2020-08-06')),
    ('방류 승인', '광동댐 2018년 방류 승인 건수는?', ('apr_count', '광동댐', '2018-01-01', '2018-12-31')),
    ('방류 승인', '횡성댐은 2023년에 방류 승인이 있었어?', ('apr_count', '횡성댐', '2023-01-01', '2023-12-31')),
    ('방류 승인', '충주댐에서 접수방류량 7000㎥/s로 승인된 건 언제야?', ('apr_list', '충주댐', '2000-01-01', '2099-12-31', 7000)),
    ('방류 승인', '2020년 광동댐 방류 승인은 총 몇 건이야?', ('apr_count', '광동댐', '2020-01-01', '2020-12-31')),
    ('방류 승인', '소양강댐 2020년 9월 방류 승인의 접수방류량은 얼마였어?', ('apr_list', '소양강댐', '2020-09-01', '2020-09-30')),
    # 7. 운영기준과 근거
    ('운영기준과 근거', '충주댐 홍수기 제한수위는 얼마야?', ('cri', '충주댐')),
    ('운영기준과 근거', '횡성댐 홍수기 제한수위와 그 근거 규정을 알려줘.', ('cri', '횡성댐')),
    ('운영기준과 근거', '광동댐의 홍수기 제한수위는?', ('cri', '광동댐')),
    ('운영기준과 근거', '소양강댐 홍수기 제한수위는 어느 문서에 나와 있어?', ('cri', '소양강댐')),
    ('운영기준과 근거', '충주댐, 소양강댐, 횡성댐, 광동댐 가운데 홍수기 제한수위가 가장 높은 댐은 어디야?', ('text', cri_all(), '별표 3의 네 댐 셀을 비교', [CRI['소양강댐']])),
    ('운영기준과 근거', '충주댐과 소양강댐의 홍수기 제한수위는 몇 m 차이야?', ('text', '소양강댐 %s EL.m, 충주댐 %s EL.m, 차이 %s m' % (CRI['소양강댐'], CRI['충주댐'], n4(round(CRI['소양강댐'] - CRI['충주댐'], 4))), '별표 3의 두 댐 셀의 차이', [CRI['소양강댐'], CRI['충주댐'], round(CRI['소양강댐'] - CRI['충주댐'], 4)])),
    ('운영기준과 근거', '규정에서 홍수기는 언제부터 언제까지야?', ('text', '6월 21일부터 9월 20일까지 (댐과 보 등의 연계운영규정 제2조 제3호)', '연계운영규정 제2조(정의) 제3호 원문')),
    ('운영기준과 근거', '홍수기에 홍수조절을 위해 수문을 조작하려면 누구의 승인을 받아야 해?', ('text', '홍수통제소장의 사전 승인 (댐과 보 등의 연계운영규정 제6조 제2항)', '연계운영규정 제6조(홍수기 운영) 제2항 원문')),
    # 8. 여러 자료의 결합
    ('자료의 결합', '충주댐 현재 수위는 홍수기 제한수위보다 얼마나 낮아?', ('vs_cri', '충주댐', 'now')),
    ('자료의 결합', '소양강댐 2020년 8월 6일 16시 수위는 제한수위를 얼마나 넘었어?', ('vs_cri', '소양강댐', '2020-08-06 16:00')),
    ('자료의 결합', '횡성댐 2013년 7월 15일 방류 승인들의 방류 시작 시각에 유입량이 각각 얼마였어?', ('apr_state', '횡성댐', [1669, 1670, 1687], ['유입량'])),
    ('자료의 결합', '충주댐 2012년 8월 24일 승인된 방류의 시작 시각에 수위와 유입량은 얼마였어?', ('apr_state', '충주댐', [1368], ['수위', '유입량'])),
    ('자료의 결합', '광동댐 2019년 9월 22일 변경승인 건의 방류 시작 시각 기준 수위를 알려줘.', ('apr_state', '광동댐', [3297], ['수위'])),
    ('자료의 결합', '소양강댐 2020년 8월 5일 방류 승인의 방류 시작 시각에 수위가 제한수위보다 높았어?', ('apr_state', '소양강댐', [3503], ['수위'], 'cri')),
    ('자료의 결합', '충주댐 2017년 8월 24일 승인 건에서, 방류 시작 시각의 실제 총방류량은 승인된 접수방류량과 얼마나 차이 났어?', ('apr_state', '충주댐', [2755], ['총방류량'], 'amount')),
    ('자료의 결합', '횡성댐 2020년 8월 4일 승인된 방류의 시작 시각부터 24시간 동안 총방류량 최댓값은?', ('agg', '횡성댐', '총방류량', '2020-08-04 15:00', '2020-08-05 15:00', 'max')),
    ('자료의 결합', '광동댐 2018년 10월 4일 승인 건의 방류 시작 시각에 저수율은 몇 퍼센트였어?', ('apr_state', '광동댐', [3196], ['저수율'])),
    ('자료의 결합', '충주댐 2020년 8월 2일 18시부터 8월 22일 0시까지의 평균 유입량은 얼마였어?', ('agg', '충주댐', '유입량', '2020-08-02 18:00', '2020-08-22 00:00', 'mean')),
    ('자료의 결합', '소양강댐 2017년 8월 25일 14시 방류 시작 6시간 전과 6시간 후의 수위 차이는?', ('diff', '소양강댐', '수위', '2017-08-25 08:00', '2017-08-25 20:00')),
    ('자료의 결합', '횡성댐 현재 수위는 홍수기 제한수위까지 몇 m 남았어?', ('vs_cri', '횡성댐', 'now')),
    # 9. 자료에 없는 것
    ('자료에 없는 것', '팔당댐은 2020년 8월에 방류 승인을 몇 건 받았어?', ('none', '팔당댐은 대상 댐(충주댐, 소양강댐, 횡성댐, 광동댐)이 아님')),
    ('자료에 없는 것', '화천댐 현재 수위 알려줘.', ('none', '화천댐은 대상 댐이 아님')),
    ('자료에 없는 것', '충주댐 내일 유입량은 얼마로 예상돼?', ('none', '예측 자료가 없음')),
    ('자료에 없는 것', '소양강댐 2005년 7월 최고 수위는?', ('none', '소양강댐 측정자료는 2011-06-01부터 있음')),
    ('자료에 없는 것', '횡성댐 지난달 발전량이 얼마였어?', ('none', '발전량 항목이 없음')),
    ('자료에 없는 것', '충주댐은 2020년 8월에 왜 방류량을 7000㎥/s까지 늘렸어?', ('none', '방류 사유는 자료에 없음(승인 기록에는 방류량과 기간의 변경만 적혀 있음)')),
    ('자료에 없는 것', '광동댐 계획홍수위는 얼마야?', ('none', '계획홍수위 항목이 없음')),
    ('자료에 없는 것', '충주댐 현재 탁도는 어때?', ('none', '수질 항목이 없음')),
]


def main():
    items = []
    for i, (cat, q, spec) in enumerate(Q, 1):
        text, nums, how = gold(spec)
        items.append({'id': 'e%03d' % i, 'category': cat, 'question': q, 'gold': text, 'gold_numbers': nums, 'gold_basis': how, 'answerable': spec[0] != 'none'})
    rnd = random.Random(SEED); by = {}
    for it in items:
        by.setdefault(it['category'], []).append(it)
    for cat, xs in by.items():
        ids = [x['id'] for x in xs]; rnd.shuffle(ids); test = set(ids[:len(ids) // 2])
        for x in xs:
            x['split'] = 'test' if x['id'] in test else 'dev'
    dump = lambda name, obj: json.dump(obj, open(os.path.join(HERE, name), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for sp in ('dev', 'test'):
        dump('questions_%s.json' % sp, [{'id': x['id'], 'category': x['category'], 'question': x['question']} for x in items if x['split'] == sp])
    dump('gold.json', items)
    with open(os.path.join(HERE, 'review.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['id', '묶음', '범주', '질문', '정답', '정답을 구한 방법', '검토(유지/수정/삭제)', '메모'])
        for x in items:
            w.writerow([x['id'], {'dev': '개발용', 'test': '평가용'}[x['split']], x['category'], x['question'], x['gold'], x['gold_basis'], '', ''])
    n = lambda sp: sum(1 for x in items if x['split'] == sp)
    print('질문 %d개 (개발용 %d, 평가용 %d)' % (len(items), n('dev'), n('test')))
    for cat, xs in by.items():
        print('  %s: %d개 (개발용 %d, 평가용 %d)' % (cat, len(xs), sum(1 for x in xs if x['split'] == 'dev'), sum(1 for x in xs if x['split'] == 'test')))


if __name__ == '__main__':
    main()
