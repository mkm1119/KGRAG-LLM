#!/usr/bin/env python3
"""답변 가능 여부 점검(교수님 구조의 07). 질문마다 지식그래프에서 답을 뽑아 원자료의 정답(gold_run1.json)과 견준다.

 - 지식그래프의 개체·속성·관계만 쓴다. 원자료, 측정값 파일, 조문 본문은 읽지 않는다.
 - 판정
     지식그래프로 답함            개체·속성·관계만으로 답이 나오고 정답과 같음
     글을 풀어야 답함             답이 속성의 글(승인 내용) 안에 뭉쳐 있어 글을 풀어야 나옴
     지식그래프의 본문을 읽어 답함  조문 본문이 지식그래프의 속성으로 있고, 정답에 인용된 문장이 그 안에 있음(글을 읽어야 답이 됨)
     밖의 자료가 있어야 함        측정값 파일이나 조문 본문이 있어야 답이 나옴. 지식그래프는 찾아갈 곳만 알려 줌
     답 못 함                     지식그래프에도 밖의 자료에도 답이 없음
     범위 밖                      유형 12. 답이 없는 것이 맞음
     틀림                         지식그래프에서 뽑은 답이 정답과 다름
사용: python3 kg_check.py [kgv5|kgv6]   출력: kg_check_<kg>.csv
"""
import csv, json, os, re, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
N = os.path.join(HERE, '..', '..', '..', '03_normalized')
KG = sys.argv[1] if len(sys.argv) > 1 else 'kgv5'
rd = lambda f: list(csv.DictReader(open(os.path.join(N, '%s_%s.csv' % (KG, f)), encoding='utf-8-sig')))
CLS = {r['entity_id']: r['class'] for r in rd('entities')}
PROP = collections.defaultdict(dict)
for r in rd('properties'):
    PROP[r['entity_id']].setdefault(r['property'], r['value'])
REL = collections.defaultdict(list); INV = collections.defaultdict(list)
for r in rd('relations'):
    REL[(r['subject'], r['relation'])].append(r['object']); INV[(r['object'], r['relation'])].append(r['subject'])
DAM = {PROP[e]['damName']: e for e in CLS if CLS[e] == 'Dam'}
DAMS = ['충주댐', '소양강댐', '횡성댐', '광동댐']
HASP = lambda p: any(p in v for v in PROP.values())          # 이 속성이 지식그래프에 있는가
HASR = lambda r: any(k[1] == r and v for k, v in list(REL.items()))

aprs = lambda dam: sorted(INV[(DAM[dam], 'concernsDam')], key=lambda a: PROP[a]['approvalTime'])
ops = lambda dam: sorted(INV[(DAM[dam], 'performedOnDam')], key=lambda o: PROP[o]['operationTime'])
cris = lambda dam: INV[(DAM[dam], 'appliesToDam')]
ot = lambda o: PROP[o]['operationTime'].replace('T', ' ')
oplist = lambda xs: ', '.join('%s %s' % (ot(o), PROP[o]['operationType']) for o in xs) or '없음'
apr = lambda dam, d: [a for a in aprs(dam) if PROP[a]['approvalTime'] == d][0]


def content(a):
    """승인 내용의 글을 푼다. v6에서 속성이 나뉘어 있으면 그것을 쓴다."""
    p = PROP[a]
    if 'approvedDischarge' in p or 'dischargeStart' in p:
        return {'start': p.get('dischargeStart', '').replace('T', ' '), 'end': p.get('dischargeEnd', '').replace('T', ' '), 'amount': p.get('approvedDischarge', ''), 'note': p.get('approvalNote', '')}, False
    s = p['approvalContent']
    g = lambda pat: (re.search(pat, s) or [None, ''])[1]
    return {'start': g(r'방류시작 ([\d\- :]+)'), 'end': g(r'방류종료 ([\d\- :]+)'), 'amount': g(r'접수방류량 ([\d.]+)'), 'note': g(r'비고: (.*)$')}, True


def lim(dam):
    x = [c for c in cris(dam) if PROP[c].get('criterionType') == '홍수기 제한수위' and 'criterionValue' in PROP[c]]
    return PROP[x[0]]['criterionValue'] if x else None


