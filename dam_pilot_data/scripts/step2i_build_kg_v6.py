#!/usr/bin/env python3
"""지식그래프 v6을 만든다. v5에, 평가 자료 1차(qa/evaldb/expanded)의 답변 가능 여부 점검에서 드러난 빈 곳을 보완한다.

보완(각각을 드러낸 질문은 kgv6_changes.csv에 적는다)
 1. 승인 내용(approvalContent)이 한 덩어리 글 → 속성으로 나눔: dischargeStart, dischargeEnd, approvedDischarge(㎥/s), approvalNote.
    값은 글을 푼 것이 아니라 승인 기록 원자료(approval_records_clean_v2.csv)의 열에서 가져온다.
 2. 변경 승인이 원래 승인과 이어지지 않음 → 관계 revises(변경함: 변경 승인 → 바로 앞의 승인).
    찾는 규칙: 같은 댐에서 승인일이 앞서거나 같은(순차번호가 앞선) 승인 가운데 방류시작시간이 같은 가장 늦은 것.
    없으면 방류 기간이 변경 승인일과 겹치는 가장 늦은 것(종료시간이 없는 승인은 시작이 15일 안인 것). 그래도 없으면 잇지 않고 검토 대상으로 적는다.
    앞뒤는 승인일, 같은 날이면 순차번호로 정한다.
 3. 조문 본문이 지식그래프에 없음 → 근거 출처(규정)에 속성 articleText.
 4. 측정값의 시각과 값이 온톨로지에 없음 → 온톨로지에 개념 Observation(observationTime, observedValue)을 더한다.
    값은 수십만 개라 지식그래프에 개체로 넣지 않고 파일에 둔다. 측정 변수에 그 값이 있는 곳을 적는다:
    valueUnit, timeResolution, observedFrom, observedTo, observationStore, observationColumn.
출력: 03_normalized/kgv6_{entities,properties,relations,provenance,documents,changes}.csv   v5 파일은 건드리지 않는다.
사용: python3 scripts/step2i_build_kg_v6.py
"""
import csv, gzip, os, shutil
from datetime import datetime, timedelta

N = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '03_normalized')
rd = lambda f: list(csv.DictReader(open(os.path.join(N, f), encoding='utf-8-sig')))
csv.field_size_limit(10 ** 8)
ent, prop, rel = rd('kgv5_entities.csv'), rd('kgv5_properties.csv'), rd('kgv5_relations.csv')
for f in ('provenance', 'documents'):
    shutil.copy(os.path.join(N, 'kgv5_%s.csv' % f), os.path.join(N, 'kgv6_%s.csv' % f))
CODE = {'1003110': '충주댐', '1012110': '소양강댐', '1006110': '횡성댐', '1001210': '광동댐'}
changes = []

# 1. 승인 내용을 속성으로 나눔
raw = {r['순차번호']: r for r in rd('approval_records_clean_v2.csv') if r['관측소코드'] in CODE}
prop = [p for p in prop if p['property'] != 'approvalContent']
aprs = [e['entity_id'] for e in ent if e['class'] == 'Approval']
for a in aprs:
    r = raw[a.split(':')[1]]
    for k, v, dt in (('dischargeStart', r['방류시작시간'].replace(' ', 'T'), 'datetime'), ('dischargeEnd', r['방류종료시간'].replace(' ', 'T'), 'datetime'),
                     ('approvedDischarge', r['접수방류량'], 'decimal'), ('approvalNote', r['비고'].strip(), 'string')):
        if v != '':
            prop.append({'entity_id': a, 'property': k, 'value': v, 'datatype': dt})
changes.append(('1', '승인 내용을 속성 넷으로 나눔', '승인 %d건' % len(aprs), 'E05-02, E05-03, E05-04, E05-05, E05-07, E05-10'))

# 2. 변경 승인 → 바로 앞의 승인
ops = {r['순차번호']: r for r in rd('operation_from_remarks_v2.csv')}
P = lambda s: datetime.strptime(s, '%Y-%m-%d %H:%M') if s else None
n_rev = 0; todo = []
for a in aprs:
    s = a.split(':')[1]
    if not ops.get(s, {}).get('not_created_reason', '').startswith('승인 변경'):
        continue
    r = raw[s]
    key = lambda x: (x['승인년월일시분'][:10], int(x['순차번호']))
    prev = [x for x in raw.values() if x['관측소코드'] == r['관측소코드'] and key(x) < key(r)
            and not ops.get(x['순차번호'], {}).get('not_created_reason', '').startswith('승인 취소')]
    prev.sort(key=lambda x: (x['승인년월일시분'][:10], int(x['순차번호'])))
    same = [x for x in prev if x['방류시작시간'] == r['방류시작시간']]
    rule = 'RV-1 방류시작시간이 같은 가장 늦은 앞 승인'
    if not same:
        day = P(r['승인년월일시분'][:10] + ' 00:00')
        same = [x for x in prev if P(x['방류시작시간']) and P(x['방류시작시간']) <= day + timedelta(days=1) and (P(x['방류종료시간']) >= day - timedelta(days=1) if P(x['방류종료시간']) else P(x['방류시작시간']) >= day - timedelta(days=15))]
        rule = 'RV-2 방류 기간이 변경 승인일과 겹치는 가장 늦은 앞 승인'
    if same:
        rel.append({'subject': a, 'relation': 'revises', 'object': 'APR:' + same[-1]['순차번호'], 'rule': rule.split()[0], 'origin': 'derived', 'note': rule})
        n_rev += 1
    else:
        todo.append(a)
