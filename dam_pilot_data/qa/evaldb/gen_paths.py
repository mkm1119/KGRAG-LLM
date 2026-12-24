#!/usr/bin/env python3
"""기초 질의 만들기: 댐에서 출발해 지식그래프의 가지를 따라간다. stdlib만 사용.

방법
 1. 댐 하나에서 출발한다(연구의 범위가 댐에 대한 질의이므로 모든 질의는 댐을 기준으로 한다).
 2. 지식그래프의 관계나 속성을 한 번에 하나씩, 정한 횟수(기본 3번)까지 따라간다.
 3. 따라간 길이 질의이고, 도착한 곳에 있는 것이 정답이다. 값은 지식그래프에 이미 있으므로 따로 채우지 않는다.
 4. 댐만 다르고 따라간 순서가 같은 길은 '길의 모양'이 같다고 한다. 보고할 때는 모양으로 묶어 센다.

따라가는 규칙
 - 관계는 양쪽 방향으로 따라간다(댐 ← 방류 승인도 댐에서 방류 승인으로 가는 가지다).
 - 지나온 곳으로 되돌아가지 않는다(같은 개체를 두 번 지나는 길은 뺀다. 예: 댐 → 방류 승인 → 댐).
 - 방금 따라온 관계를 곧바로 거꾸로 따라가지 않는다(예: 방류 승인 → 근거 출처 → 같은 근거를 쓰는 다른 개체).
 - 속성에 닿으면 거기서 끝난다(값에서는 더 갈 곳이 없다).
 - 조회용 열쇠로만 쓰는 속성(SKIP)은 따라가지 않는다.
근거: 기준 개념에서 출발해 관계를 차례로 따라가며 질의를 만드는 방식(Build2SPARQL의 '한 줄로 잇기'), 온톨로지의 관계를 따라 질의를 넓히는 방식(Su 외 2016, GrailQA).

출력: paths_<판>.csv (길 하나가 한 줄), path_shapes_<판>.csv (길의 모양별 요약)
사용: python3 qa/evaldb/gen_paths.py [따라갈 횟수] [kgv5]
"""
import collections, csv, os, sys

H = os.path.dirname(os.path.abspath(__file__)); N = os.path.join(H, '..', '..', '03_normalized')
MAXH = int(next((a for a in sys.argv[1:] if a.isdigit()), 3)); KG = next((a for a in sys.argv[1:] if a.startswith('kgv')), 'kgv5')
rd = lambda f: list(csv.DictReader(open(os.path.join(N, f), encoding='utf-8-sig')))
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
        return '%s %s %s' % (p['criterionType'], p['criterionValue'], p['unit'])
    if c == 'HydrometeorologicalState':
        return p['variableType']
    if c == 'EvidenceSource':
        return '%s (%s)' % (p['sourceTitle'], p['sourceLocator'])
    return p.get('damName', e)


def walk(e, seen, last, hops):
    """e에서 따라갈 수 있는 길을 모두 낸다. 길 = ((방향, 이름, 도착 개념), ...), 도착한 곳(개체 id 또는 ('값', 글))."""
    if hops == 0:
        return
    for name, val in PROP[e].items():
        if name not in SKIP:
            yield (('prop', name, ''),), ('값', val.replace('T', ' ') if name == 'operationTime' else val)
    for d, edges in (('out', OUT[e]), ('in', INC[e])):
        for rel, o in edges:
            if o in seen or last == ({'out': 'in', 'in': 'out'}[d], rel):
                continue
            step = (d, rel, CLS[o])
            yield (step,), o
            for rest, end in walk(o, seen | {o}, (d, rel), hops - 1):
                yield (step,) + rest, end


def shape_text(shape):
    out = '댐'
    for d, n, c in shape:
        out += ' → ' + (KO[n] if d == 'prop' else KO[c])
    return out


def question(dam, shape):
    x = dam
    for d, n, c in shape:
        x = '%s의 %s' % (x, KO[n]) if d == 'prop' else PHRASE[(d, n)].format(x=x, c=KO[c])
    last = x[-1]; jong = (ord(last) - 0xAC00) % 28 if '가' <= last <= '힣' else 0
    return x + ('은' if jong else '는') + '?'


def main():
    dams = sorted(e for e, c in CLS.items() if c == 'Dam')
    got = collections.defaultdict(lambda: collections.defaultdict(list))   # 모양 → 댐 → 도착한 곳들
    for dam in dams:
        for shape, end in walk(dam, {dam}, None, MAXH):
            got[shape][dam].append(end)
    shapes = sorted(got, key=lambda s: (len(s), shape_text(s)))
    rows, summ = [], []
    for i, s in enumerate(shapes, 1):
        sid = 'S%02d' % i; per = []
        for dam in dams:
            ends = got[s].get(dam, [])
            if not ends:
                per.append('0'); continue
            vals = [e[1] if isinstance(e, tuple) else show(e) for e in ends]; uniq = sorted(set(vals))
            per.append(str(len(uniq)))
            rows.append({'번호': '%s-%s' % (sid, PROP[dam]['damName']), '따라간 횟수': len(s), '길의 모양': shape_text(s), '댐': PROP[dam]['damName'], '질문(기계가 만든 문장)': question(PROP[dam]['damName'], s),
                         '정답': ' | '.join(uniq), '정답 개수': len(uniq), '갈래 수': len(ends)})
        summ.append({'모양 번호': sid, '따라간 횟수': len(s), '길의 모양': shape_text(s), '질문의 예': question('[댐]', s),
                     **{PROP[d]['damName'] + ' 정답 개수': per[j] for j, d in enumerate(dams)}})
    for name, data in (('paths_%s.csv' % KG, rows), ('path_shapes_%s.csv' % KG, summ)):
        with open(os.path.join(H, name), 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(data[0].keys())); w.writeheader(); w.writerows(data)
    n = collections.Counter(len(s) for s in shapes); q = collections.Counter(r['따라간 횟수'] for r in rows)
    print('지식그래프 %s, 댐 %d개, %d번까지 따라감' % (KG, len(dams), MAXH))
    for h in sorted(n):
        print('  %d번: 길의 모양 %d개, 질의 %d개' % (h, n[h], q[h]))
    print('  합계: 길의 모양 %d개, 질의 %d개' % (len(shapes), len(rows)))


if __name__ == '__main__':
    main()
