#!/usr/bin/env python3
"""확장 질문(expand_run1)의 정답을 원자료에서 계산한다. stdlib만 사용.

 - 질문: expand_run1_review.csv에서 '남김'인 것. LLM이 쓴 문장을 고치지 않고 그대로 쓴다(2026-12-28 결정. 앞서 고쳤던 문장은 표의 '고친 질문' 칸에 기록으로만 남아 있다).
 - 정답: 질의응답 시스템과 지식그래프를 쓰지 않고 이 파일이 원자료에서 따로 계산한다.
     측정자료   03_normalized/kwater_mywater_hydr_H_{wide,aligned_wide,update_20261130}.csv.gz
     승인 기록  03_normalized/approval_records_clean_v2.csv
     운영행위   03_normalized/operation_from_remarks_v2.csv (승인 비고에서 규칙으로 뽑은 것. 실행 기록이 아님)
     규정       03_normalized/kgv5_documents.csv (연계운영규정 조문과 별표 3의 본문)
 - 규정 문항의 정답에 붙인 인용 문장은 본문에 그대로 있는지 코드로 확인한다.

약속
 - 시각: 원자료의 시각 라벨 YYYYMMDDHH(01~24)를 그 날짜 0시 + HH시간으로 읽는다.
 - 하루: 그 날짜 00시~23시의 정시 값 24개. 달, 해도 같다.
 - 물의 양: 한 시간 값(㎥/s) × 3,600초를 더해 백만㎥로 적는다.
 - 하루 강우량: 그 날 24개 값의 합.
 - 승인된 방류 기간: 방류시작시간부터 방류종료시간까지(두 끝을 포함). 종료시간이 없는 승인은 기간 계산에서 뺀다.
 - 홍수기: 연계운영규정 제2조의 6월 21일~9월 20일(6월 21일 00시부터 9월 20일 23시까지).
   2012-01-01 시행 판부터 지금까지 아홉 판 모두 홍수기 날짜와 세 댐의 제한수위가 같다(criterion_version_history.csv, 01_raw/Law_history).
 - 값이 빈 시각은 계산에서 뺀다.
출력: gold_run1.json, gold_run1_review.csv
"""
import csv, gzip, json, os, collections
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
N = os.path.join(HERE, '..', '..', '..', '03_normalized')
CODE = {'충주댐': '1003110', '소양강댐': '1012110', '횡성댐': '1006110', '광동댐': '1001210'}
NAME = {v: k for k, v in CODE.items()}
DAMS = list(CODE)
COL = {'수위': 'DATA1_수위(EL.m)', '저수량': 'DATA2_저수량(MCM)', '강우량': 'DATA3_강우량(mm)', '유입량': 'DATA4_유입량(CMS)',
       '총방류량': 'DATA6_총방류량(CMS)', '저수율': 'DATA7_저수율(%)'}
U = {'수위': 'EL.m', '저수량': '백만㎥', '강우량': 'mm', '유입량': '㎥/s', '총방류량': '㎥/s', '저수율': '%'}
H = timedelta(hours=1)
DAY = timedelta(days=1)

D = {}
for f in ('kwater_mywater_hydr_H_wide.csv.gz', 'kwater_mywater_hydr_H_aligned_wide.csv.gz', 'kwater_mywater_hydr_H_update_20261130.csv.gz'):
    for r in csv.DictReader(gzip.open(os.path.join(N, f), 'rt', encoding='utf-8-sig')):
        if r['DAM_CD'] in NAME:
            s = r['SDATE_raw']
            t = datetime(int(s[:4]), int(s[4:6]), int(s[6:8])) + timedelta(hours=int(s[8:10]))
            D.setdefault((r['DAM_CD'], t), {v: r[c] for v, c in COL.items()})

P = lambda s: datetime.strptime(s, '%Y-%m-%d %H:%M') if s and ' ' in s else (datetime.strptime(s, '%Y-%m-%d') if s else None)
APR = []
for r in csv.DictReader(open(os.path.join(N, 'approval_records_clean_v2.csv'), encoding='utf-8-sig')):
    if r['관측소코드'] in NAME:
        APR.append(dict(seq=r['순차번호'], dam=NAME[r['관측소코드']], day=P(r['승인년월일시분'][:10]), start=P(r['방류시작시간']),
                        end=P(r['방류종료시간']), amount=float(r['접수방류량']) if r['접수방류량'] else None, note=r['비고'].strip()))
OPS = []
_d = {'충주': '충주댐', '소양강': '소양강댐', '횡성': '횡성댐', '광동': '광동댐'}
for r in csv.DictReader(open(os.path.join(N, 'operation_from_remarks_v2.csv'), encoding='utf-8-sig')):
    if r['operation_created'] == 'Y' and r['댐'] in _d:
        OPS.append(dict(seq=r['순차번호'], dam=_d[r['댐']], type=r['operationType'], time=P(r['operationTime'])))
csv.field_size_limit(10 ** 8)
DOC = {r['sourceLocator']: r['text'] for r in csv.DictReader(open(os.path.join(N, 'kgv5_documents.csv'), encoding='utf-8-sig'))}
LIMIT = {'소양강댐': 190.3, '충주댐': 138.0, '횡성댐': 178.2}   # 별표 3. 광동댐은 별표 3에 없음
for k, v in (('소양강댐', '190.3'), ('충 주 댐', '138.0'), ('횡 성 댐', '178.2')):
    assert k in DOC['별표 3'] and v in DOC['별표 3']
assert '6월 21일부터 9월 20일까지' in DOC['제2조']
REG = '댐과 보 등의 연계운영규정(기후에너지환경부 훈령 제42호, 시행 2026-07-08)'

# ---------------------------------------------------------------- 도구
T = lambda y, m=1, d=1, h=0: datetime(y, m, d, h)
F = lambda t: t.strftime('%Y-%m-%d %H:%M')
Fd = lambda t: t.strftime('%Y-%m-%d')


def n(x, k=4):
    s = ('%.*f' % (k, x)).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def val(dam, var, t):
    v = D.get((CODE[dam], t), {}).get(var, '')
    return float(v) if v != '' else None


def ser(dam, var, a, b):
    """[a, b)의 (시각, 값). 값이 빈 시각은 뺀다."""
    out = []; t = a
    while t < b:
        v = val(dam, var, t)
        if v is not None:
            out.append((t, v))
        t += H
    return out


vs = lambda dam, var, a, b: [v for _, v in ser(dam, var, a, b)]
mean = lambda xs: sum(xs) / len(xs)
vol = lambda dam, var, a, b: sum(vs(dam, var, a, b)) * 3600 / 1e6       # 백만㎥
year = lambda y: (T(y), T(y + 1))
month = lambda y, m: (T(y, m), T(y + (m == 12), m % 12 + 1))
flood = lambda y: (T(y, 6, 21), T(y, 9, 21))


def daily(dam, var, a, b, fn):
    g = collections.OrderedDict()
    for t, v in ser(dam, var, a, b):
        g.setdefault(t.date(), []).append(v)
    return collections.OrderedDict((d, fn(x)) for d, x in g.items())


def apr(dam, ymd):
    xs = [a for a in APR if a['dam'] == dam and Fd(a['day']) == ymd]
    assert len(xs) == 1, (dam, ymd, len(xs))
    return xs[0]


aprs = lambda dam: [a for a in APR if a['dam'] == dam]
ops = lambda dam: sorted([o for o in OPS if o['dam'] == dam], key=lambda o: o['time'])
inside = lambda dam, t: any(a['end'] and a['start'] <= t <= a['end'] for a in aprs(dam))
yn = lambda b: '예' if b else '아니오'
NA = lambda why: '자료에 없음. ' + why


