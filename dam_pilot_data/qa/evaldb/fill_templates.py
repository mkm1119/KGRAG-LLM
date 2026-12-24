#!/usr/bin/env python3
"""확장 ① 틀 채우기. 기초 질의(base_queries.json에서 남긴 것)의 대괄호 자리에 다른 값을 넣고 정답을 실행해 구한다. stdlib만 사용.

 - 넣는 값: 답이 나오는 값만. 승인·운영행위·기준·근거는 지식그래프(03_normalized/kgv4_*.csv)에 있는 값, 측정값은 자료가 있는 기간.
 - 고르는 방법: 난수 씨앗(SEED)을 고정하고 무작위로 고른다. 틀마다 PER개까지, 댐이 겹치지 않게. 기초 질의와 같은 값은 뺀다.
 - 정답: 지식그래프 부분은 이 파일이 CSV에서 구하고, 측정값은 eval/make_eval.py의 읽기 약속(시각 라벨, 하루의 범위)을 그대로 쓴다.
 - 점검: 기초 질의의 값을 넣었을 때 기초 질의에 적힌 정답이 다시 나오는지 본다(--check).
출력: filled.json, filled.csv
사용: python3 qa/evaldb/fill_templates.py [--check] [kgv4|kgv5] [--structured]
"""
import calendar, collections, csv, json, os, random, re, sys
from datetime import datetime, timedelta

H = os.path.dirname(os.path.abspath(__file__)); N = os.path.join(H, '..', '..', '03_normalized')
sys.path.insert(0, os.path.join(H, '..', 'eval'))
import make_eval as M                                                    # 측정값 읽기(D, val, series)와 표기(n4, UNIT)

SEED = 20261224; PER = 3
KG = next((a for a in sys.argv[1:] if a.startswith('kgv')), 'kgv4')   # 읽을 지식그래프의 판
ONLY_G = '--structured' in sys.argv                                    # 코드가 뽑은 틀 번호(G…)가 붙은 기초 질의만 쓴다
TAG = ('' if KG == 'kgv4' else '_' + KG) + ('_structured' if ONLY_G else '')
rd = lambda f: list(csv.DictReader(open(os.path.join(N, f), encoding='utf-8-sig')))
DAMS = ['충주댐', '소양강댐', '횡성댐', '광동댐']; CODE = M.CODE; NAME = {v: k for k, v in CODE.items()}
def J(w, pair):
    """낱말에 받침에 맞는 조사를 붙인다. pair는 '은는', '이가', '을를', '과와'."""
    return w + (pair[0] if (ord(w[-1]) - 0xAC00) % 28 else pair[1])


VARS = ['수위', '저수량', '강우량', '유입량', '총방류량', '저수율']; n4 = M.n4; U = M.UNIT

# ---------------------------------------------------------------- 지식그래프 읽기
P = collections.defaultdict(dict)
for r in rd(KG + '_properties.csv'):
    P[r['entity_id']][r['property']] = r['value']
REL = collections.defaultdict(list)
for r in rd(KG + '_relations.csv'):
    REL[(r['subject'], r['relation'])].append(r['object'])
CLS = {r['entity_id']: r['class'] for r in rd(KG + '_entities.csv')}
dam_of = lambda e, rel: NAME[REL[(e, rel)][0].split(':')[1]]
APR = sorted(({'id': e, 'dam': dam_of(e, 'concernsDam'), 'date': P[e]['approvalTime'], 'content': P[e]['approvalContent'],
               'ops': REL[(e, 'authorizes')]} for e, c in CLS.items() if c == 'Approval'), key=lambda a: (a['date'], int(a['id'].split(':')[1])))
OPR = sorted(({'id': e, 'dam': dam_of(e, 'performedOnDam'), 'time': P[e]['operationTime'].replace('T', ' '), 'type': P[e]['operationType']}
              for e, c in CLS.items() if c == 'Operation'), key=lambda o: o['time'])
