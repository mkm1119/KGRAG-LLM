#!/usr/bin/env python3
"""행위(Action) 층을 만든다. 기존 KG(kgv4_entities/properties/relations.csv)는 건드리지 않고, 같은 형식의 파일 세 개를 따로 쓴다.
정의는 qa/actions/ACTION_DEFINITION.md. 구축 순서는 도구 KG의 순서(특성 정리 → 스키마 → 채우기 → 검증. Ding 외, 2025)를 따른다.

 더하는 클래스  Action (행위 6개)
 더하는 관계    readsVariable (Action → HydrometeorologicalState)   이 행위가 읽을 수 있는 측정 변수
                searchesSource (Action → EvidenceSource)            이 행위가 찾는 문서
                requiresOutputOf (Action → Action)                  앞선 행위의 출력을 입력으로 받음
 더하는 속성    Action: actionName, actionType, output, inputSchema, precondition, tool, needsDam, available, timeEntityClass
                HydrometeorologicalState: unit, dataStart, dataEnd, allowedAggregation   (측정자료 저장소에서 읽어 채움)
                                          liveSource  (저장소가 끝난 뒤의 값을 이어 받는 자료원. 제공 기간의 시작은 검증한 dataStart로 둔다)
                Approval: releaseStartTime, requestedDischarge                           (approvalContent를 나눔. 규칙 MR-APR-SPLIT)
 더하는 개체    EvidenceSource: 받아 둔 규정·법령 원문 12건 (조문은 kgv4_law_articles.csv, build_law_articles.py)
출력: 03_normalized/kgv4_action_entities.csv, kgv4_action_properties.csv, kgv4_action_relations.csv
사용: python3 scripts/build_action_kg.py
"""
import csv, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); N = os.path.join(HERE, '..', '03_normalized')
sys.path.insert(0, HERE)
import measurement_store as M
import build_law_articles as L

rows = lambda name: list(csv.DictReader(open(os.path.join(N, name), encoding='utf-8-sig')))
J = lambda o: json.dumps(o, ensure_ascii=False)

# ---- 1. 특성 정리: 행위 6개 (ACTION_DEFINITION.md의 표 2)
ACTIONS = [
    ('A1', '저장 측정값 읽기', '조회', '지정한 시각의 측정값, 단위, 출처 번호 [MEA:관측소코드:시각]',
     {'var': ['<변수 이름>'], 'at': ['<시각>', '...'], 'at_entity': '<승인 또는 운영행위의 출처 번호(at 대신)>', 'start': '<시작(at 대신)>', 'end': '<끝>'},
     '시각이 그 변수의 저장 기간 안에 있을 것. 기간으로 읽을 때는 120행까지', 'measure', True, True, 'Approval,Operation'),
    ('A2', '실시간 측정값 읽기', '조회', '자료원에서 지금 받아 온 가장 최근 관측값, 관측 시각, 출처 번호 [RT:관측소코드:시각]',
     {'var': ['<변수 이름>']},
     '질문이 지금의 값을 물을 것(과정 1의 의도에 현재 상태가 있을 것)', 'realtime', True, True, ''),
    ('A3', '기간 집계', '계산', '기간의 합계·평균·최대·최소·변동폭, 계산 표시 [CALC:번호]',
     {'var': '<변수 이름>', 'start': '<시작>', 'end': '<끝>', 'start_entity': '<승인 또는 운영행위의 출처 번호(start 대신)>', 'hours': '<start_entity부터의 시간 수>', 'agg': ['<min|max|mean|sum|range|first|last>']},
     '기간이 그 변수의 저장 기간과 겹칠 것. 계산 종류가 그 변수에 허용된 것일 것', 'measure', True, True, 'Approval,Operation'),
    ('A4', '묶음 세기와 찾기', '계산', '날·달·해 단위 묶음의 계산값, 조건에 맞는 묶음의 수, 가장 큰(작은) 묶음, 계산 표시',
     {'var': '<변수 이름>', 'start': '<시작>', 'end': '<끝>', 'every': '<day|month|year>', 'agg': ['<min|max|mean|sum|range|first|last>'],
      'having': {'agg': '<계산>', 'op': '<>=|>|<=|<>', 'value': '<숫자>'}, 'order': {'agg': '<계산>', 'desc': True}, 'limit': '<개수>'},
     'A3과 같음', 'measure', True, True, ''),
    ('A5', '값의 계산', '계산', '사칙연산의 결과, 계산 표시 [CALC:번호]',
     {'expr': '<숫자와 + - * / 괄호>', 'unit': '<단위(생략 가능)>'},
     '식의 숫자가 근거 묶음, 앞선 행위의 결과, 질문에 있는 값일 것', 'calc', False, True, ''),
    ('A6', '규정 조문 검색', '조회', '조문 원문, 조항, 출처 번호 [LAW:문서:조]',
     {'query': '<찾을 내용>'},
     '문서 저장소에 있는 규정·법령일 것', 'law_search', False, True, ''),
]
AGG_ALL = 'min,max,mean,range,first,last,count'      # 합계(sum)는 강우량에만 허용한다


