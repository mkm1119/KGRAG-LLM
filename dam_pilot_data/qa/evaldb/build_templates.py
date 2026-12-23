#!/usr/bin/env python3
"""평가 DB 틀의 1단계: 온톨로지의 요소(클래스, 관계, 속성)마다 질문 틀을 두고, 지금의 160문항이 어느 요소를 묻는지 센다.
 - 요소와 개수는 지식그래프 파일(03_normalized/kgv4_*.csv)에서 읽는다. 행위(Action) 클래스는 넣지 않는다(기존 온톨로지 6개 클래스).
 - 질문 틀은 아래 TEMPLATES에 요소마다 적어 둔 것이다. 규칙: 속성 하나마다 '값을 묻는 틀', 관계 하나마다 '따라가는 틀'과 '거꾸로 세는 틀',
   두 관계를 잇는 경로마다 '결합 틀'. 틀의 예는 지식그래프의 실제 개체로 채우고 정답도 지식그래프에서 읽는다.
 - 160문항의 대응은 gold.json의 계산 조건(spec)의 종류로 정한다(MAP).
출력: ontology_elements.csv, question_templates.csv, coverage_160.csv
사용: python3 qa/evaldb/build_templates.py"""
import csv, json, os, collections
H = os.path.dirname(os.path.abspath(__file__)); N = os.path.join(H, '..', '..', '03_normalized')
rd = lambda f: list(csv.DictReader(open(os.path.join(N, f), encoding='utf-8-sig')))
ENT = {r['entity_id']: r for r in rd('kgv4_entities.csv')}; REL = rd('kgv4_relations.csv'); PRO = rd('kgv4_properties.csv')
KO = {r['name']: r['label_ko'] for r in rd('kgv4_schema_notes.csv')}
prop = collections.defaultdict(dict)
for p in PRO:
    prop[p['entity_id']][p['property']] = p['value']
cls = lambda e: ENT[e]['class']
out = lambda s, r: [x['object'] for x in REL if x['subject'] == s and x['relation'] == r]
inc = lambda o, r: [x['subject'] for x in REL if x['object'] == o and x['relation'] == r]

# ---------------------------------------------------------------- 1) 요소
elements = [('클래스', c, c, KO.get(c, ''), n) for c, n in collections.Counter(cls(e) for e in ENT).most_common()]
for (c, p), n in sorted(collections.Counter((cls(x['entity_id']), x['property']) for x in PRO).items()):
    elements.append(('속성', c, c + '.' + p, KO.get(p, ''), n))
for (s, r, o), n in sorted(collections.Counter((cls(x['subject']), x['relation'], cls(x['object'])) for x in REL).items()):
    elements.append(('관계', s, '%s -%s-> %s' % (s, r, o), '', n))
elements.append(('속성', 'HydrometeorologicalState', 'HydrometeorologicalState.측정값(저장소)', '시각별 측정값', len([e for e in ENT if cls(e) == 'HydrometeorologicalState'])))