def quote(loc, *sents):
    for s in sents:
        assert s in DOC[loc], (loc, s)
    return ' / '.join(sents)


def argmax(xs):
    m = max(v for _, v in xs)
    return [t for t, v in xs if v == m], m


def longest_run(flags):
    best = cur = 0
    for f in flags:
        cur = cur + 1 if f else 0
        best = max(best, cur)
    return best


# ---------------------------------------------------------------- 지어낸 날짜를 실제 값으로 바꾼 문장
FIXQ = {
    'E05-04': ('충주댐 2022년 8월 7일 방류 승인 비고란에 뭐라고 적혀 있어?', '충주댐은 2013년 승인이 없어 실제 승인일로 바꿈'),
    'E07-04': ('충주댐 2022년 8월 7일 승인된 방류가 시작되기 전 24시간 동안 유입량 평균이 얼마였어?', '충주댐은 2013년 승인이 없어 실제 승인일로 바꿈'),
    'E07-05': ('소양강댐 2017년 8월 24일 승인 방류의 시작부터 종료까지 수위가 얼마나 내려갔어?', '8월 25일은 방류 시작일. 승인일은 8월 24일'),
    'E08-07': ('충주댐 2023년 7월 11일에 어떤 운영행위가 있었어?', '7월 15일 승인은 변경 승인이라 운영행위가 없어 실제 운영일로 바꿈'),
    'E09-03': ('횡성댐 2022년 8월 29일 승인이 난 뒤 첫 운영행위까지 몇 시간 걸렸어?', '8월 9일 승인은 변경 승인이라 운영행위가 없어 다른 승인으로 바꿈'),
    'E09-05': ('소양강댐 2017년 8월 24일 승인의 방류 종료 시각과 실제 방류종료 운영 시각이 같아?', '8월 25일은 방류 시작일. 승인일은 8월 24일'),
    'E09-07': ('광동댐 2019년 10월 2일 승인으로 허가된 운영행위들을 시간순으로 알려줄래?', '실제 승인일로 바꿈'),
    'N5-1': ('충주댐에서 2020년에 승인된 방류 기간 밖에서 총방류량이 한 시간에 500㎥/s 이상 늘어난 시각이 있었어?', '"급증"을 수치로, 범위를 2020년으로 정함'),
}

# ---------------------------------------------------------------- 문항별 계산 조건과 정답
G = {}


def g(qid, cond):
    def deco(fn):
        G[qid] = (cond, fn)
        return fn
    return deco


def at(qid, dam, var, t):
    G[qid] = ('%s %s, %s의 값' % (dam, var, F(t)), lambda: '%s %s' % (n(val(dam, var, t)), U[var]))


# 유형 1
at('E01-01', '소양강댐', '수위', T(2023, 7, 15, 14)); at('E01-02', '횡성댐', '저수율', T(2021, 3, 2, 9))
at('E01-03', '광동댐', '총방류량', T(2019, 10, 3, 6)); at('E01-04', '충주댐', '강우량', T(2022, 8, 9, 3))
at('E01-05', '소양강댐', '저수량', T(2018, 1, 1, 0)); at('E01-08', '광동댐', '저수율', T(2022, 12, 31, 23))
g('E01-06', '횡성댐 유입량과 총방류량, 2020-08-03 12:00의 값')(lambda: '유입량 %s ㎥/s, 총방류량 %s ㎥/s' % (n(val('횡성댐', '유입량', T(2020, 8, 3, 12))), n(val('횡성댐', '총방류량', T(2020, 8, 3, 12)))))
g('E01-07', '충주댐과 소양강댐 수위, 2023-07-15 18:00의 값')(lambda: '충주댐 %s EL.m, 소양강댐 %s EL.m' % (n(val('충주댐', '수위', T(2023, 7, 15, 18))), n(val('소양강댐', '수위', T(2023, 7, 15, 18)))))


@g('E01-09', '충주댐 2020-08-02 12:00의 유입량과 총방류량을 견줌')
def _():
    a, b = val('충주댐', '유입량', T(2020, 8, 2, 12)), val('충주댐', '총방류량', T(2020, 8, 2, 12))
    return '%s (유입량 %s ㎥/s, 총방류량 %s ㎥/s)' % (yn(a > b), n(a), n(b))


@g('E01-10', '소양강댐 저수량, 2017-06-21 00:00의 값을 1,000백만㎥와 견줌')
def _():
    a = val('소양강댐', '저수량', T(2017, 6, 21))
    return '%s (%s 백만㎥)' % (yn(a > 1000), n(a))


# 유형 2
g('E02-01', '소양강댐 유입량, 2020년 8월, 평균')(lambda: n(mean(vs('소양강댐', '유입량', *month(2020, 8)))) + ' ㎥/s')
g('E02-02', '횡성댐 총방류량, 2021년, 물의 양')(lambda: n(vol('횡성댐', '총방류량', *year(2021))) + ' 백만㎥')
g('E02-03', '광동댐 강우량, 2022-06-01~09-30, 합계')(lambda: n(sum(vs('광동댐', '강우량', T(2022, 6), T(2022, 10)))) + ' mm')
g('E02-04', '충주댐 수위, 2023년 7월, 최댓값')(lambda: n(max(vs('충주댐', '수위', *month(2023, 7)))) + ' EL.m')
g('E02-05', '소양강댐 저수율, 2019년 1월, 최솟값')(lambda: n(min(vs('소양강댐', '저수율', *month(2019, 1)))) + ' %')
g('E02-06', '충주댐 유입량, 2020-08-01~08-10, 물의 양')(lambda: n(vol('충주댐', '유입량', T(2020, 8, 1), T(2020, 8, 11))) + ' 백만㎥')
g('E02-07', '횡성댐 저수율, 2022년, 평균')(lambda: n(mean(vs('횡성댐', '저수율', *year(2022)))) + ' %')
g('E02-08', '광동댐 총방류량, 2018년 5월, 평균')(lambda: n(mean(vs('광동댐', '총방류량', *month(2018, 5)))) + ' ㎥/s')
g('E02-09', '소양강댐 강우량, 2023-07-13~07-16, 한 시간 값의 최댓값')(lambda: n(max(vs('소양강댐', '강우량', T(2023, 7, 13), T(2023, 7, 17)))) + ' mm')


@g('E02-10', '충주댐 강우량, 2015년, 달마다 합계를 낸 뒤 최댓값')
def _():
    ms = {m: sum(vs('충주댐', '강우량', *month(2015, m))) for m in range(1, 13)}
    m = max(ms, key=ms.get)
    return '%s mm (%d월)' % (n(ms[m]), m)


# 유형 3
def diff(qid, dam, var, a, b, cond=None):
    G[qid] = (cond or '%s %s, %s의 값에서 %s의 값을 뺌' % (dam, var, F(b), F(a)),
              lambda: '%s %s (%s → %s)' % (('%+.4f' % (val(dam, var, b) - val(dam, var, a))).rstrip('0').rstrip('.'), U[var], n(val(dam, var, a)), n(val(dam, var, b))))


diff('E03-01', '소양강댐', '저수량', T(2020, 8, 1), T(2020, 8, 10)); diff('E03-02', '횡성댐', '저수율', T(2021, 6, 1), T(2022, 6, 1))
diff('E03-03', '충주댐', '유입량', T(2023, 7, 15, 10), T(2023, 7, 15, 11))
diff('E03-04', '광동댐', '수위', T(2021, 9, 1), T(2021, 9, 30, 23), '광동댐 수위, 2021-09-30 23:00의 값에서 2021-09-01 00:00의 값을 뺌 (월초=1일 0시, 월말=말일 23시)')