def src(e):
    return [(PROP[s].get('sourceTitle', ''), PROP[s].get('sourceLocator', '')) for s in REL[(e, 'supportedBy')]]


A, A2, B, C, X = '지식그래프로 답함', '글을 풀어야 답함', '밖의 자료가 있어야 함', '답 못 함', '범위 밖'
A3 = '지식그래프의 본문을 읽어 답함'
Q = {}


def q(qid, need=()):
    def deco(fn):
        Q[qid] = (fn, need)
    return deco


# ---- 유형 5
q('E05-01')(lambda: (A, max(PROP[a]['approvalTime'] for a in aprs('소양강댐'))))
q('E05-06')(lambda: (A, '%d년' % int(collections.Counter(PROP[a]['approvalTime'][:4] for a in aprs('광동댐')).most_common(1)[0][0])))
q('E05-08')(lambda: (A, max(DAMS, key=lambda d: sum(1 for a in aprs(d) if PROP[a]['approvalTime'][:4] == '2020'))))
q('E05-09')(lambda: (A, ', '.join(PROP[a]['approvalTime'] for a in aprs('소양강댐') if PROP[a]['approvalTime'][:7] == '2017-08')))


def c_(fn):
    def f():
        ans, parsed = fn()
        return (A2 if parsed else A, ans)
    return f


def _5_02():
    c, p = content(apr('충주댐', '2020-08-02')); return '%g' % float(c['amount']), p
def _5_03():
    c, p = content(apr('횡성댐', '2022-08-09')); return '%s ~ %s' % (c['start'].strip(), c['end'].strip()), p
def _5_04():
    c, p = content(apr('충주댐', '2022-08-07')); return c['note'].strip(), p
def _5_05():
    xs = [(float(content(a)[0]['amount']), PROP[a]['approvalTime']) for a in aprs('소양강댐')]; m = max(xs)[0]
    return ', '.join(d for v, d in xs if v == m), content(aprs('소양강댐')[0])[1]
def _5_07():
    from datetime import datetime as D
    f = lambda s: D.strptime(s.strip(), '%Y-%m-%d %H:%M')
    xs = [(content(a)[0], a) for a in aprs('충주댐') if PROP[a]['approvalTime'][:7] == '2020-08']
    xs = [(f(c['end']) - f(c['start']), a) for c, a in xs if c['end'].strip()]
    return ('%.2f' % (max(xs)[0].total_seconds() / 86400)).rstrip('0').rstrip('.') + '일', content(aprs('충주댐')[0])[1]
def _5_10():
    return '%d건' % sum(1 for a in aprs('횡성댐') if content(a)[0]['amount'] and float(content(a)[0]['amount']) >= 500), content(aprs('횡성댐')[0])[1]
for k, f in (('E05-02', _5_02), ('E05-03', _5_03), ('E05-04', _5_04), ('E05-05', _5_05), ('E05-07', _5_07), ('E05-10', _5_10)):
    Q[k] = (c_(f), ())

# ---- 유형 6
q('E06-01')(lambda: (A, lim('충주댐')))
q('E06-07')(lambda: (A, ', '.join(sorted(PROP[c]['criterionType'] for c in cris('횡성댐')))))
q('E06-08')(lambda: (A, max(('충주댐', '소양강댐'), key=lambda d: float(lim(d)))))
q('E06-10')(lambda: (A, '없음' if lim('광동댐') is None else lim('광동댐')))


def law(qid, ctype, token):
    """조문 본문이 필요한 질문. 지식그래프에 본문 속성(articleText)이 있으면 그것으로 답한다."""
    def f():
        c = [c for c in CLS if CLS[c] == 'Criterion' and PROP[c].get('criterionType') == ctype]
        s = [s for x in c for s in REL[(x, 'supportedBy')]]
        t = ' '.join(PROP[x].get('articleText', '') for x in s)
        if token in t:
            return (A3, token)
        return (B, '조문 본문. 지식그래프는 근거 위치(%s)만 알려 줌' % ', '.join(PROP[x].get('sourceLocator', '') for x in s))
    Q[qid] = (f, ())