# ---------------------------------------------------------------- 2) 질문 틀
dam = 'DAM:1003110'; dn = prop[dam]['damName']                      # 예를 채울 개체(충주댐)
cri = inc(dam, 'appliesToDam')[0]; apr = sorted(inc(dam, 'concernsDam'), key=lambda a: prop[a]['approvalTime'])[0]; ope = (out(apr, 'authorizes') or [None])[0]
hms = out(dam, 'hasHydrometeorologicalState'); evi = lambda e: prop[out(e, 'supportedBy')[0]]['sourceTitle']
no_op = [a for a in ENT if cls(a) == 'Approval' and not out(a, 'authorizes')]
T = [  # (번호, 묻는 요소, 풀이, 질문 틀, 예, 예의 정답, 기존 문항의 계산 조건 종류)
 ('P1', 'Dam.damType', '조회', '[댐]은 어떤 종류의 댐이야?', '%s은 어떤 종류의 댐이야?' % dn, prop[dam]['damType'], ''),
 ('P2', 'Criterion.criterionValue; Criterion.unit; Criterion -appliesToDam-> Dam', '조회', '[댐]의 [기준 종류]는 얼마야?', '%s의 홍수기 제한수위는 얼마야?' % dn, '%s %s' % (prop[cri]['criterionValue'], prop[cri]['unit']), 'cri'),
 ('P3', 'Criterion.criterionType; Criterion -appliesToDam-> Dam', '조회', '[댐]에 적용되는 운영기준에는 어떤 것이 있어?', '%s에 적용되는 운영기준에는 어떤 것이 있어?' % dn, '; '.join(prop[c]['criterionType'] for c in inc(dam, 'appliesToDam')), ''),
 ('P4', 'Approval.approvalTime; Approval -concernsDam-> Dam', '조회', '[댐]의 [처음/가장 최근] 방류 승인은 언제야?', '%s의 처음 방류 승인은 언제야?' % dn, prop[apr]['approvalTime'], 'apr_pick'),
 ('P5', 'Approval.approvalContent', '조회', '[댐] [승인일] 방류 승인의 내용은?', '%s %s 방류 승인의 내용은?' % (dn, prop[apr]['approvalTime']), prop[apr]['approvalContent'][:60], 'apr_list'),
 ('P6', 'Operation.operationTime; Approval -authorizes-> Operation', '조회', '[댐] [승인일] 승인된 방류는 언제 시작하도록 되어 있어?', '%s %s 승인된 방류는 언제 시작하도록 되어 있어?' % (dn, prop[apr]['approvalTime']), prop[ope]['operationTime'] if ope else '', ''),
 ('P7', 'Operation.operationType; Approval -authorizes-> Operation', '조회', '[댐] [승인일] 승인으로 허가된 운영행위는 어떤 종류야?', '%s %s 승인으로 허가된 운영행위는 어떤 종류야?' % (dn, prop[apr]['approvalTime']), prop[ope]['operationType'] if ope else '', ''),
 ('R1', 'Dam -hasHydrometeorologicalState-> HydrometeorologicalState; HydrometeorologicalState.variableType', '조회(여럿)', '[댐]에서 측정하는 변수는 무엇이 있어?', '%s에서 측정하는 변수는 무엇이 있어?' % dn, ', '.join(prop[h]['variableType'] for h in hms), ''),
 ('R2', 'Approval -concernsDam-> Dam; Approval.approvalTime', '세기', '[댐]은 [기간]에 방류 승인을 몇 건 받았어?', '%s은 방류 승인을 모두 몇 건 받았어?' % dn, '%d건' % len(inc(dam, 'concernsDam')), 'apr_count'),
 ('R3', 'Operation -performedOnDam-> Dam; Operation.operationTime', '세기', '[댐]에서 [기간]에 승인된 운영행위는 몇 건이야?', '%s에서 승인된 운영행위는 모두 몇 건이야?' % dn, '%d건' % len(inc(dam, 'performedOnDam')), ''),
 ('R4', 'Approval -authorizes-> Operation', '조회(여럿)', '운영행위가 연결되지 않은 방류 승인은 어떤 것이야?', '운영행위가 연결되지 않은 방류 승인은 몇 건이야?', '%d건' % len(no_op), ''),
 ('S1', 'Criterion -supportedBy-> EvidenceSource; EvidenceSource.sourceTitle', '조회', '[댐] [기준 종류]의 근거 문서는 뭐야?', '%s 홍수기 제한수위의 근거 문서는 뭐야?' % dn, evi(cri), 'cri'),
 ('S2', 'HydrometeorologicalState -supportedBy-> EvidenceSource; EvidenceSource.sourceTitle', '조회', '[댐] [변수] 측정값의 출처는 뭐야?', '%s 수위 측정값의 출처는 뭐야?' % dn, evi(hms[0]), ''),
 ('S3', 'Approval -supportedBy-> EvidenceSource; EvidenceSource.sourceTitle; EvidenceSource.sourceType', '조회', '[댐] [승인일] 방류 승인 기록의 출처는 뭐야?', '%s %s 방류 승인 기록의 출처는 뭐야?' % (dn, prop[apr]['approvalTime']), evi(apr), ''),
 ('S4', 'Operation -supportedBy-> EvidenceSource; EvidenceSource.sourceLocator', '조회', '[댐] [승인일] 운영행위의 근거는 원문의 어디에 있어?', '', '', ''),
 ('V1', 'HydrometeorologicalState.측정값(저장소); Dam -hasHydrometeorologicalState-> HydrometeorologicalState', '조회', '[댐] [시각] [변수]는 얼마였어?', '', '', 'at'),
 ('V2', 'HydrometeorologicalState.측정값(저장소)', '계산(집계)', '[댐] [기간] [변수]의 [합계/평균/최대/최소]는?', '', '', 'agg'),
 ('V3', 'HydrometeorologicalState.측정값(저장소)', '계산(비교)', '[댐] [변수]는 [시각1]과 [시각2] 사이에 얼마나 차이가 나?', '', '', 'diff aggdiff'),
 ('V4', 'HydrometeorologicalState.측정값(저장소)', '계산(세기·찾기)', '[댐] [기간]에 [변수]가 [기준] 이상인 날은 며칠이야? / 가장 컸던 [날/달/해]는?', '', '', 'count best'),
 ('J1', 'Approval -authorizes-> Operation; Operation.operationTime; Dam -hasHydrometeorologicalState-> HydrometeorologicalState; HydrometeorologicalState.측정값(저장소)', '결합', '[댐] [승인일] 승인된 방류의 시작 시각에 [변수]는 얼마였어?', '', '', 'apr_state'),
 ('J2', 'Criterion.criterionValue; Criterion -appliesToDam-> Dam; HydrometeorologicalState.측정값(저장소)', '결합 + 계산', '[댐] [시각] 수위는 [기준 종류]보다 얼마나 높았어(낮았어)?', '', '', 'vs_cri'),
 ('J3', 'Approval -authorizes-> Operation; Operation.operationTime; Criterion.criterionValue; HydrometeorologicalState.측정값(저장소)', '결합 + 계산', '[댐] [승인일] 승인된 방류의 시작 시각에 수위는 [기준 종류]를 넘었어?', '', '', 'apr_state+cri'),
 ('N1', '(온톨로지에 없는 개체·속성·기간)', '거절', '[대상 밖의 댐/없는 항목/자료 밖의 기간]을 묻는 질문', '', '', 'none'),
 ('X1', '(온톨로지에 없음: 규정의 조문)', '조회(문서)', '[규정]에서 [절차/주체/시기]는 어떻게 정해져 있어?', '', '', 'reg'),
]