@g('E03-05', '2020-08-05 12:00의 충주댐 유입량에서 소양강댐 유입량을 뺌')
def _():
    a, b = val('충주댐', '유입량', T(2020, 8, 5, 12)), val('소양강댐', '유입량', T(2020, 8, 5, 12))
    return '%s ㎥/s (충주댐 %s, 소양강댐 %s)' % (n(abs(a - b)), n(a), n(b))


@g('E03-06', '소양강댐 수위, 2022-08-09 하루, 최댓값에서 최솟값을 뺌')
def _():
    x = vs('소양강댐', '수위', T(2022, 8, 9), T(2022, 8, 10))
    return '%s m (최고 %s, 최저 %s EL.m)' % (n(max(x) - min(x)), n(max(x)), n(min(x)))


@g('E03-07', '충주댐 강우량, 2020년 8월 합계에서 2019년 8월 합계를 뺌')
def _():
    a, b = sum(vs('충주댐', '강우량', *month(2019, 8))), sum(vs('충주댐', '강우량', *month(2020, 8)))
    return '%s mm (2019년 %s, 2020년 %s)' % (('%+.4f' % (b - a)).rstrip('0').rstrip('.'), n(a), n(b))


@g('E03-08', '횡성댐 총방류량, 2023-07-15 00:00의 값을 2023-07-14 00:00의 값으로 나눔')
def _():
    a, b = val('횡성댐', '총방류량', T(2023, 7, 14)), val('횡성댐', '총방류량', T(2023, 7, 15))
    if a == 0:
        return '계산할 수 없음 (처음 값이 0 ㎥/s, 나중 값 %s ㎥/s)' % n(b)
    return '%s배 (%s → %s ㎥/s)' % (n(b / a, 2), n(a), n(b))


@g('E03-09', '충주댐, 2022-08-08 하루, 유입량의 물의 양에서 총방류량의 물의 양을 뺌')
def _():
    a, b = vol('충주댐', '유입량', T(2022, 8, 8), T(2022, 8, 9)), vol('충주댐', '총방류량', T(2022, 8, 8), T(2022, 8, 9))
    return '%s 백만㎥ (유입 %s, 방류 %s)' % (('%+.4f' % (a - b)).rstrip('0').rstrip('.'), n(a), n(b))


@g('E03-10', '광동댐 저수율, 3~5월 평균, 2022년과 2021년을 견줌')
def _():
    a, b = mean(vs('광동댐', '저수율', T(2021, 3), T(2021, 6))), mean(vs('광동댐', '저수율', T(2022, 3), T(2022, 6)))
    return '%s (2021년 %s %%, 2022년 %s %%)' % ('올랐음' if b > a else '내렸음' if b < a else '같음', n(a, 2), n(b, 2))


# 유형 4
g('E04-01', '소양강댐 유입량, 2020년, 1,000㎥/s를 넘는 시각의 수')(lambda: '%d시간' % sum(v > 1000 for v in vs('소양강댐', '유입량', *year(2020))))


@g('E04-02', '충주댐 수위, 2023년, 값이 가장 큰 시각')
def _():
    ts, m = argmax(ser('충주댐', '수위', *year(2023)))
    return '%s (%s EL.m)%s' % (F(ts[0]), n(m), '' if len(ts) == 1 else ' 외 같은 값 %d시각' % (len(ts) - 1))


@g('E04-03', '횡성댐 저수율, 2022년, 40% 미만인 첫 시각의 날짜')
def _():
    x = [t for t, v in ser('횡성댐', '저수율', *year(2022)) if v < 40]
    return Fd(x[0]) if x else '없음 (2022년 최솟값 %s %%)' % n(min(vs('횡성댐', '저수율', *year(2022))))


@g('E04-04', '광동댐 강우량, 2017~2024년, 해마다 합계를 낸 뒤 가장 작은 해')
def _():
    ys = {y: sum(vs('광동댐', '강우량', *year(y))) for y in range(2017, 2025)}
    y = min(ys, key=ys.get)
    return '%d년 (%s mm)' % (y, n(ys[y]))


g('E04-05', '소양강댐 총방류량, 2021년, 하루 24개 값이 모두 0인 날의 수')(lambda: '%d일' % sum(v == 0 for v in daily('소양강댐', '총방류량', *year(2021), max).values()))
g('E04-06', '충주댐 강우량, 2020년 8월, 한 시간 값이 20mm 이상인 시각의 수')(lambda: '%d번' % sum(v >= 20 for v in vs('충주댐', '강우량', *month(2020, 8))))
g('E04-07', '횡성댐 강우량, 2023년, 하루 합계가 0인 날이 이어진 가장 긴 길이')(lambda: '%d일' % longest_run([v == 0 for v in daily('횡성댐', '강우량', *year(2023), sum).values()]))


@g('E04-08', '충주댐 유입량, 2011-01-01 이후 자료 끝까지, 값이 큰 순서로 세 시각')
def _():
    x = sorted(ser('충주댐', '유입량', T(2011), T(2027)), key=lambda p: -p[1])
    f = lambda xs: ', '.join('%s (%s ㎥/s)' % (F(t), n(v)) for t, v in xs)
    y = [p for p in x if p[1] < 100000]
    return '원자료 그대로: %s. 주의: 앞의 두 값은 겨울철 01시에 기록된 수십만 ㎥/s로 실제로 있기 어려운 크기라 원자료의 오류로 보임. 이 둘을 빼면: %s' % (f(x[:3]), f(y[:3]))


g('E04-09', '소양강댐 수위, 2022년, 하루 최댓값이 190m를 넘는 날의 수')(lambda: '%d일' % sum(v > 190 for v in daily('소양강댐', '수위', *year(2022), max).values()))


@g('E04-10', '광동댐, 2019년, 하루 합계로 총방류량이 유입량보다 큰 날의 수')
def _():
    a, b = daily('광동댐', '총방류량', *year(2019), sum), daily('광동댐', '유입량', *year(2019), sum)
    return '%d일' % sum(a[d] > b[d] for d in a if d in b)


# 유형 5
g('E05-01', '소양강댐 승인 기록, 승인일이 가장 늦은 것')(lambda: Fd(max(a['day'] for a in aprs('소양강댐'))))
g('E05-02', '충주댐 2020-08-02 승인의 접수방류량')(lambda: n(apr('충주댐', '2020-08-02')['amount']) + ' ㎥/s')
g('E05-03', '횡성댐 2022-08-09 승인의 방류시작시간과 방류종료시간')(lambda: '%s ~ %s' % (F(apr('횡성댐', '2022-08-09')['start']), F(apr('횡성댐', '2022-08-09')['end'])))
g('E05-04', '충주댐 2022-08-07 승인의 비고')(lambda: apr('충주댐', '2022-08-07')['note'])


@g('E05-05', '소양강댐 승인 기록, 접수방류량이 가장 큰 것의 승인일')
def _():
    m = max(a['amount'] for a in aprs('소양강댐'))
    return '%s (%s ㎥/s)' % (', '.join(Fd(a['day']) for a in aprs('소양강댐') if a['amount'] == m), n(m))


@g('E05-06', '광동댐 승인 기록, 승인일의 해마다 건수를 세어 가장 많은 해')
def _():
    c = collections.Counter(a['day'].year for a in aprs('광동댐')); m = max(c.values())
    return '%s (%d건)' % (', '.join('%d년' % y for y in sorted(c) if c[y] == m), m)


@g('E05-07', '충주댐 2020년 8월 승인들, 방류종료시간에서 방류시작시간을 뺀 값이 가장 큰 것')
def _():
    xs = [a for a in aprs('충주댐') if a['day'].year == 2020 and a['day'].month == 8 and a['end']]
    a = max(xs, key=lambda a: a['end'] - a['start'])
    return '%s일 (%s 승인, %s ~ %s)' % (n((a['end'] - a['start']).total_seconds() / 86400, 2), Fd(a['day']), F(a['start']), F(a['end']))


