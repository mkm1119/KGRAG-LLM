#!/usr/bin/env python3
"""기초 질의 만들기: 댐에서 출발해 지식그래프의 가지를 따라간다. stdlib만 사용.

방법
 1. 댐 하나에서 출발한다(연구의 범위가 댐에 대한 질의이므로 모든 질의는 댐을 기준으로 한다).
 2. 지식그래프의 관계나 속성을 한 번에 하나씩, 정한 횟수(기본 3번)까지 따라간다.
 3. 따라간 길이 질의이고, 도착한 곳에 있는 것이 정답이다. 값은 지식그래프에 이미 있으므로 따로 채우지 않는다.
 4. 댐만 다르고 따라간 순서가 같은 길은 '길의 모양'이 같다고 한다. 보고할 때는 모양으로 묶어 센다.
 5. 곁가지: 길에서 만난 개체의 속성 값 하나를 질문에 적어, 그 가운데 어느 것인지를 정한다(예: 방류 승인 23건 가운데 승인일이 2020-08-02인 것).
    곁가지는 길 하나에 하나만 붙인다. 넣을 수 있는 값이 여럿이면 모양과 댐마다 PER개만 무작위로 고른다(씨앗 SEED 고정).
    (근거: Su 외 2016의 '값이 정해진 노드', Build2SPARQL의 '속성으로 거르기')

따라가는 규칙
 - 관계는 양쪽 방향으로 따라간다(댐 ← 방류 승인도 댐에서 방류 승인으로 가는 가지다).
 - 지나온 곳으로 되돌아가지 않는다(같은 개체를 두 번 지나는 길은 뺀다. 예: 댐 → 방류 승인 → 댐).
 - 방금 따라온 관계를 곧바로 거꾸로 따라가지 않는다(예: 방류 승인 → 근거 출처 → 같은 근거를 쓰는 다른 개체).
 - 속성에 닿으면 거기서 끝난다(값에서는 더 갈 곳이 없다).
 - 조회용 열쇠로만 쓰는 속성(SKIP)은 따라가지 않는다.
 - 곁가지로 쓰지 않는 것: 조회용 열쇠(SKIP), 긴 글인 속성(LONG), 그 질의가 묻는 바로 그 속성.
근거: 기준 개념에서 출발해 관계를 차례로 따라가며 질의를 만드는 방식(Build2SPARQL의 '한 줄로 잇기'), 온톨로지의 관계를 따라 질의를 넓히는 방식(Su 외 2016, GrailQA).

출력: paths_<판>.csv (길 하나가 한 줄), path_shapes_<판>.csv (길의 모양별 요약)
사용: python3 qa/evaldb/gen_paths.py [따라갈 횟수] [kgv5] [per=모양과 댐마다 고를 값의 수]
"""
import collections, csv, os, random, sys

H = os.path.dirname(os.path.abspath(__file__)); N = os.path.join(H, '..', '..', '03_normalized')
MAXH = int(next((a for a in sys.argv[1:] if a.isdigit()), 3)); KG = next((a for a in sys.argv[1:] if a.startswith('kgv')), 'kgv5')
rd = lambda f: list(csv.DictReader(open(os.path.join(N, f), encoding='utf-8-sig')))
SEED = 20261224; PER = int(next((a[4:] for a in sys.argv[1:] if a.startswith('per=')), 1))
LONG = {'approvalContent'}                                               # 긴 글. 질문에 적어 줄 수 있는 값이 아니다
SKIP = {'damName', 'stationCode', 'sourceLocator'}                       # 댐 이름(출발점 자체), 측정 저장소와 원문 저장소의 조회 열쇠
KO = {r['name']: r['label_ko'] for r in rd('kgv4_schema_notes.csv')}      # 개념과 속성의 우리말 이름(온톨로지는 v4와 같다)
CLS = {r['entity_id']: r['class'] for r in rd(KG + '_entities.csv')}
PROP = collections.defaultdict(dict)
for r in rd(KG + '_properties.csv'):
    PROP[r['entity_id']][r['property']] = r['value']
OUT = collections.defaultdict(list); INC = collections.defaultdict(list)
for r in rd(KG + '_relations.csv'):
    OUT[r['subject']].append((r['relation'], r['object'])); INC[r['object']].append((r['relation'], r['subject']))