law('E06-02', '홍수기 기간', '6월 21일부터 9월 20일까지'); law('E06-03', '홍수기 운영', '홍수기 제한수위를 준수하여야'); law('E06-04', '갈수기 운영', '필요한 조치를 지시할 수 있다')
law('E06-05', '비상방류', '긴급한 사유가 발생하여'); law('E06-06', '연계운영 모니터링', '상시 모니터링'); law('E06-09', '홍수기 운영', '사전 승인을 받아야'); law('E11-09', '운영실적 평가', '① 홍수통제소장은')

# ---- 유형 8
q('E08-01')(lambda: (A, max(ot(o) for o in ops('소양강댐') if PROP[o]['operationType'] == '초기방류')))
q('E08-02')(lambda: (A, oplist([o for o in ops('충주댐') if ot(o)[:7] == '2020-08'])))
q('E08-03')(lambda: (A, min(ot(o) for o in ops('횡성댐') if PROP[o]['operationType'] == '탄력적 방류')))
q('E08-04')(lambda: (A, collections.Counter(PROP[o]['operationType'] for o in ops('충주댐')).most_common(1)[0][0] + ' ('))
q('E08-06')(lambda: (A, '%d번' % sum(1 for o in ops('광동댐') if PROP[o]['operationType'] == '감소방류' and ot(o)[:4] == '2022')))
q('E08-07')(lambda: (A, oplist([o for o in ops('충주댐') if ot(o)[:10] == '2023-07-11'])))
q('E08-08')(lambda: (A, max(DAMS, key=lambda d: sum(1 for o in ops(d) if PROP[o]['operationType'] == '증가방류')) + ' ('))
q('E08-09')(lambda: (A, ', '.join(d for d, n in collections.Counter(ot(o)[:10] for o in ops('소양강댐')).items() if n > 1) or '없음'))


@q('E08-10')
def _():
    x = ops('횡성댐'); i = max(i for i, o in enumerate(x) if PROP[o]['operationType'] == '증가방류')
    return (A, '%s %s' % (ot(x[i + 1]), PROP[x[i + 1]]['operationType']))


def end_op(dam, a=None):
    xs = [o for o in (REL[(a, 'authorizes')] if a else ops(dam)) if PROP[o]['operationType'] == '방류종료']
    return xs


q('E08-05')(lambda: (C, '소양강댐에 방류종료 운영행위가 없음') if not end_op('소양강댐') else (A, '방류종료 %s' % ', '.join(ot(o) for o in end_op('소양강댐'))))

# ---- 유형 9
auth = lambda a: sorted(REL[(a, 'authorizes')], key=lambda o: PROP[o]['operationTime'])
q('E09-01')(lambda: (A, PROP[[a for o in ops('소양강댐') if PROP[o]['operationType'] == '초기방류' for a in INV[(o, 'authorizes')]][0]]['approvalTime']))
q('E09-02')(lambda: (A, '%d번' % len(auth(apr('충주댐', '2020-08-02')))))
q('E09-03')(lambda: (C, '승인 시각이 원자료에도 없음. 날짜로는 답함: 승인일 %s, 운영 %s' % (PROP[apr('횡성댐', '2022-08-29')]['approvalTime'], ot(auth(apr('횡성댐', '2022-08-29'))[0]))))
q('E09-04')(lambda: (A, '%d건: %s' % (len([a for a in aprs('충주댐') if not auth(a)]), ', '.join(PROP[a]['approvalTime'] for a in aprs('충주댐') if not auth(a)))))
q('E09-05')(lambda: (C, '이 승인에 이어진 방류종료 운영행위가 없음') if not end_op(None, apr('소양강댐', '2017-08-24')) else (C, '승인된 종료 시각(%s)은 있으나 실제 종료 시각은 없음' % ot(end_op(None, apr('소양강댐', '2017-08-24'))[0])))
q('E09-06')(lambda: (A, '%d건' % sum(1 for a in aprs('충주댐') if PROP[a]['approvalTime'][:4] == '2020' and any(PROP[o]['operationType'] == '증가방류' for o in auth(a)))))
q('E09-07')(lambda: (A, oplist(auth(apr('광동댐', '2019-10-02')))))
q('E09-08')(lambda: (A, PROP[max(aprs('충주댐'), key=lambda a: len(auth(a)))]['approvalTime']))
q('E09-09')(lambda: (A, yn_all([bool(INV[(o, 'authorizes')]) for o in ops('소양강댐') if PROP[o]['operationType'] == '탄력적 방류'])))
yn_all = lambda xs: '예 (%d건 모두)' % len(xs) if all(xs) else '아니오'