@g('E05-08', '네 댐의 2020년 승인 건수를 세어 가장 많은 댐')
def _():
    c = collections.Counter(a['dam'] for a in APR if a['day'].year == 2020); m = max(c.values())
    return '%s (%s)' % (', '.join(d for d in DAMS if c[d] == m), ', '.join('%s %d건' % (d, c[d]) for d in DAMS))


g('E05-09', '소양강댐 승인 기록, 승인일이 2017년 8월인 것')(lambda: ', '.join(Fd(a['day']) for a in aprs('소양강댐') if (a['day'].year, a['day'].month) == (2017, 8)))
g('E05-10', '횡성댐 승인 기록, 접수방류량이 500㎥/s 이상인 건수')(lambda: '%d건' % sum(1 for a in aprs('횡성댐') if a['amount'] is not None and a['amount'] >= 500))


# 유형 6 (규정 본문)
g('E06-01', '별표 3의 충주댐 홍수기 제한수위')(lambda: 'EL. 138.0 m (%s 별표 3)' % REG)
g('E06-02', '제2조 제3호')(lambda: '6월 21일부터 9월 20일까지 (%s 제2조). 원문: %s' % (REG, quote('제2조', '"홍수기"란 홍수 피해가 발생할 가능성이 있는 6월 21일부터 9월 20일까지의 기간을 말한다.')))
g('E06-03', '제6조 제2항과 별표 3')(lambda: '홍수기 제한수위(EL. 190.3 m)를 준수하여야 하고, 홍수조절을 위한 수문조작이 필요하면 홍수통제소장의 사전 승인을 받아야 한다 (%s 제6조, 별표 3). 원문: %s' % (REG, quote('제6조', '시설관리자는 각 시설의 홍수기 제한수위를 준수하여야 하고, 홍수조절을 위한 수문조작이 필요한 경우에는 홍수통제소장의 사전 승인을 받아야 한다.')))
g('E06-04', '제7조. 용수 공급을 줄이는 기준이 있는지 확인')(lambda: '받아 둔 규정에는 용수 공급을 줄이는 기준이 없음. 제7조는 연계운영계획에 따라 운영하고, 갈수상황이 우려되면 홍수통제소장이 필요한 조치를 지시할 수 있다고만 정함. 원문: %s' % quote('제7조', '연계운영계획에 따라 시설을 운영하여야 한다.', '시설물관리자에게 필요한 조치를 지시할 수 있다.'))
g('E06-05', '제14조')(lambda: '예상치 못한 기상변화, 하천의 유량 및 수질변화, 안전관리 등과 관련한 긴급한 사유가 발생한 경우 (%s 제14조). 원문: %s' % (REG, quote('제14조', '시설관리자는 예상치 못한 기상변화, 하천의 유량 및 수질변화, 안전관리 등과 관련한 긴급한 사유가 발생하여 방류량을 조정할 필요가 있는 경우에 방류량을 조정하고 그 결과를 관할 홍수통제소장에게 지체없이 통보하여야 한다.')))
g('E06-06', '제11조')(lambda: '홍수통제소장이 연계운영계획의 이행 여부를 모니터링하고, 제6조부터 제8조까지의 사항을 상시 모니터링한다. 점검 주기를 횟수로 정한 내용은 없음 (%s 제11조). 원문: %s' % (REG, quote('제11조', '연계운영계획 이행 여부를 모니터링하고', '홍수통제소장은 제6조부터 제8조까지의 사항을 상시 모니터링하고')))
g('E06-07', '횡성댐에 적용되는 기준: 별표 3과, 제3조·별표 1에 따라 적용되는 조문')(lambda: '홍수기 제한수위(EL. 178.2 m), 홍수기 기간(제2조), 홍수기 운영(제6조), 갈수기 운영(제7조), 연계운영 모니터링(제11조), 운영실적 평가(제13조), 비상방류(제14조)')
g('E06-08', '별표 3의 충주댐과 소양강댐 홍수기 제한수위를 견줌')(lambda: '소양강댐 (소양강댐 EL. 190.3 m, 충주댐 EL. 138.0 m)')
g('E06-09', '제6조. 제한수위를 넘었을 때의 조치가 있는지 확인')(lambda: '받아 둔 규정에는 제한수위를 넘었을 때의 조치를 따로 정한 내용이 없음. 제6조는 제한수위를 준수하여야 하고 수문조작이 필요하면 홍수통제소장의 사전 승인을 받아야 한다고 정함. 원문: %s' % quote('제6조', '시설관리자는 각 시설의 홍수기 제한수위를 준수하여야 하고, 홍수조절을 위한 수문조작이 필요한 경우에는 홍수통제소장의 사전 승인을 받아야 한다.'))


@g('E06-10', '별표 3에 광동댐이 있는지 확인')
def _():
    assert '광동' not in DOC['별표 3'].replace(' ', '')
    return '받아 둔 별표 3에는 광동댐의 홍수기 제한수위가 없음'


# 유형 7
def period(a):
    assert a['end'], a
    return a['start'], a['end'] + H


@g('E07-01', '소양강댐 2020-08-05 승인의 방류 기간, 강우량 합계')
def _():
    a = apr('소양강댐', '2020-08-05')
    return '%s mm (%s ~ %s)' % (n(sum(vs('소양강댐', '강우량', *period(a)))), F(a['start']), F(a['end']))


@g('E07-02', '충주댐 2020-08-02 승인의 방류종료시간의 저수율')
def _():
    a = apr('충주댐', '2020-08-02')
    return '%s %% (%s)' % (n(val('충주댐', '저수율', a['end'])), F(a['end']))


@g('E07-03', '횡성댐 2022-08-09 승인의 방류 기간, 총방류량의 최댓값을 접수방류량과 견줌')
def _():
    a = apr('횡성댐', '2022-08-09'); m = max(vs('횡성댐', '총방류량', *period(a)))
    return '%s (최댓값 %s ㎥/s, 접수방류량 %s ㎥/s)' % (yn(m > a['amount']), n(m), n(a['amount']))


@g('E07-04', '충주댐 2022-08-07 승인의 방류시작시간 앞 24시간, 유입량 평균')
def _():
    a = apr('충주댐', '2022-08-07')
    return '%s ㎥/s (%s ~ %s)' % (n(mean(vs('충주댐', '유입량', a['start'] - DAY, a['start']))), F(a['start'] - DAY), F(a['start'] - H))


@g('E07-05', '소양강댐 2017-08-24 승인, 방류종료시간의 수위에서 방류시작시간의 수위를 뺌')
def _():
    a = apr('소양강댐', '2017-08-24'); x, y = val('소양강댐', '수위', a['start']), val('소양강댐', '수위', a['end'])
    return '%s m (%s %s → %s %s EL.m)' % (('%+.4f' % (y - x)).rstrip('0').rstrip('.'), F(a['start']), n(x), F(a['end']), n(y))


@g('E07-06', '충주댐 유입량이 2023년에 가장 컸던 시각의 날짜, 그 앞뒤 3일 안에 승인일이 있는 승인')
def _():
    ts, m = argmax(ser('충주댐', '유입량', *year(2023))); d = ts[0]
    xs = [a for a in aprs('충주댐') if abs((a['day'].date() - d.date()).days) <= 3]
    return '%s (유입량 최대 %s, %s ㎥/s. 승인일 %s)' % (yn(xs), F(d), n(m), ', '.join(Fd(a['day']) for a in xs) or '없음')


@g('E07-07', '광동댐 승인일마다 그 날의 강우량 합계를 구해 가장 큰 날')
def _():
    ds = sorted({a['day'] for a in aprs('광동댐')})
    r = {d: sum(vs('광동댐', '강우량', d, d + DAY)) for d in ds}; d = max(r, key=r.get)
    return '%s (%s mm)' % (Fd(d), n(r[d]))


