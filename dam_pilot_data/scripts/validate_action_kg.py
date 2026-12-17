#!/usr/bin/env python3
"""행위 층의 검증. 채운 값이 정의와 원자료에 맞는지 항목별로 확인하고 결과를 03_normalized/kgv4_action_validation.csv에 쓴다.
사용: python3 scripts/validate_action_kg.py
"""
import csv, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); N = os.path.join(HERE, '..', '03_normalized')
sys.path.insert(0, HERE)
import measurement_store as M

rows = lambda name: list(csv.DictReader(open(os.path.join(N, name), encoding='utf-8-sig')))
E = {r['entity_id']: r for n in ('kgv4_entities.csv', 'kgv4_action_entities.csv') for r in rows(n)}
P = {}
for r in rows('kgv4_action_properties.csv'):
    P.setdefault(r['entity_id'], {})[r['property']] = r['value']
R = rows('kgv4_action_relations.csv')
out = []


def check(cid, what, n_all, bad):
    out.append([cid, what, n_all, len(bad), '통과' if not bad else '확인 필요', '; '.join(map(str, bad[:5]))])


acts = [i for i, e in E.items() if e['class'] == 'Action']
need = ['actionName', 'actionType', 'output', 'inputSchema', 'precondition', 'tool', 'needsDam', 'available', 'timeEntityClass']
check('V1', '행위마다 정의표의 속성 9개가 모두 있다', len(acts), [a for a in acts if any(k not in P.get(a, {}) for k in need)])
bad = []
for a in acts:
    try:
        json.loads(P[a]['inputSchema'])
    except Exception:
        bad.append(a)
check('V2', '입력 형식(inputSchema)이 JSON으로 읽힌다', len(acts), bad)
check('V3', '관계의 양 끝 개체가 KG에 있다', len(R), [(r['subject'], r['object']) for r in R if r['subject'] not in E or r['object'] not in E])
dom = {'readsVariable': ('Action', 'HydrometeorologicalState'), 'searchesSource': ('Action', 'EvidenceSource'), 'requiresOutputOf': ('Action', 'Action')}
check('V4', '관계의 양 끝이 정의한 클래스다', len(R), [(r['subject'], r['relation'], r['object']) for r in R if (E[r['subject']]['class'], E[r['object']]['class']) != dom[r['relation']]])
hms = [i for i, e in E.items() if e['class'] == 'HydrometeorologicalState']; st = M.Store(); bad = []
for h in hms:
    code, var = h.split(':')[1:3]; lo, hi = st.range(code)
    if P[h]['dataStart'] != lo.strftime('%Y-%m-%dT%H:%M') or P[h]['dataEnd'] != hi.strftime('%Y-%m-%dT%H:%M') or P[h]['unit'] != M.UNITS[var]:
        bad.append(h)
check('V5', '측정 변수의 단위와 저장 기간이 측정자료 저장소와 같다', len(hms), bad)
check('V6', '합계(sum)는 강우량에만 허용되어 있다', len(hms), [h for h in hms if ('sum' in P[h]['allowedAggregation'].split(',')) != h.endswith(':강우량')])
raw = {r['순차번호']: r for r in rows('approval_records_clean.csv')}; aps = [i for i, e in E.items() if e['class'] == 'Approval']; bad = []
for a in aps:
    r = raw.get(a.split(':')[1])
    if not r or P[a]['releaseStartTime'].replace('T', ' ') != r['방류시작시간'] or float(P[a]['requestedDischarge']) != float(r['접수방류량']):
        bad.append(a)
check('V7', '승인의 방류 시작 시각과 접수방류량이 승인 기록 원자료와 같다', len(aps), bad)
arts = rows('kgv4_law_articles.csv'); txt = {}; bad = []
for a in arts:
    f = P[a['source_id']]['sourceLocator']
    if f not in txt:
        x = open(os.path.join(HERE, '..', '01_raw', 'Law', f), encoding='utf-8').read()
        x = re.sub(r'<(항번호|호번호|목번호|\w*제개정\w*)>.*?</\1>', '', x, flags=re.S)   # 번호 칸과 개정 이력 칸은 본문이 아니므로 뺀다
        txt[f] = re.sub(r'\s+', '', re.sub(r'<[^>]+>', '', re.sub(r'<!\[CDATA\[|\]\]>', '', x)))
    head = re.sub(r'\s+', '', a['text'])[:60]
    if head not in txt[f]:
        bad.append('%s %s' % (a['doc_title'], a['article']))
check('V8', '조문의 첫머리가 받아 둔 원문에 그대로 있다', len(arts), bad)
srcs = [i for i in P if i.startswith('EVI:LAW:')]
check('V9', '규정·법령 출처마다 조문이 한 개 이상 있다', len(srcs), [s for s in srcs if not any(a['source_id'] == s for a in arts)])
with open(os.path.join(N, 'kgv4_action_validation.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f); w.writerow(['검증 번호', '검증 내용', '대상 수', '어긋난 수', '결과', '어긋난 것(앞의 5개)']); w.writerows(out)
for o in out:
    print(o[0], o[4], '%s/%s' % (o[2] - o[3], o[2]), o[1], o[5])