@q('E09-10')
def _():
    a = apr('횡성댐', '2022-08-09'); o = auth(a)
    chain = [a]
    while not o and REL[(chain[-1], 'revises')]:
        chain.append(REL[(chain[-1], 'revises')][0]); o = auth(chain[-1])
    if any(PROP[x]['operationType'] == '감소방류' for x in o):
        return (A, oplist(o))
    return (C, '이 승인에 이어진 감소방류가 없음' + ('. 변경 승인이 원래 승인과 이어지지 않아 운영행위도 없음' if not o else '. 변경 승인을 따라가 찾은 원래 승인(%s)의 운영행위: %s' % (PROP[chain[-1]]['approvalTime'], oplist(o))))


# ---- 유형 11
q('E11-01')(lambda: (A, ' '.join(src([c for c in CLS if PROP[c].get('criterionType') == '비상방류'][0])[0])))
q('E11-04')(lambda: (A, src([h for h in REL[(DAM['소양강댐'], 'hasHydrometeorologicalState')] if PROP[h]['variableType'] == '수위'][0])[0][0]))   # 출처의 제목으로 견줌
q('E11-07')(lambda: (A, '예' if src([c for c in CLS if PROP[c].get('criterionType') == '갈수기 운영'][0])[0][0] == src([c for c in CLS if PROP[c].get('criterionType') == '홍수기 운영'][0])[0][0] else '아니오'))

# ---- 측정값이 있어야 하는 유형
VAR = ['수위', '저수량', '강우량', '유입량', '총방류량', '저수율']


def meas(extra=''):
    def f():
        ok = all(len(REL[(DAM[d], 'hasHydrometeorologicalState')]) == 6 for d in DAMS)
        if HASP('observedValue'):
            return (A, '관측값이 지식그래프에 있음')
        if HASP('observationStore'):
            return (B if ok else C, '측정값 파일' + extra + '. 지식그래프가 값이 있는 파일·열·단위·기간과 시각 읽는 법까지 알려 줌')
        return (B if ok else C, '측정값 파일' + extra + '. 지식그래프는 댐 → 측정 변수 → 관측소 코드까지만 알려 줌')
    return f


for k in ['E01-%02d' % i for i in range(1, 11)] + ['E02-%02d' % i for i in range(1, 11)] + ['E03-%02d' % i for i in range(1, 11)] + ['E04-%02d' % i for i in range(1, 11)] + \
        ['N1-1', 'N1-2', 'N1-3', 'N2-1', 'N2-2', 'N2-3', 'N3-1', 'N3-2', 'N3-3', 'N4-1', 'N4-2', 'N4-3']:
    Q[k] = (meas(), ())
for k in ['E07-%02d' % i for i in range(1, 11)] + ['N5-1']:
    Q[k] = (meas(' + 승인 내용(방류 기간)'), ())
for k in ['E10-%02d' % i for i in range(1, 11)] + ['N5-3']:
    Q[k] = (meas(' + 홍수기 날짜(조문 본문) + 제한수위(지식그래프)'), ())
q('N5-2')(lambda: (C, '실제 방류 시작 시각의 기록이 없음'))
for i in range(1, 11):
    Q['E12-%02d' % i] = (lambda: (X, '답이 없는 것이 맞음'), ())

# 정답과 견줄 때 쓰는 낱말(정답 문자열에 들어 있어야 하는 것). 없으면 지식그래프의 답 전체.
norm = lambda s: re.sub(r'[\s,]', '', s)


MEAS = [k for k, (fn, _) in Q.items() if fn.__qualname__.startswith('meas.')]
_ptr = []