# 관계를 따라갔을 때 붙는 말. (방향, 관계) → 앞말에 붙이는 방식. {x}는 지금까지의 말, 도착한 개념의 이름은 KO에서 읽는다
PHRASE = {('in', 'concernsDam'): '{x}의 {c}', ('in', 'performedOnDam'): '{x}의 {c}', ('in', 'appliesToDam'): '{x}의 {c}', ('out', 'hasHydrometeorologicalState'): '{x}의 {c}',
          ('out', 'authorizes'): '{x}으로 허가된 {c}', ('in', 'authorizes'): '{x}를 허가한 {c}', ('out', 'supportedBy'): '{x}의 {c}'}


def show(e):
    """도착한 개체를 정답으로 적는 방법. 이름이 없는 개체는 그 개체를 알아볼 수 있는 속성으로 적는다."""
    p, c = PROP[e], CLS[e]
    if c == 'Approval':
        return '%s 승인 (%s)' % (p['approvalTime'], p['approvalContent'])
    if c == 'Operation':
        return '%s %s' % (p['operationTime'].replace('T', ' '), p['operationType'])
    if c == 'Criterion':
        return ' '.join(x for x in (p['criterionType'], p.get('criterionValue', ''), p.get('unit', '')) if x)   # 조문으로 정한 기준은 값과 단위가 없다
    if c == 'HydrometeorologicalState':
        return p['variableType']
    if c == 'EvidenceSource':
        return '%s (%s)' % (p['sourceTitle'], p['sourceLocator'])
    return p.get('damName', e)


def walk(e, seen, last, hops, nodes=()):
    """e에서 따라갈 수 있는 길을 모두 낸다. 길 = ((방향, 이름, 도착 개념), ...), 길에서 만난 개체들, 도착한 곳(개체 id 또는 ('값', 글, 속성))."""
    if hops == 0:
        return
    for name, val in PROP[e].items():
        if name not in SKIP:
            yield (('prop', name, ''),), nodes, ('값', val.replace('T', ' ') if name == 'operationTime' else val, name)
    for d, edges in (('out', OUT[e]), ('in', INC[e])):
        for rel, o in edges:
            if o in seen or last == ({'out': 'in', 'in': 'out'}[d], rel):
                continue
            step = (d, rel, CLS[o])
            yield (step,), nodes + (o,), o
            for rest, ns, end in walk(o, seen | {o}, (d, rel), hops - 1, nodes + (o,)):
                yield (step,) + rest, ns, end


def josa(w, pair):
    last = w[-1]; jong = (ord(last) - 0xAC00) % 28 if '가' <= last <= '힣' else (1 if last in '013678LMNlmn' else 0)
    return w + (pair[0] if jong else pair[1])


def shape_text(shape, twig=None):
    out = '댐'
    for i, (d, n, c) in enumerate(shape):
        out += ' → ' + (KO[n] if d == 'prop' else KO[c])
        if twig and twig[0] == i:
            out += '(%s)' % KO[twig[1]]
    return out


def question(dam, shape, twig=None, val='[값]'):
    """기계가 길을 그대로 이어 붙인 문장. 뜻은 정확하지만 다듬지 않은 말이다."""
    x = dam
    for i, (d, n, c) in enumerate(shape):
        if d == 'prop':
            x = '%s의 %s' % (x, KO[n]); continue
        name = KO[c]
        if twig and twig[0] == i:
            name = '%s %s인 %s' % (josa(KO[twig[1]], '이가'), val, name)
        x = PHRASE[(d, n)].format(x=x, c=name)
    return josa(x, '은는') + '?'


def answer(ends):
    vals = [e[1] if isinstance(e, tuple) else show(e) for e in ends]
    return sorted(set(vals))