# ---------------------------------------------------------------- 3) 160문항의 대응
G = [x for x in json.load(open(os.path.join(H, '..', 'eval', 'gold.json'), encoding='utf-8')) if x['id'] >= 'e021']


def which(x):
    k = x['spec'][0]
    if x['category'] == '자료의 결합' and k in ('agg', 'diff'):
        return ['J1']
    if k == 'apr_state':
        return ['J3'] if 'cri' in x['spec'][4:] else ['J1']
    if k == 'cri':
        return ['P2', 'S1'] if '근거' in x['question'] else ['P2']
    if k == 'apr_pick':
        return ['P4'] if x['spec'][4] in ('first', 'last') else ['P5']
    return [{'at': 'V1', 'agg': 'V2', 'diff': 'V3', 'aggdiff': 'V3', 'count': 'V4', 'best': 'V4', 'apr_count': 'R2', 'apr_list': 'P5', 'vs_cri': 'J2', 'none': 'N1', 'reg': 'X1'}[k]]


used = collections.Counter(); qmap = []
for i, x in enumerate(G, 1):
    ts = which(x); qmap.append((i, x['id'], x['category'], '; '.join(ts)))
    for t in ts:
        used[t] += 1
el_used = collections.Counter()
for t in T:
    for e in t[1].split('; '):
        el_used[e] += used[t[0]]
el_tmpl = collections.defaultdict(list)
for t in T:
    for e in t[1].split('; '):
        el_tmpl[e].append(t[0])

w = lambda name, head, rows: csv.writer(open(os.path.join(H, name), 'w', encoding='utf-8-sig', newline='')).writerows([head] + rows)
w('ontology_elements.csv', ['종류', '클래스', '요소', '우리말', 'KG의 개수', '질문 틀', '160문항 가운데 이 요소를 묻는 문항 수'],
  [[k, c, n, ko, cnt, ' '.join(el_tmpl.get(n, [])), el_used.get(n, 0) if k != '클래스' else ''] for k, c, n, ko, cnt in elements])
w('question_templates.csv', ['번호', '묻는 요소', '풀이', '질문 틀', '예(지식그래프의 개체로 채움)', '예의 정답(지식그래프에서 읽음)', '160문항 가운데 이 틀의 문항 수'], [list(t[:6]) + [used[t[0]]] for t in T])
w('coverage_160.csv', ['엑셀 번호', '저장소 번호', '유형', '질문 틀'], [list(q) for q in qmap])
print('요소', len(elements), '| 질문 틀', len(T), '| 문항', len(G))
for t in T:
    print(t[0].ljust(3), str(used[t[0]]).rjust(3), '|', t[2].ljust(10), '|', t[3], '|', t[4], '=>', t[5])
print('--- 160문항이 묻지 않는 요소')
for k, c, n, ko, cnt in elements:
    if k != '클래스' and el_used.get(n, 0) == 0:
        print('  ', k, n, '(%s)' % ko if ko else '', '| KG %d개 | 틀 %s' % (cnt, ' '.join(el_tmpl.get(n, [])) or '없음'))