def pointer_ok():
    """지식그래프가 가리키는 곳(파일, 열, 시각 읽는 법)으로 측정값을 읽어, 정답 계산에 쓴 값과 모두 같은지 본다.
    측정 변수 24개 전부에 대해 같으면 참. 같은 값으로 같은 계산을 하면 정답도 같으므로, 이것으로 측정값 문항을 '저장소를 거쳐 답함'으로 본다."""
    if _ptr:
        return _ptr[0]
    if not HASP('observationStore'):
        _ptr.append(False); return False
    import gzip, make_gold as MG
    from datetime import datetime, timedelta
    cache = {}; ok = True; n = 0
    for h in [e for e in CLS if CLS[e] == 'HydrometeorologicalState']:
        p = PROP[h]; code = p['stationCode']; col = re.search(r'값 (.+)$', p['observationColumn']).group(1)
        got = {}
        for f in p['observationStore'].split('; '):
            if f not in cache:
                cache[f] = list(csv.DictReader(gzip.open(os.path.join(N, f), 'rt', encoding='utf-8-sig')))
            for r in cache[f]:
                if r['DAM_CD'] == code and r[col] != '':
                    x = r['SDATE_raw']; t = datetime(int(x[:4]), int(x[4:6]), int(x[6:8])) + timedelta(hours=int(x[8:10]))
                    got.setdefault(t, float(r[col]))
        ref = {t: float(v[p['variableType']]) for (c, t), v in MG.D.items() if c == code and v[p['variableType']] != ''}
        ok = ok and got == ref and min(got).strftime('%Y-%m-%dT%H:%M') == p['observedFrom'] and max(got).strftime('%Y-%m-%dT%H:%M') == p['observedTo']
        n += 1
    print('  가리키는 저장소 확인: 측정 변수 %d개, %s' % (n, '모두 같음' if ok else '다른 것이 있음'))
    _ptr.append(ok); return ok


def loop_verdict(qid, v):
    """환류 구조의 판정. 정확성(답이 정답과 같은가)과 완전성(없다면 무엇이 없는가: 스키마, 속성, 개체, 연결)."""
    if v in (A, A3):
        return '답함', ''
    if v == '틀림':
        return '답이 틀림', '정확성'
    if v == X:
        return '범위 밖', ''
    if v == A2:
        return '못 답함', '스키마'          # 필요한 속성이 온톨로지에 없고 글 속에 묻혀 있음
    if v == B:
        if qid in MEAS and pointer_ok():
            return '저장소를 거쳐 답함', ''
        return '못 답함', '스키마'          # 관측값의 시각·값, 조문 본문을 담을 개념·속성이 없음
    if qid == 'E09-03':
        return '못 답함', '속성'            # 승인 시각이라는 값이 없음(원자료에도 없음)
    if qid == 'E09-10' and not HASR('revises'):
        return '못 답함', '연결'            # 변경 승인이 원래 승인과 이어지지 않음
    return '못 답함', '개체'                # 실제 운영행위(종료, 감소)라는 개체가 없음


def main():
    gold = {x['번호']: x for x in json.load(open(os.path.join(HERE, 'gold_run1.json'), encoding='utf-8'))}
    assert set(gold) == set(Q), set(gold) ^ set(Q)
    rows = []; cnt = collections.Counter(); cnt2 = collections.Counter()
    for qid, g in gold.items():
        v, ans = Q[qid][0]()
        if v in (A, A2, A3):
            toks = [t for t in re.split(r'[,~] ?', ans) if t.strip()] if qid not in ('E05-04',) and v != A3 else [ans]
            if not all(norm(t.rstrip(' (')) in norm(g['정답']) for t in toks):
                v = '틀림'
        lv, cause = loop_verdict(qid, v)
        cnt[v] += 1; cnt2[(lv, cause)] += 1
        rows.append([qid, g['유형'], g['질문'], g['정답'][:120], v, ans[:160], lv, cause])
    w = csv.writer(open(os.path.join(HERE, 'kg_check_%s.csv' % KG), 'w', newline='', encoding='utf-8-sig'))
    w.writerow(['번호', '유형', '질문', '정답(원자료)', '판정', '지식그래프에서 뽑은 답 또는 이유', '환류 판정', '없는 것']); w.writerows(rows)
    print(KG, dict(cnt)); print(KG, {'%s%s' % (a, ' · ' + b if b else ''): n for (a, b), n in cnt2.items()})
    return rows


if __name__ == '__main__':
    main()