OP = {o['id']: o for o in OPR}
CRI = {dam_of(e, 'appliesToDam'): (e, P[e]) for e, c in CLS.items() if c == 'Criterion'}
src = lambda e: P[REL[(e, 'supportedBy')][0]]
a_of = lambda dam: [a for a in APR if a['dam'] == dam]
o_of = lambda dam: [o for o in OPR if o['dam'] == dam]
op_line = lambda o: '%s %s' % (o['time'], o['type'])
FIRST = {d: M.FIRST[CODE[d]] for d in DAMS}; LAST = {d: M.LATEST[CODE[d]] for d in DAMS}

# ---------------------------------------------------------------- 측정값 계산
T = lambda s: datetime.strptime(s, '%Y-%m-%d %H:%M')
kd = lambda t: '%d-%02d-%02d %02d시' % (t.year, t.month, t.day, t.hour)


def when(xs, v):
    """값이 v인 시각을 말로. 이어진 시각이면 '부터 ~까지'."""
    ts = [t for t, x in xs if x == v]
    if len(ts) == 1:
        return '%d월 %d일 %d시' % (ts[0].month, ts[0].day, ts[0].hour)
    if all(b - a == timedelta(hours=1) for a, b in zip(ts, ts[1:])):
        return '%d월 %d일 %d시부터 %d월 %d일 %d시까지' % (ts[0].month, ts[0].day, ts[0].hour, ts[-1].month, ts[-1].day, ts[-1].hour)
    return '%d월 %d일 %d시를 비롯한 %d개 시각' % (ts[0].month, ts[0].day, ts[0].hour, len(ts))