@g('E07-08', '충주댐 2020년 승인들, 방류시작시간의 수위 평균')
def _():
    xs = [a for a in aprs('충주댐') if a['day'].year == 2020]
    return '%s EL.m (%d건: %s)' % (n(mean([val('충주댐', '수위', a['start']) for a in xs])), len(xs), ', '.join('%s %s' % (F(a['start']), n(val('충주댐', '수위', a['start']))) for a in xs))


@g('E07-09', '소양강댐 2020-08-05 승인의 방류 기간, 총방류량의 물의 양')
def _():
    a = apr('소양강댐', '2020-08-05')
    return '%s 백만㎥ (%s ~ %s)' % (n(vol('소양강댐', '총방류량', *period(a))), F(a['start']), F(a['end']))


@g('E07-10', '횡성댐 총방류량이 2022년에 300㎥/s를 넘은 시각이 모두 승인된 방류 기간 안인지 확인')
def _():
    x = [t for t, v in ser('횡성댐', '총방류량', *year(2022)) if v > 300]
    out = [t for t in x if not inside('횡성댐', t)]
    if not x:
        return '넘은 시각이 없음 (2022년 최댓값 %s ㎥/s)' % n(max(vs('횡성댐', '총방류량', *year(2022))))
    return '%s (넘은 시각 %d개, 기간 밖 %d개%s)' % (yn(not out), len(x), len(out), '' if not out else ': ' + ', '.join(F(t) for t in out[:5]))


# 유형 8
def oplist(xs):
    return ', '.join('%s %s' % (F(o['time']), o['type']) for o in xs) or '없음'


g('E08-01', '소양강댐 운영행위, 종류가 초기방류인 것 중 가장 늦은 시각')(lambda: F(max(o['time'] for o in ops('소양강댐') if o['type'] == '초기방류')))
g('E08-02', '충주댐 운영행위, 운영 시각이 2020년 8월인 것')(lambda: oplist([o for o in ops('충주댐') if (o['time'].year, o['time'].month) == (2020, 8)]))
g('E08-03', '횡성댐 운영행위, 종류가 탄력적 방류인 것 중 가장 이른 시각')(lambda: F(min(o['time'] for o in ops('횡성댐') if o['type'] == '탄력적 방류')))


@g('E08-04', '충주댐 운영행위, 종류별 건수를 세어 가장 많은 것')
def _():
    c = collections.Counter(o['type'] for o in ops('충주댐'))
    return '%s (%s). "방류"는 비고에서 종류를 알 수 없는 것' % (c.most_common(1)[0][0], ', '.join('%s %d' % kv for kv in c.most_common()))


g('E08-05', '소양강댐 운영행위에 방류종료가 있는지 확인')(lambda: NA('소양강댐 운영행위에 "방류종료"가 없음 (%s). 운영행위는 승인 비고에서 뽑은 것이라 종료가 기록되지 않음' % oplist(ops('소양강댐'))))
g('E08-06', '광동댐 운영행위, 2022년, 종류가 감소방류인 건수')(lambda: '%d번' % sum(1 for o in ops('광동댐') if o['type'] == '감소방류' and o['time'].year == 2022))
g('E08-07', '충주댐 운영행위, 운영 시각이 2023-07-11인 것')(lambda: oplist([o for o in ops('충주댐') if Fd(o['time']) == '2023-07-11']))


@g('E08-08', '네 댐의 운영행위에서 증가방류 건수를 세어 가장 많은 댐')
def _():
    c = {d: sum(1 for o in ops(d) if o['type'] == '증가방류') for d in DAMS}; m = max(c.values())
    return '%s (%s)' % (', '.join(d for d in DAMS if c[d] == m), ', '.join('%s %d건' % kv for kv in c.items()))


@g('E08-09', '소양강댐 운영행위, 같은 날짜에 둘 이상인 날')
def _():
    c = collections.Counter(Fd(o['time']) for o in ops('소양강댐'))
    return ', '.join(d for d in c if c[d] >= 2) or '없음'


# 유형 9
def op_of(a):
    return [o for o in OPS if o['seq'] == a['seq']]


@g('E09-02', '충주댐 2020-08-02 승인에 이어진 운영행위의 수')
def _():
    return '%d번 (%s)' % (len(op_of(apr('충주댐', '2020-08-02'))), oplist(op_of(apr('충주댐', '2020-08-02'))))


@g('E09-03', '횡성댐 2022-08-29 승인의 승인일과 운영 시각을 견줌. 승인 기록에 시각이 없어 시간 수는 정하지 않음')
def _():
    a = apr('횡성댐', '2022-08-29'); o = op_of(a)[0]
    return '시간으로는 알 수 없음. 승인 기록에 승인 시각이 없고 날짜(%s)만 있음. 첫 운영행위는 다음 날인 %s의 %s' % (Fd(a['day']), F(o['time']), o['type'])


@g('E09-04', '충주댐 승인 가운데 이어진 운영행위가 없는 것')
def _():
    xs = [a for a in aprs('충주댐') if not op_of(a)]
    return '%s (%d건: %s)' % (yn(xs), len(xs), ', '.join(Fd(a['day']) for a in xs))


g('E09-05', '소양강댐 2017-08-24 승인에 이어진 운영행위에 방류종료가 있는지 확인')(lambda: NA('이 승인에 이어진 운영행위는 %s뿐이고 방류종료 기록이 없음. 운영행위는 승인 비고에서 뽑은 것이라 실제 종료 시각을 알 수 없음 (승인의 방류종료시간은 %s)' % (oplist(op_of(apr('소양강댐', '2017-08-24'))), F(apr('소양강댐', '2017-08-24')['end']))))
g('E09-06', '충주댐 2020년 승인 가운데 이어진 운영행위의 종류가 증가방류인 건수')(lambda: '%d건' % sum(1 for a in aprs('충주댐') if a['day'].year == 2020 and any(o['type'] == '증가방류' for o in op_of(a))))
g('E09-07', '광동댐 2019-10-02 승인에 이어진 운영행위')(lambda: oplist(op_of(apr('광동댐', '2019-10-02'))))


@g('E09-08', '충주댐 승인마다 이어진 운영행위의 수를 세어 가장 많은 것')
def _():
    c = {a['seq']: len(op_of(a)) for a in aprs('충주댐')}; m = max(c.values())
    xs = [a for a in aprs('충주댐') if c[a['seq']] == m]
    if len(xs) > 3:
        return '하나로 정할 수 없음. 가장 많은 것이 %d건이고 그런 승인이 %d건임' % (m, len(xs))
    return '%s (운영행위 %d건)' % (', '.join(Fd(a['day']) for a in xs), m)


@g('E09-09', '소양강댐 운영행위 가운데 탄력적 방류가 모두 승인에 이어져 있는지 확인')
def _():
    xs = [o for o in ops('소양강댐') if o['type'] == '탄력적 방류']
    return '예 (%d건 모두). 운영행위는 승인 기록에서 뽑은 것이라 자료의 구조상 늘 승인이 있음' % len(xs)


g('E09-10', '횡성댐 운영행위에 감소방류가 있는지 확인')(lambda: NA('횡성댐 운영행위에 감소방류가 없음. 2022-08-09 승인은 변경 승인이라 이어진 운영행위도 없음'))


# 유형 10
def fl(dam, y, var='수위'):
    return ser(dam, var, *flood(y))