def main():
    dams = sorted(e for e, c in CLS.items() if c == 'Dam'); name = lambda d: PROP[d]['damName']
    plain = collections.defaultdict(lambda: collections.defaultdict(list))                               # 모양 → 댐 → 도착한 곳들
    twigs = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(list)))  # (모양, 자리, 속성) → 댐 → 값 → 도착한 곳들
    for dam in dams:
        for shape, nodes, end in walk(dam, {dam}, None, MAXH):
            plain[shape][dam].append(end)
            askprop = end[2] if isinstance(end, tuple) else None
            for i, n in enumerate(nodes):
                for p, v in PROP[n].items():
                    if p in SKIP or p in LONG or (p == askprop and i == len(nodes) - 1):
                        continue
                    twigs[(shape, i, p)][dam][v.replace('T', ' ') if p == 'operationTime' else v].append(end)
    shapes = sorted(plain, key=lambda s: (len(s), shape_text(s)))
    rows, summ = [], []
    for k, s in enumerate(shapes, 1):
        sid = 'S%02d' % k; ex = None
        for dam in dams:
            ends = plain[s].get(dam, [])
            if ends:
                a = answer(ends)
                rows.append({'번호': '%s-%s' % (sid, name(dam)), '따라간 횟수': len(s), '길의 모양': shape_text(s), '곁가지': '', '댐': name(dam), '질문(기계가 만든 문장)': question(name(dam), s),
                             '정답': ' | '.join(a), '정답 개수': len(a)})
                ex = ex or rows[-1]
        summ.append({'모양 번호': sid, '따라간 횟수': len(s), '길의 모양': shape_text(s), '곁가지': '', '질문의 틀': question('[댐]', s), '예: 질문': ex['질문(기계가 만든 문장)'], '예: 정답': ex['정답'],
                     '예: 정답 개수': ex['정답 개수'], **{name(d) + ' 넣을 수 있는 값': '' for d in dams}})
        mine = sorted((t for t in twigs if t[0] == s), key=lambda t: (t[1], KO[t[2]]))
        for j, t in enumerate(mine):
            tid = sid + 'abcdefghijklmnopqrstuvwxyz'[j]; ex = None
            for dam in dams:
                vals = sorted(twigs[t].get(dam, {}))
                R = random.Random('%d|%s|%s' % (SEED, tid, dam)); pick = sorted(R.sample(vals, min(PER, len(vals))))
                for n, v in enumerate(pick, 1):
                    a = answer(twigs[t][dam][v])
                    rows.append({'번호': '%s-%s-%d' % (tid, name(dam), n), '따라간 횟수': len(s), '길의 모양': shape_text(s, t[1:]), '곁가지': '%s = %s' % (KO[t[2]], v), '댐': name(dam),
                                 '질문(기계가 만든 문장)': question(name(dam), s, t[1:], v), '정답': ' | '.join(a), '정답 개수': len(a)})
                    ex = ex or rows[-1]
            summ.append({'모양 번호': tid, '따라간 횟수': len(s), '길의 모양': shape_text(s, t[1:]), '곁가지': '%s의 %s' % (KO[s[t[1]][2]], KO[t[2]]), '질문의 틀': question('[댐]', s, t[1:]), '예: 질문': ex['질문(기계가 만든 문장)'],
                         '예: 정답': ex['정답'], '예: 정답 개수': ex['정답 개수'], **{name(d) + ' 넣을 수 있는 값': len(twigs[t].get(d, {})) for d in dams}})
    for fn, data in (('paths_%s.csv' % KG, rows), ('path_shapes_%s.csv' % KG, summ)):
        with open(os.path.join(H, fn), 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(data[0].keys())); w.writeheader(); w.writerows(data)
    print('지식그래프 %s, 댐 %d개, %d번까지 따라감, 곁가지 값은 모양과 댐마다 %d개' % (KG, len(dams), MAXH, PER))
    for h in range(1, MAXH + 1):
        print('  %d번: 길만 %d개 모양 %d개 질의 | 곁가지 %d개 모양 %d개 질의' % (h, sum(1 for x in summ if x['따라간 횟수'] == h and not x['곁가지']), sum(1 for r in rows if r['따라간 횟수'] == h and not r['곁가지']),
                                                              sum(1 for x in summ if x['따라간 횟수'] == h and x['곁가지']), sum(1 for r in rows if r['따라간 횟수'] == h and r['곁가지'])))
    print('  합계: 길의 모양 %d개(길만 %d, 곁가지 %d), 질의 %d개' % (len(summ), sum(1 for x in summ if not x['곁가지']), sum(1 for x in summ if x['곁가지']), len(rows)))


if __name__ == '__main__':
    main()