def months(dam, y, m, k=1):
    """y년 m월부터 k달의 (시각, 값)을 변수별로 꺼내는 함수."""
    a = datetime(y, m, 1); y2, m2 = (y + (m + k - 1) // 12, (m + k - 1) % 12 + 1); b = datetime(y2, m2, 1)
    return (lambda var: M.series(dam, var, a, b)) if FIRST[dam] <= a and b - timedelta(hours=1) <= LAST[dam] else None


def rnd_hour(R, dam, vs, ok=lambda t: True):
    """자료 기간 안의 무작위 시각. 변수 값이 모두 있어야 한다."""
    span = int((LAST[dam] - FIRST[dam]).total_seconds() // 3600)
    for _ in range(2000):
        t = FIRST[dam] + timedelta(hours=R.randrange(span + 1))
        if all(M.val(dam, v, t) is not None for v in vs) and ok(t):
            return t


def rnd_ym(R, dam, k=1, whole_year=False):
    for _ in range(2000):
        y = R.randrange(FIRST[dam].year, LAST[dam].year + 1); m = 1 if whole_year else R.randrange(1, 13)
        if months(dam, y, m, 12 if whole_year else k):
            return y, m


start_of = lambda a: re.match(r'방류시작 (\d{4}-\d\d-\d\d \d\d:\d\d)', a['content']).group(1)

# ---------------------------------------------------------------- 틀: (CQ, 기초 번호) → 채울 값을 고르는 함수, 문장, 정답
# pick(R, dam)은 채울 값(사전)을 하나 돌려준다. 채울 수 없으면 None. dams는 이 틀에 넣을 수 있는 댐.
TPL = {}


def tpl(cq, no, dams, pick, text, ans, base):
    TPL[(cq, no)] = dict(dams=dams, pick=pick, text=text, ans=ans, base=base)


CD = [d for d in DAMS if d in CRI]                                       # 운영기준이 있는 댐
adate = lambda R, dam: R.choice(sorted({a['date'] for a in a_of(dam)}))
one = lambda dam, date: [a for a in a_of(dam) if a['date'] == date]

tpl('CQ5', 1, CD, lambda R, d: {'댐': d}, lambda s: '%s의 %s는 얼마야?' % (s['댐'], CRI[s['댐']][1]['criterionType']),
    lambda s: '%s %s' % (CRI[s['댐']][1]['criterionValue'], CRI[s['댐']][1]['unit']), {'댐': '충주댐'})
tpl('CQ5', 2, CD, lambda R, d: {'댐': d}, lambda s: '%s에 적용되는 운영기준은 뭐야?' % s['댐'],
    lambda s: '%s %s %s' % (CRI[s['댐']][1]['criterionType'], CRI[s['댐']][1]['criterionValue'], CRI[s['댐']][1]['unit']), {'댐': '소양강댐'})
tpl('CQ5', 11, None, None, lambda s: '댐별 %s를 모두 알려줘' % sorted({p['criterionType'] for _, p in CRI.values()})[0],
    lambda s: ', '.join(sorted((p['criterionValue'] for _, p in CRI.values()), key=float)) + ' EL.m', {})

tpl('CQ4', 3, DAMS, lambda R, d: {'댐': d}, lambda s: '%s의 방류 승인일을 모두 알려줘' % s['댐'],
    lambda s: (lambda ds: '%s부터 %s까지 %d개 날짜' % (ds[0], ds[-1], len(ds)) + (': ' + ', '.join(ds) if KG != 'kgv4' else ''))(sorted({a['date'] for a in a_of(s['댐'])})), {'댐': '광동댐'})
tpl('CQ4', 4, DAMS, lambda R, d: {'댐': d}, lambda s: '%s의 첫 방류 승인은 언제야?' % s['댐'], lambda s: a_of(s['댐'])[0]['date'], {'댐': '횡성댐'})
tpl('CQ4', 5, DAMS, lambda R, d: {'댐': d}, lambda s: '%s의 가장 최근 방류 승인은 언제야?' % s['댐'], lambda s: a_of(s['댐'])[-1]['date'], {'댐': '횡성댐'})
tpl('CQ4', 6, DAMS, lambda R, d: {'댐': d, '날짜': adate(R, d)}, lambda s: '%s의 %s 방류 승인을 알려줘' % (s['댐'], s['날짜']),
    lambda s: (lambda xs: '그날의 승인 %d건: ' % len(xs) + ' / '.join(a['content'] for a in xs))(one(s['댐'], s['날짜'])), {'댐': '횡성댐', '날짜': '2017-08-24'})
tpl('CQ4', 7, DAMS, lambda R, d: {'댐': d, '날짜': adate(R, d)}, lambda s: '%s의 %s 방류 승인 내용은 뭐야?' % (s['댐'], s['날짜']),
    lambda s: ' / '.join(a['content'] for a in one(s['댐'], s['날짜'])), {'댐': '충주댐', '날짜': '2020-08-02'})
tpl('CQ4', 8, DAMS, lambda R, d: {'댐': d, '날짜': adate(R, d)}, lambda s: '%s의 %s 이후 방류 승인을 알려줘' % (s['댐'], s['날짜']),
    lambda s: (lambda xs: '%d건: ' % len(xs) + ', '.join(a['date'] for a in xs))([a for a in a_of(s['댐']) if a['date'] >= s['날짜']]), {'댐': '횡성댐', '날짜': '2017-08-24'})
tpl('CQ4', 9, None, lambda R, d: {'날짜': R.choice(sorted({a['date'] for a in APR}))}, lambda s: '%s에 승인된 방류는 뭐가 있어?' % s['날짜'],
    lambda s: ', '.join('%s %d건' % kv for kv in collections.Counter(a['dam'] for a in APR if a['date'] == s['날짜']).items()), {'날짜': '2012-08-24'})

tpl('CQ3', 1, DAMS, lambda R, d: {'댐': d}, lambda s: '%s의 운영행위(방류 조작)를 모두 알려줘' % s['댐'],
    lambda s: (lambda xs: '%d건: ' % len(xs) + ', '.join(map(op_line, xs)))(o_of(s['댐'])), {'댐': '충주댐'})
tpl('CQ3', 3, DAMS, lambda R, d: {'댐': d}, lambda s: '%s의 가장 최근 운영행위는 언제야?' % s['댐'],
    lambda s: (lambda o: '%s (%s)' % (o['time'], o['type']))(o_of(s['댐'])[-1]), {'댐': '횡성댐'})
tpl('CQ3', 4, DAMS, lambda R, d: (lambda dt: {'댐': d, '날짜': dt} if [o for o in o_of(d) if o['time'] >= dt] else None)(adate(R, d)),
    lambda s: '%s의 %s 이후 운영행위를 알려줘' % (s['댐'], s['날짜']),
    lambda s: (lambda xs: '%d건: ' % len(xs) + ', '.join(map(op_line, xs)))([o for o in o_of(s['댐']) if o['time'] >= s['날짜']]), {'댐': '횡성댐', '날짜': '2017-08-24'})
tpl('CQ3', 7, None, lambda R, d: {'시각': R.choice(OPR)['time']}, lambda s: '%s에 있었던 운영행위는 뭐야?' % s['시각'],
    lambda s: ', '.join('%s %s' % (o['dam'], o['type']) for o in OPR if o['time'] == s['시각']), {'시각': '2012-08-24 15:00'})
tpl('CQ3', 8, DAMS, lambda R, d: (lambda dt: {'댐': d, '날짜': dt} if any(a['ops'] for a in one(d, dt)) else None)(adate(R, d)),
    lambda s: '%s의 %s 방류 승인으로 허가된 운영행위는 뭐야?' % (s['댐'], s['날짜']),
    lambda s: ', '.join(op_line(OP[o]) for a in one(s['댐'], s['날짜']) for o in a['ops']), {'댐': '충주댐', '날짜': '2012-08-24'})
tpl('CQ3', 11, DAMS, lambda R, d: {'댐': d, '종류': R.choice(sorted({o['type'] for o in o_of(d)}))}, lambda s: '%s에서 %s 몇 번 있었어?' % (s['댐'], J(s['종류'], '은는')),
    lambda s: '%d번' % sum(o['type'] == s['종류'] for o in o_of(s['댐'])), {'댐': '광동댐', '종류': '증가방류'})

tpl('CQ6', 1, CD, lambda R, d: {'댐': d}, lambda s: '%s %s의 근거 문서는 뭐야?' % (s['댐'], CRI[s['댐']][1]['criterionType']),
    lambda s: (lambda p: '%s %s' % (p['sourceTitle'], p['sourceLocator']))(src(CRI[s['댐']][0])), {'댐': '충주댐'})
tpl('CQ6', 3, DAMS, lambda R, d: {'댐': d, '변수': R.choice(VARS)}, lambda s: '%s %s 측정값의 출처는 어디야?' % (s['댐'], s['변수']),
    lambda s: src('HMS:%s:%s' % (CODE[s['댐']], s['변수']))['sourceTitle'], {'댐': '충주댐', '변수': '수위'})
tpl('CQ6', 4, DAMS, lambda R, d: {'댐': d}, lambda s: '%s 측정 자료의 출처는 어디야?' % s['댐'],
    lambda s: '%s (%s)' % (src('HMS:%s:수위' % CODE[s['댐']])['sourceTitle'], s['댐']), {'댐': '횡성댐'})

LEVELISH = ['수위', '저수량', '유입량', '총방류량', '저수율']                       # 평균·최대·최소를 묻는 변수(강우량은 합계로 묻는다)
tpl('CQ2', 1, DAMS, lambda R, d: (lambda v: {'댐': d, '변수': v, '시각': kd(rnd_hour(R, d, [v]))})(R.choice(VARS)),
    lambda s: '%s %s %s 얼마였어?' % (s['댐'], s['시각'], J(s['변수'], '은는')),
    lambda s: '%s %s' % (n4(M.val(s['댐'], s['변수'], T(s['시각'].replace('시', ':00')))), U[s['변수']]), {'댐': '충주댐', '변수': '수위', '시각': '2025-05-24 19시'})
tpl('CQ2', 2, DAMS, lambda R, d: (lambda vs: {'댐': d, '변수1': vs[0], '변수2': vs[1], '시각': kd(rnd_hour(R, d, vs))})(sorted(R.sample(VARS, 2), key=VARS.index)),
    lambda s: '%s %s의 %s %s 알려줘' % (s['댐'], s['시각'], J(s['변수1'], '과와'), J(s['변수2'], '을를')),
    lambda s: ', '.join('%s %s' % (n4(M.val(s['댐'], v, T(s['시각'].replace('시', ':00')))), U[v]) for v in (s['변수1'], s['변수2'])),
    {'댐': '소양강댐', '변수1': '수위', '변수2': '저수율', '시각': '2013-11-15 07시'})
ym = lambda s: months(s['댐'], s['년'], s.get('월', 1), s.get('달수', 1))
tpl('CQ2', 3, DAMS, lambda R, d: (lambda p: {'댐': d, '변수': R.choice(LEVELISH), '년': p[0], '월': p[1]})(rnd_ym(R, d)),
    lambda s: '%s %d년 %d월 평균 %s?' % (s['댐'], s['년'], s['월'], J(s['변수'], '은는')),
    lambda s: (lambda xs: '%s %s' % (n4(round(sum(v for _, v in xs) / len(xs), 4)), U[s['변수']]))(ym(s)(s['변수'])), {'댐': '충주댐', '변수': '수위', '년': 2025, '월': 5})
tpl('CQ2', 4, DAMS, lambda R, d: (lambda p: {'댐': d, '년': p[0], '월': p[1]})(rnd_ym(R, d)),
    lambda s: '%s에 %d년 %d월 한 달 동안 비가 얼마나 왔어?' % (s['댐'], s['년'], s['월']),
    lambda s: '%s mm' % n4(round(sum(v for _, v in ym(s)('강우량')), 4)), {'댐': '충주댐', '년': 2012, '월': 8})


def ext(s, f):
    xs = ym(s)(s['변수']); v = f(x for _, x in xs)
    return '%s %s (%s)' % (n4(v), U[s['변수']], when(xs, v))


q3 = lambda R, d: (lambda p: {'댐': d, '변수': R.choice(LEVELISH), '년': p[0], '월': p[1], '달수': 3})(rnd_ym(R, d, 3))
rng = lambda s: '%d년 %d~%d월' % (s['년'], s['월'], s['월'] + 2) if s['월'] <= 10 else '%d년 %d월~%d년 %d월' % (s['년'], s['월'], s['년'] + 1, (s['월'] + 1) % 12 + 1)
tpl('CQ2', 5, DAMS, q3, lambda s: '%s의 %s 최대 %s?' % (s['댐'], rng(s), J(s['변수'], '은는')), lambda s: ext(s, max),
    {'댐': '소양강댐', '변수': '총방류량', '년': 2021, '월': 10, '달수': 3})
tpl('CQ2', 6, DAMS, q3, lambda s: '%s %s 중 %s 가장 적었던 때는?' % (s['댐'], rng(s), J(s['변수'], '이가')), lambda s: ext(s, min),
    {'댐': '횡성댐', '변수': '저수량', '년': 2022, '월': 6, '달수': 3})


def day_diff(s):
    a = datetime.strptime(s['날짜'], '%Y-%m-%d'); x = M.val(s['댐'], s['변수'], a); y = M.val(s['댐'], s['변수'], a + timedelta(hours=23))
    return None if x is None or y is None else round(y - x, 4)


def pick_diff(R, d):
    v = R.choice(['수위', '저수량', '저수율']); t = rnd_hour(R, d, [v])
    s = {'댐': d, '변수': v, '날짜': t.strftime('%Y-%m-%d')}
    return s if day_diff(s) is not None else None


tpl('CQ2', 7, DAMS, pick_diff, lambda s: '%s %s %s 0시부터 23시까지 얼마나 변했어?' % (s['댐'], J(s['변수'], '은는'), s['날짜']),
    lambda s: (lambda v: ('+' if v > 0 else '') + n4(v) + ' ' + {'수위': 'm', '저수량': 'MCM', '저수율': '퍼센트포인트'}[s['변수']])(day_diff(s)),
    {'댐': '충주댐', '변수': '수위', '날짜': '2024-09-20'})


def daily(s, var, f):
    g = collections.defaultdict(list)
    for t, v in ym({**s, '월': 1, '달수': 12})(var):
        g[t.strftime(f)].append(v)
    return g


tpl('CQ2', 8, DAMS, lambda R, d: {'댐': d, '년': rnd_ym(R, d, whole_year=True)[0], '기준': R.choice([10, 30, 50])},
    lambda s: '%s에서 %d년에 하루 강우량이 %d mm 이상이었던 날은 며칠이야?' % (s['댐'], s['년'], s['기준']),
    lambda s: '%d일' % sum(sum(vs) >= s['기준'] for vs in daily(s, '강우량', '%m-%d').values()), {'댐': '충주댐', '년': 2022, '기준': 10})
tpl('CQ2', 9, DAMS, lambda R, d: {'댐': d, '변수': R.choice(LEVELISH), '년': rnd_ym(R, d, whole_year=True)[0]},
    lambda s: '%s %d년 중 월평균 %s 가장 높았던 달은?' % (s['댐'], s['년'], J(s['변수'], '이가')),
    lambda s: (lambda g: '%d월' % int(max(g, key=lambda k: sum(g[k]) / len(g[k]))))(daily(s, s['변수'], '%m')), {'댐': '횡성댐', '변수': '수위', '년': 2022})


def at_start(s):
    xs = one(s['댐'], s['날짜'])
    if len(xs) != 1:                                                     # 같은 날 승인이 둘 이상이면 어느 승인인지 가릴 수 없어 뺀다
        return None
    t = T(start_of(xs[0]))
    if t.minute or any(M.val(s['댐'], v, t) is None for v in ('수위', '유입량')):
        return None
    return '%s EL.m, %s CMS (방류 시작 %s)' % (n4(M.val(s['댐'], '수위', t)), n4(M.val(s['댐'], '유입량', t)), start_of(xs[0]))


tpl('CQ2', 10, DAMS, lambda R, d: (lambda s: s if at_start(s) else None)({'댐': d, '날짜': adate(R, d)}),
    lambda s: '%s의 %s 승인된 방류의 시작 시각에 수위와 유입량은?' % (s['댐'], s['날짜']), at_start, {'댐': '충주댐', '날짜': '2012-08-24'})
over = lambda d, t: M.val(d, '수위', t) > float(CRI[d][1]['criterionValue'])
tpl('CQ2', 11, CD, lambda R, d: (lambda t: {'댐': d, '시각': kd(t)} if t else None)(rnd_hour(R, d, ['수위'], lambda t: over(d, t))),   # '얼마나 높았어'라고 물으므로 제한수위보다 높았던 시각에서만 고른다
    lambda s: '%s %s 수위는 홍수기 제한수위보다 얼마나 높았어?' % (s['댐'], s['시각']),
    lambda s: '%s m' % n4(round(M.val(s['댐'], '수위', T(s['시각'].replace('시', ':00'))) - float(CRI[s['댐']][1]['criterionValue']), 4)), {'댐': '소양강댐', '시각': '2020-08-06 16시'})

NOW = '실행 시점의 가장 최근 값(미리 정할 수 없음)'
tpl('CQ1', 12, DAMS, lambda R, d: {'댐': d, '변수': R.choice(VARS)}, lambda s: '%s의 현재 %s 얼마야?' % (s['댐'], J(s['변수'], '은는')), lambda s: NOW, {'댐': '충주댐', '변수': '수위'})
tpl('CQ1', 13, DAMS, lambda R, d: {'댐': d}, lambda s: '%s의 지금 수문 상태를 알려줘' % s['댐'], lambda s: NOW, {'댐': '횡성댐'})


# ---------------------------------------------------------------- 실행
def main():
    base = json.load(open(os.path.join(H, 'base_queries.json'), encoding='utf-8'))
    kept = [(cq, x) for cq, v in base.items() if cq != '설명' for x in v['문항'] if x['판단'] == '남김' and (x['구조'].startswith('G') or not ONLY_G)]
    if '--check' in sys.argv:                                            # 기초 질의의 값을 넣어 적힌 정답과 견준다(눈으로 확인)
        for cq, x in kept:
            t = TPL[(cq, x['번호'])]
            print('%s-%d\n  적힌 정답: %s\n  다시 구함: %s' % (cq, x['번호'], x['정답'], t['ans'](t['base'])[:160]))
        return
    out = []; short = []
    for cq, x in kept:
        t = TPL[(cq, x['번호'])]; R = random.Random('%d-%s-%d' % (SEED, cq, x['번호'])); bid = '%s-%02d' % (cq, x['번호'])
        out.append({'번호': 'B-' + bid, '종류': '기초', 'CQ': cq, '기초 질의': bid, '질문': x['질문'].replace('[', '').replace(']', ''), '정답': x['정답'] if KG == 'kgv4' else t['ans'](t['base']), '채운 값': t['base']})   # 다른 판에서는 기초 질의의 정답도 다시 구한다
        got = []; seen = [t['base']]
        if t['pick']:
            dams = (t['dams'] or [None])[:]; R.shuffle(dams)
            order = dams if t['dams'] else [None] * PER                  # 댐 자리가 없는 틀은 값만 세 번 고른다
            for d in order:
                for _ in range(200):
                    s = t['pick'](R, d)
                    if s and s not in seen and t['ans'](s):
                        seen.append(s); got.append(s); break
                if len(got) == PER:
                    break
        for i, s in enumerate(got, 1):
            out.append({'번호': 'F-%s-%d' % (bid, i), '종류': '채움', 'CQ': cq, '기초 질의': bid, '질문': t['text'](s), '정답': t['ans'](s), '채운 값': s})
        if len(got) < PER:
            short.append('%s: %d개' % (bid, len(got)))
    json.dump({'설명': '틀 채우기의 결과. fill_templates.py가 만든다. 지식그래프 %s, 씨앗 %d, 틀마다 %d개까지.' % (KG, SEED, PER), '문항': out},
              open(os.path.join(H, 'filled%s.json' % TAG), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    with open(os.path.join(H, 'filled%s.csv' % TAG), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['번호', '종류', 'CQ', '기초 질의', '질문', '정답'])
        w.writerows([o['번호'], o['종류'], o['CQ'], o['기초 질의'], o['질문'], o['정답']] for o in out)
    n = collections.Counter((o['CQ'], o['종류']) for o in out)
    for cq in ('CQ1', 'CQ2', 'CQ3', 'CQ4', 'CQ5', 'CQ6'):
        print('%s: 기초 %d, 채움 %d' % (cq, n[(cq, '기초')], n[(cq, '채움')]))
    print('모두 %d개 (기초 %d, 채움 %d)' % (len(out), sum(o['종류'] == '기초' for o in out), sum(o['종류'] == '채움' for o in out)))
    print('%d개를 못 채운 틀: %s' % (PER, '; '.join(short) or '없음'))


if __name__ == '__main__':
    main()