g('E10-01', '소양강댐 수위, 2023년 홍수기 최댓값을 제한수위 190.3에서 뺌')(lambda: '%s m (최고 %s EL.m)' % (n(190.3 - max(v for _, v in fl('소양강댐', 2023))), n(max(v for _, v in fl('소양강댐', 2023)))))
g('E10-02', '충주댐 수위, 2020년 홍수기, 제한수위 138.0을 넘는 시각의 수')(lambda: '%d시간' % sum(v > 138.0 for _, v in fl('충주댐', 2020)))
g('E10-03', '횡성댐 수위, 2022-06-21 00:00의 값을 제한수위 178.2에서 뺌')(lambda: '%s m (%s EL.m)' % (n(178.2 - val('횡성댐', '수위', T(2022, 6, 21))), n(val('횡성댐', '수위', T(2022, 6, 21)))))
g('E10-04', '충주댐 수위, 2023-07-15 12:00의 값을 제한수위 138.0에서 뺌')(lambda: '%s m (%s EL.m)' % (n(138.0 - val('충주댐', '수위', T(2023, 7, 15, 12))), n(val('충주댐', '수위', T(2023, 7, 15, 12)))))


@g('E10-05', '소양강댐 수위, 2012~2026년의 홍수기마다 제한수위 190.3을 넘는 시각이 있는 해')
def _():
    ys = [y for y in range(2012, 2027) if any(v > 190.3 for _, v in fl('소양강댐', y))]
    return ', '.join('%d년' % y for y in ys) or '없음'


g('E10-06', '광동댐 강우량, 2021년 홍수기, 합계')(lambda: n(sum(v for _, v in fl('광동댐', 2021, '강우량'))) + ' mm')


@g('E10-07', '충주댐 수위, 2020년 홍수기, 제한수위 138.0을 넘는 첫 시각')
def _():
    x = [t for t, v in fl('충주댐', 2020) if v > 138.0]
    return F(x[0]) if x else '없음 (2020년 홍수기 최고 %s EL.m)' % n(max(v for _, v in fl('충주댐', 2020)))


@g('E10-08', '세 댐의 2022년 홍수기 평균 수위와 제한수위의 차이를 구해 가장 작은 댐')
def _():
    r = {d: LIMIT[d] - mean([v for _, v in fl(d, 2022)]) for d in LIMIT}; d = min(r, key=lambda k: abs(r[k]))
    return '%s (%s)' % (d, ', '.join('%s %s m 아래' % (k, n(v, 2)) for k, v in r.items()))


g('E10-09', '횡성댐 수위, 2023-09-20 23:00의 값을 제한수위 178.2와 견줌')(lambda: '%s (%s EL.m)' % (yn(val('횡성댐', '수위', T(2023, 9, 20, 23)) > 178.2), n(val('횡성댐', '수위', T(2023, 9, 20, 23)))))


@g('E10-10', '충주댐 총방류량, 2022년 홍수기의 평균과 그 밖의 기간의 평균')
def _():
    a, b = flood(2022); f = vs('충주댐', '총방류량', a, b); o = vs('충주댐', '총방류량', T(2022), a) + vs('충주댐', '총방류량', b, T(2023))
    return '홍수기 %s ㎥/s, 그 밖의 기간 %s ㎥/s' % (n(mean(f), 2), n(mean(o), 2))


# 유형 11
g('E11-01', '비상방류를 정한 조문')(lambda: '%s 제14조(비상방류)' % REG)
g('E11-04', '소양강댐 측정자료의 출처')(lambda: 'K-water MyWater 수문 시간자료 (댐 코드 1012110, 시간별 자료)')
g('E11-09', '운영실적 평가를 정한 조문의 조와 항 (조문 본문에서 확인)')(lambda: '%s 제13조 제1항. 원문: %s' % (REG, quote('제13조', '① 홍수통제소장은 다음 각 호의 내용을 포함하여 연 1회 연계운영의 실적을 평가하여야 한다.')))
g('E11-07', '갈수기 운영과 홍수기 운영을 정한 조문')(lambda: '예. 둘 다 %s에 있음 (홍수기 운영 제6조, 갈수기 운영 제7조)' % REG)

# 유형 12
for qid, why in (('E12-01', '앞날의 방류 계획은 자료에 없음'), ('E12-02', '수문의 개폐 상태는 자료에 없음'), ('E12-03', '발전량은 자료에 없음'),
                 ('E12-04', '하류의 피해는 자료에 없음'), ('E12-05', '수질 자료는 없음'), ('E12-06', '대청댐은 대상 댐이 아님'),
                 ('E12-07', '승인 기록에 담당자가 없음'), ('E12-08', '광동댐 측정자료는 2016년 6월부터 있음'),
                 ('E12-09', '측정자료는 한 시간 단위라 30분의 값이 없음'), ('E12-10', '안전점검 자료는 없음')):
    G[qid] = ('자료에 없는 것', (lambda w: lambda: NA(w))(why))


# 새 유형
@g('N1-1', '네 댐의 강우량, 2020년 8월 합계가 가장 큰 댐')
def _():
    r = {d: sum(vs(d, '강우량', *month(2020, 8))) for d in DAMS}
    return '%s (%s)' % (max(r, key=r.get), ', '.join('%s %s mm' % (d, n(v)) for d, v in r.items()))


@g('N1-2', '네 댐의 저수율, 2022-12-31 23:00의 값이 큰 순서')
def _():
    r = sorted(((val(d, '저수율', T(2022, 12, 31, 23)), d) for d in DAMS), reverse=True)
    return ' > '.join('%s %s %%' % (d, n(v)) for v, d in r)


@g('N1-3', '2023년 총방류량의 물의 양, 충주댐을 소양강댐으로 나눔')
def _():
    a, b = vol('충주댐', '총방류량', *year(2023)), vol('소양강댐', '총방류량', *year(2023))
    return '%s배 (충주댐 %s, 소양강댐 %s 백만㎥)' % (n(a / b, 2), n(a, 1), n(b, 1))


@g('N2-1', '충주댐, 2020년 8월, 유입량이 가장 큰 시각과 총방류량이 가장 큰 시각의 차이')
def _():
    a, ma = argmax(ser('충주댐', '유입량', *month(2020, 8))); b, mb = argmax(ser('충주댐', '총방류량', *month(2020, 8)))
    return '%s시간 (유입량 최대 %s, %s ㎥/s. 총방류량 최대 %s, %s ㎥/s%s)' % (n((b[0] - a[0]).total_seconds() / 3600), F(a[0]), n(ma), F(b[0]), n(mb), '' if len(b) == 1 else '. 같은 최댓값이 %d시각이라 첫 시각을 씀' % len(b))


@g('N2-2', '소양강댐, 2023-07-13~07-16, 강우량이 가장 큰 시각에서 유입량이 가장 큰 시각까지')
def _():
    a, ma = argmax(ser('소양강댐', '강우량', T(2023, 7, 13), T(2023, 7, 17))); b, mb = argmax(ser('소양강댐', '유입량', T(2023, 7, 13), T(2023, 7, 17)))
    return '%s시간 (강우량 최대 %s, %s mm. 유입량 최대 %s, %s ㎥/s)' % (n((b[0] - a[0]).total_seconds() / 3600), F(a[0]), n(ma), F(b[0]), n(mb))


g('N2-3', '횡성댐 유입량, 2022-08-09 하루, 200㎥/s 이상인 시각의 수')(lambda: '%d시간 (그날 최댓값 %s ㎥/s)' % (sum(v >= 200 for v in vs('횡성댐', '유입량', T(2022, 8, 9), T(2022, 8, 10))), n(max(vs('횡성댐', '유입량', T(2022, 8, 9), T(2022, 8, 10))))))


@g('N3-1', '충주댐 강우량, 2022년 합계를 2011~2021년 합계의 평균으로 나눔')
def _():
    a = sum(vs('충주댐', '강우량', *year(2022))); b = mean([sum(vs('충주댐', '강우량', *year(y))) for y in range(2011, 2022)])
    return '%s %% (2022년 %s mm, 2011~2021년 평균 %s mm)' % (n(a / b * 100, 1), n(a, 1), n(b, 1))