def main():
    E, P, R = [], [], []
    ent = {r['entity_id']: r for r in rows('kgv4_entities.csv')}
    # ---- 2~3. 스키마에 맞춰 채우기
    for aid, name, typ, out, schema, pre, tool, needs_dam, avail, tcls in ACTIONS:
        i = 'ACT:' + aid; E.append((i, 'Action', name))
        for k, v, dt in (('actionName', name, 'string'), ('actionType', typ, 'string'), ('output', out, 'string'), ('inputSchema', J(schema), 'json'),
                         ('precondition', pre, 'string'), ('tool', tool, 'string'), ('needsDam', str(needs_dam).lower(), 'boolean'),
                         ('available', str(avail).lower(), 'boolean'), ('timeEntityClass', tcls, 'string')):
            P.append((i, k, v, dt, 'MR-ACT-DEF', '행위 정의표'))
    P.append(('ACT:A2', 'servesIntent', 'CQ1', 'string', 'MR-ACT-DEF', '질문이 현재 상태를 묻는 것으로 해석되면(과정 1의 의도) 코드가 이 행위를 실행한다'))
    P.append(('ACT:A2', 'dataSource', '공공데이터포털 한국수자원공사_수문 운영 정보(hourlist) 또는 K-water MyWater(getHydr)', 'string', 'MR-ACT-DEF', 'qa/realtime.py'))
    P.append(('ACT:A2', 'fieldMap', J({'수위': 'lowlevel', '저수량': 'rsvwtqy', '강우량': 'rf', '유입량': 'inflowqy', '총방류량': 'totdcwtrqy', '저수율': 'rsvwtrt'}), 'json', 'MR-ACT-DEF', '수문 운영 정보 API의 응답 항목 이름'))
    st = M.Store()
    for e in ent.values():
        if e['class'] == 'HydrometeorologicalState':
            code, var = e['entity_id'].split(':')[1:3]; lo, hi = st.range(code)
            for k, v, dt in (('unit', M.UNITS[var], 'string'), ('dataStart', lo.strftime('%Y-%m-%dT%H:%M'), 'datetime'), ('dataEnd', hi.strftime('%Y-%m-%dT%H:%M'), 'datetime'),
                             ('allowedAggregation', AGG_ALL + (',sum' if var == '강우량' else ''), 'string'),
                             ('liveSource', '공공데이터포털 한국수자원공사_수문 운영 정보(hourlist)', 'string')):
                P.append((e['entity_id'], k, v, dt, 'MR-HMS-META', '측정자료 저장소의 범위와 변수 사전'))
            for aid in ('A1', 'A2', 'A3', 'A4'):
                R.append(('ACT:' + aid, 'readsVariable', e['entity_id'], 'MR-ACT-VAR', 'constructed', ''))
    for r in rows('kgv4_properties.csv'):                 # 승인 내용을 나눈다
        if r['property'] == 'approvalContent':
            m = re.match(r'방류시작 (\d{4}-\d\d-\d\d \d\d:\d\d); 접수방류량 ([\d.]+)㎥/s', r['value'])
            if not m:
                raise ValueError('승인 내용을 나눌 수 없음: %s %s' % (r['entity_id'], r['value']))
            P.append((r['entity_id'], 'releaseStartTime', m.group(1).replace(' ', 'T'), 'datetime', 'MR-APR-SPLIT', 'approvalContent의 방류시작'))
            P.append((r['entity_id'], 'requestedDischarge', m.group(2), 'number', 'MR-APR-SPLIT', 'approvalContent의 접수방류량(㎥/s)'))
    for d in L.DOCS:                                      # 규정·법령 원문의 출처 개체
        i = 'EVI:LAW:' + d['key']; E.append((i, 'EvidenceSource', d['title']))
        for k, v in (('sourceTitle', d['title']), ('sourceType', d['type']), ('sourceLocator', d['file'])):
            P.append((i, k, v, 'string', 'MR-EVI-LAW', '01_raw/Law의 원문'))
        R.append(('ACT:A6', 'searchesSource', i, 'MR-ACT-SRC', 'constructed', ''))
    R.append(('ACT:A6', 'searchesSource', 'EVI:LAW:별표3', 'MR-ACT-SRC', 'constructed', '기존 KG의 출처 개체'))
    for aid in ('A1', 'A2', 'A3', 'A4'):
        R.append(('ACT:A5', 'requiresOutputOf', 'ACT:' + aid, 'MR-ACT-DEP', 'constructed', '앞선 행위의 출력을 식의 숫자로 받을 수 있음'))

    def write(name, head, data):
        with open(os.path.join(N, name), 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f); w.writerow(head); w.writerows(data)
    write('kgv4_action_entities.csv', ['entity_id', 'class', 'label'], E)
    write('kgv4_action_properties.csv', ['entity_id', 'property', 'value', 'datatype', 'rule', 'note'], P)
    write('kgv4_action_relations.csv', ['subject', 'relation', 'object', 'rule', 'origin', 'note'], R)
    print('행위 층: 개체 %d개(행위 %d, 출처 %d), 속성 %d개, 관계 %d개' % (len(E), len(ACTIONS), len(E) - len(ACTIONS), len(P), len(R)))


if __name__ == '__main__':
    main()