changes.append(('2', '관계 revises(변경함)를 더함', '%d건 이음, 잇지 못한 것 %d건%s' % (n_rev, len(todo), (': ' + ', '.join(todo)) if todo else ''), 'E09-10'))

# 3. 조문 본문
docs = {r['sourceLocator']: r['text'] for r in rd('kgv5_documents.csv')}
loc = {p['entity_id']: p['value'] for p in prop if p['property'] == 'sourceLocator'}
n_doc = 0
for e in ent:
    k = loc.get(e['entity_id'], '').replace('별표3', '별표 3')
    if e['class'] == 'EvidenceSource' and e['entity_id'].startswith('EVI:LAW') and (k in docs or loc.get(e['entity_id']) in docs):
        prop.append({'entity_id': e['entity_id'], 'property': 'articleText', 'value': docs.get(k) or docs[loc[e['entity_id']]], 'datatype': 'string'})
        n_doc += 1
changes.append(('3', '근거 출처(규정)에 속성 articleText(본문)를 더함', '%d건' % n_doc, 'E06-02, E06-03, E06-04, E06-05, E06-06, E06-09, E11-09'))

# 4. 관측값이 있는 곳
COL = {'수위': ('DATA1_수위(EL.m)', 'EL.m'), '저수량': ('DATA2_저수량(MCM)', '백만㎥'), '강우량': ('DATA3_강우량(mm)', 'mm'), '유입량': ('DATA4_유입량(CMS)', '㎥/s'),
       '총방류량': ('DATA6_총방류량(CMS)', '㎥/s'), '저수율': ('DATA7_저수율(%)', '%')}
FILES = ('kwater_mywater_hydr_H_wide.csv.gz', 'kwater_mywater_hydr_H_aligned_wide.csv.gz', 'kwater_mywater_hydr_H_update_20261130.csv.gz')
rng = {}
for f in FILES:
    for r in csv.DictReader(gzip.open(os.path.join(N, f), 'rt', encoding='utf-8-sig')):
        if r['DAM_CD'] in CODE:
            s = r['SDATE_raw']; t = datetime(int(s[:4]), int(s[4:6]), int(s[6:8])) + timedelta(hours=int(s[8:10]))
            for v, (c, _) in COL.items():
                if r[c] != '':
                    a, b = rng.get((r['DAM_CD'], v), (t, t)); rng[(r['DAM_CD'], v)] = (min(a, t), max(b, t))
vt = {p['entity_id']: p['value'] for p in prop if p['property'] == 'variableType'}
sc = {p['entity_id']: p['value'] for p in prop if p['property'] == 'stationCode'}
n_h = 0
for h in [e['entity_id'] for e in ent if e['class'] == 'HydrometeorologicalState']:
    c, u = COL[vt[h]]; a, b = rng[(sc[h], vt[h])]
    for k, v, dt in (('valueUnit', u, 'string'), ('timeResolution', '1시간', 'string'), ('observedFrom', a.strftime('%Y-%m-%dT%H:%M'), 'datetime'), ('observedTo', b.strftime('%Y-%m-%dT%H:%M'), 'datetime'),
                     ('observationStore', '; '.join(FILES), 'string'), ('observationColumn', 'DAM_CD=%s, 시각 SDATE_raw(YYYYMMDDHH, 01~24), 값 %s' % (sc[h], c), 'string')):
        prop.append({'entity_id': h, 'property': k, 'value': v, 'datatype': dt})
    n_h += 1
changes.append(('4', '온톨로지에 개념 Observation(observationTime, observedValue)을 더하고, 측정 변수에 값이 있는 곳과 단위·기간을 적음', '측정 변수 %d건. 관측값 자체는 파일에 둠' % n_h,
                '유형 1~4, 7, 10과 새 유형의 73문항'))


def wr(name, rows, cols):
    w = csv.DictWriter(open(os.path.join(N, 'kgv6_%s.csv' % name), 'w', newline='', encoding='utf-8-sig'), fieldnames=cols); w.writeheader(); w.writerows(rows)


wr('entities', ent, list(ent[0].keys())); wr('properties', prop, ['entity_id', 'property', 'value', 'datatype']); wr('relations', rel, list(rel[0].keys()))
w = csv.writer(open(os.path.join(N, 'kgv6_changes.csv'), 'w', newline='', encoding='utf-8-sig'))
w.writerow(['번호', '보완', '규모', '이 빈 곳을 드러낸 질문(평가 자료 1차)']); w.writerows(changes)
import collections
print('개체', len(ent), '속성', len(prop), '관계', dict(collections.Counter(r['relation'] for r in rel)))
for c in changes:
    print(c)
for r in rel:
    if r['relation'] == 'revises':
        print(r['subject'], '→', r['object'], r['rule'])