@g('N3-2', '소양강댐 저수율, 2015~2024년의 6월 1일 00:00 값이 가장 작은 해')
def _():
    r = {y: val('소양강댐', '저수율', T(y, 6, 1)) for y in range(2015, 2025)}; y = min(r, key=r.get)
    return '%d년 (%s %%)' % (y, n(r[y]))


g('N3-3', '횡성댐 유입량, 2018~2023년, 해마다 물의 양')(lambda: ', '.join('%d년 %s' % (y, n(vol('횡성댐', '유입량', *year(y)), 1)) for y in range(2018, 2024)) + ' (백만㎥)')
g('N4-1', '충주댐 수위, 2020년의 8,784시각 가운데 값이 빈 시각의 수')(lambda: '%d시간' % (8784 - len(vs('충주댐', '수위', *year(2020)))))


@g('N4-2', '광동댐 유입량, 값이 있는 첫 시각과 끝 시각')
def _():
    x = ser('광동댐', '유입량', T(2010), T(2027))
    return '%s ~ %s' % (F(x[0][0]), F(x[-1][0]))


@g('N4-3', '소양강댐 유입량, 2021년, 0보다 작은 값이 있는지 확인')
def _():
    x = [(t, v) for t, v in ser('소양강댐', '유입량', *year(2021)) if v < 0]
    return '%s (%d시각%s)' % (yn(x), len(x), '' if not x else ', 처음 %s %s ㎥/s' % (F(x[0][0]), n(x[0][1])))


@g('N5-1', '충주댐 총방류량, 2020년, 승인된 방류 기간 밖에서 앞 시각보다 500㎥/s 이상 늘어난 시각')
def _():
    s = ser('충주댐', '총방류량', *year(2020))
    x = [(t, v - p) for (pt, p), (t, v) in zip(s, s[1:]) if t - pt == H and v - p >= 500 and not inside('충주댐', t)]
    return '%s (%d시각%s)' % (yn(x), len(x), '' if not x else ': ' + ', '.join('%s +%s' % (F(t), n(d)) for t, d in x[:5]))


g('N5-2', '실제 방류가 시작된 시각의 기록이 있는지 확인')(lambda: NA('실제로 방류가 시작된 시각을 적은 기록이 없음. 운영행위의 시각은 승인의 방류시작시간(%s)을 옮긴 것이라 견줄 대상이 없음' % F(apr('소양강댐', '2020-08-05')['start'])))


@g('N5-3', '횡성댐, 2022년 홍수기, 수위가 제한수위 178.2를 넘는 시각이 있는 날 가운데 승인된 방류 기간에 들지 않는 날')
def _():
    over = sorted({t.date() for t, v in fl('횡성댐', 2022) if v > 178.2})
    out = [d for d in over if not any(inside('횡성댐', datetime(d.year, d.month, d.day) + i * H) for i in range(24))]
    if not over:
        return '아니오. 2022년 홍수기에 제한수위를 넘은 시각이 없음 (최고 %s EL.m)' % n(max(v for _, v in fl('횡성댐', 2022)))
    return '%s (넘은 날 %d일, 그중 승인 기간 밖 %d일%s)' % (yn(out), len(over), len(out), '' if not out else ': ' + ', '.join(str(d) for d in out[:5]))


# E08-10, E09-01은 자료를 본 뒤 날짜를 정한다 (main에서)
def late_specs():
    inc = [o for o in ops('횡성댐') if o['type'] == '증가방류']
    o = inc[-1]; nx = [x for x in ops('횡성댐') if x['time'] > o['time']]
    FIXQ['E08-10'] = ('횡성댐 %d년 %d월 %d일 증가방류 다음에 이어진 운영행위가 뭐였어?' % (o['time'].year, o['time'].month, o['time'].day), '횡성댐의 실제 증가방류 날짜로 바꿈')
    G['E08-10'] = ('횡성댐 운영행위를 시각 순서로 놓고 %s 증가방류의 바로 다음 것' % F(o['time']), lambda: '%s %s' % (F(nx[0]['time']), nx[0]['type']) if nx else '없음 (마지막 운영행위)')
    s = [o for o in ops('소양강댐') if o['type'] == '초기방류'][0]
    a = [a for a in APR if a['seq'] == s['seq']][0]
    FIXQ['E09-01'] = ('소양강댐 %d년 %d월 %d일 초기방류는 어느 날짜 승인에 따라 이뤄진 거야?' % (s['time'].year, s['time'].month, s['time'].day), '소양강댐의 실제 초기방류 날짜로 바꿈')
    G['E09-01'] = ('소양강댐 %s 초기방류에 이어진 승인의 승인일' % F(s['time']), lambda: Fd(a['day']))


# ---------------------------------------------------------------- LLM이 쓴 질문을 고치지 않고 그대로 쓴다 (2026-12-28 결정)
# 앞서 단위·기간·날짜를 자료에 맞게 고쳤던 29문항을 원래 문장으로 되돌리고, 그 문장대로 정답을 다시 정한다.
#  - 자료에 없는 날짜·대상을 가리키면 정답은 "없음"과 그 이유.
#  - 기간의 일부에만 자료가 없으면 그 사실을 적고, 자료가 있는 범위의 값을 함께 적는다.
#  - 단위만 다르면(톤, 초당 톤) 같은 값을 그 단위로도 적는다. 물 1㎥ = 1톤.
def overrides():
    G['E01-10'] = ('소양강댐 저수량, 2017-06-21 00:00의 값을 20억 톤(2,000백만㎥)과 견줌', lambda: '%s (%s 백만㎥ = %s억 톤)' % (yn(val('소양강댐', '저수량', T(2017, 6, 21)) > 2000), n(val('소양강댐', '저수량', T(2017, 6, 21))), n(val('소양강댐', '저수량', T(2017, 6, 21)) / 100, 2)))
    G['E02-02'] = ('횡성댐 총방류량, 2021년, 물의 양', lambda: '%s 백만㎥ (= %s만 톤)' % (n(vol('횡성댐', '총방류량', *year(2021))), n(vol('횡성댐', '총방류량', *year(2021)) * 100, 0)))

    def e0404():
        ys = {y: sum(vs('광동댐', '강우량', *year(y))) for y in range(2017, 2025)}; y = min(ys, key=ys.get)
        return '2015년과 2016년 5월까지는 광동댐 자료가 없어 물은 기간 전체로는 정할 수 없음. 자료가 한 해 전체로 있는 2017~2024년에서는 %d년 (%s mm)' % (y, n(ys[y]))
    G['E04-04'] = ('광동댐 강우량, 2015~2024년, 해마다 합계를 낸 뒤 가장 작은 해. 자료는 2016년 6월부터 있음', e0404)

    def e0408():
        x = sorted(ser('충주댐', '유입량', T(2010), T(2027)), key=lambda p: -p[1]); f = lambda xs: ', '.join('%s (%s ㎥/s)' % (F(t), n(v)) for t, v in xs)
        return '원자료 그대로: %s. 주의: 앞의 두 값은 겨울철 01시에 기록된 수십만 ㎥/s로 실제로 있기 어려운 크기라 원자료의 오류로 보임. 이 둘을 빼면: %s. 충주댐 자료는 2010년 8월부터 있음' % (f(x[:3]), f([p for p in x if p[1] < 100000][:3]))
    G['E04-08'] = ('충주댐 유입량, 2010년 이후 자료 끝까지, 값이 큰 순서로 세 시각', e0408)
    no13 = lambda: '없음. 승인일이 2013-07-15인 충주댐 방류 승인이 없음 (충주댐의 2013년 승인은 %d건)' % sum(1 for a in aprs('충주댐') if a['day'].year == 2013)
    G['E05-04'] = ('충주댐 승인 기록에서 승인일 2013-07-15인 것을 찾음', no13)
    G['E07-04'] = ('충주댐 승인 기록에서 승인일 2013-07-15인 것을 찾음', no13)

    def e0705():
        a = apr('소양강댐', '2017-08-24'); x, y = val('소양강댐', '수위', a['start']), val('소양강댐', '수위', a['end'])
        return '승인일이 2017-08-25인 소양강댐 승인은 없음. 방류 시작일이 8월 25일인 승인(승인일 2017-08-24)으로 보면 %s m (%s %s → %s %s EL.m)' % (('%+.4f' % (y - x)).rstrip('0').rstrip('.'), F(a['start']), n(x), F(a['end']), n(y))
    G['E07-05'] = ('소양강댐 승인 기록에서 승인일 2017-08-25인 것을 찾음. 없으면 방류 시작일이 그 날인 승인', e0705)

    def e0706():
        ts, m = argmax(ser('충주댐', '유입량', *year(2023))); t = ts[0]
        ps = [a for a in aprs('충주댐') if a['end'] and a['start'] <= t <= a['end']]
        return '%s (유입량 최대 %s, %s ㎥/s. %s)' % (yn(ps), F(t), n(m), ('그 시각은 승인된 방류 기간 %s ~ %s 안' % (F(min(a['start'] for a in ps)), F(max(a['end'] for a in ps)))) if ps else '그 시각을 포함하는 승인된 방류 기간이 없음')
    G['E07-06'] = ('충주댐 유입량이 2023년에 가장 컸던 시각이 승인된 방류 기간 안인지 확인', e0706)
    G['E08-07'] = ('충주댐 운영행위, 운영 시각이 2023-07-15인 것', lambda: oplist([o for o in ops('충주댐') if Fd(o['time']) == '2023-07-15']) + ' (그 날의 승인은 변경 승인이어서 이어진 운영행위가 없음)')
    G['E08-10'] = ('횡성댐 운영행위에서 2022-08-09의 증가방류를 찾음', lambda: '없음. 2022-08-09에 횡성댐 증가방류 기록이 없음 (횡성댐 증가방류: %s)' % ', '.join(Fd(o['time']) for o in ops('횡성댐') if o['type'] == '증가방류'))

    def e0901():
        o = [o for o in ops('소양강댐') if Fd(o['time']) == '2020-08-05']; a = [a for a in APR if a['seq'] == o[0]['seq']][0]
        return '2020-08-05의 소양강댐 운영행위는 "%s"이며 초기방류 기록은 없음. 그 운영행위는 승인일 %s 승인에 따른 것' % (o[0]['type'], Fd(a['day']))
    G['E09-01'] = ('소양강댐 운영행위에서 2020-08-05의 초기방류를 찾고, 이어진 승인의 승인일', e0901)
    G['E09-03'] = ('횡성댐 2022-08-09 승인에 이어진 운영행위를 찾음', lambda: '없음. 이 승인은 변경 승인이어서 이어진 운영행위가 없음. 승인 기록에는 승인 시각도 없고 날짜만 있음' if not op_of(apr('횡성댐', '2022-08-09')) else oplist(op_of(apr('횡성댐', '2022-08-09'))))
    G['E09-05'] = ('소양강댐 승인 기록에서 승인일 2017-08-25인 것과 방류종료 운영행위를 찾음', lambda: NA('승인일이 2017-08-25인 소양강댐 승인은 없음. 방류 시작일이 그 날인 승인(승인일 2017-08-24)에도 방류종료 운영행위 기록이 없음. 운영행위는 승인 비고에서 뽑은 것이라 실제 종료 시각을 알 수 없음'))
    G['E09-07'] = ('광동댐 승인 기록에서 승인일 2019-10-03인 것을 찾음', lambda: '없음. 승인일이 2019-10-03인 광동댐 승인이 없음 (가까운 승인: %s)' % ', '.join(Fd(a['day']) for a in aprs('광동댐') if abs((a['day'] - T(2019, 10, 3)).days) <= 3))
    G['E10-05'] = ('소양강댐 수위, 2010년 이후 홍수기마다 제한수위 190.3을 넘는 시각이 있는 해. 자료는 2011년 6월부터 있음',
                   lambda: (', '.join('%d년' % y for y in range(2011, 2027) if any(v > 190.3 for _, v in fl('소양강댐', y))) or '없음') + ' (소양강댐 자료는 2011년 6월부터 있어 2010년은 알 수 없음)')

    def e1008():
        r = {d: LIMIT[d] - mean([v for _, v in fl(d, 2022)]) for d in LIMIT}; d = min(r, key=lambda k: abs(r[k]))
        return '%s (%s). 광동댐은 제한수위가 정해져 있지 않아 견줄 수 없음' % (d, ', '.join('%s %s m 아래' % (k, n(v, 2)) for k, v in r.items()))
    G['E10-08'] = ('네 댐의 2022년 홍수기 평균 수위와 제한수위의 차이를 구해 가장 작은 댐', e1008)

    def e1009():
        x = vs('횡성댐', '수위', T(2023, 9, 20), T(2023, 9, 21))
        return '%s (2023-09-20 하루의 수위 %s ~ %s EL.m, 제한수위 178.2)' % (yn(max(x) > 178.2), n(min(x)), n(max(x)))
    G['E10-09'] = ('횡성댐 수위, 2023-09-20 하루의 값을 제한수위 178.2와 견줌', e1009)

    def n31():
        a = sum(vs('충주댐', '강우량', *year(2022))); b = mean([sum(vs('충주댐', '강우량', *year(y))) for y in range(2011, 2022)])
        return '2010년은 8월부터만 자료가 있어 2010~2021년 평균은 정할 수 없음. 2011~2021년 평균으로는 %s %% (2022년 %s mm, 평균 %s mm)' % (n(a / b * 100, 1), n(a, 1), n(b, 1))
    G['N3-1'] = ('충주댐 강우량, 2022년 합계를 2010~2021년 합계의 평균으로 나눔. 자료는 2010년 8월부터 있음', n31)
    G['N5-1'] = ('질문에 "급증"의 기준이 없음', lambda: '정할 수 없음. "급증"이 얼마 이상인지가 질문에 없어 답이 하나로 정해지지 않음')


def main():
    overrides()
    p = os.path.join(HERE, 'expand_run1_review.csv')
    rows = list(csv.reader(open(p, encoding='utf-8-sig')))
    out = []
    for r in rows[1:]:
        qid, tno, typ, q, fixed, verdict, note = r[:7]
        if verdict == '버림':
            continue
        cond, fn = G[qid]
        ans = fn()
        out.append({'번호': qid, '유형': typ, '질문': q, 'LLM이 쓴 원래 질문': '', '계산 조건': cond, '정답': ans,
                    '답할 수 있나': not ans.startswith('자료에 없음'), '고친 이유': ''})
    assert len(out) == len(G), (len(out), len(G))
    json.dump(out, open(os.path.join(HERE, 'gold_run1.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    w = csv.writer(open(os.path.join(HERE, 'gold_run1_review.csv'), 'w', newline='', encoding='utf-8-sig'))
    w.writerow(['번호', '유형', '질문', '계산 조건', '정답', '연구자 검토(맞음/고침)', '의견'])
    for o in out:
        w.writerow([o['번호'], o['유형'], o['질문'], o['계산 조건'], o['정답'], '', ''])
    print(len(out), '문항', sum(1 for o in out if not o['답할 수 있나']), '답 없음')
    return out


if __name__ == '__main__':
    for o in main():
        print(o['번호'], '|', o['질문'][:44], '|', o['정답'][:110])
