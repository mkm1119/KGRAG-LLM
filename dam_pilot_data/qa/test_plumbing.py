#!/usr/bin/env python3
"""두 구조의 배관 점검. LLM을 부르지 않고, 미리 적어 둔 출력을 차례로 돌려주는 가짜 LLM으로 돌린다.
확인하는 것은 코드 쪽이다(입력 확인, 조회, 근거 묶음, 도구 실행, 호출 검증과 거부, 답변의 출처·숫자 대조).
LLM이 의도나 도구를 제대로 고르는지는 여기서 알 수 없다. 이 결과를 시스템의 성능으로 쓰지 말 것.
기존 구조는 Neo4j 대신, 같은 KG CSV에서 다섯 템플릿과 같은 결과를 돌려주는 대역으로 점검한다.
사용: python3 qa/test_plumbing.py
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agent as A
import baseline as B
import tools as T

J = lambda **k: json.dumps(k, ensure_ascii=False)


def scripted(outs):
    it = iter(outs)

    def llm(msgs, **kw):
        return next(it)
    return llm


CASES = [
    ('긴 기간의 집계(시연에서 실패한 질문)', '충주댐에서 2010~2020년에 하루 수위 변동이 2m 이상인 날이 몇 건이야?', [
        J(dams=['충주댐'], items=['수위']),
        J(thought='댐을 찾는다', tool='resolve', args={'name': '충주댐'}),
        J(thought='일 단위 변동폭', tool='measure', args={'hms': 'HMS:1003110:수위', 'start': '2010-01-01', 'end': '2020-12-31', 'every': 'day', 'agg': ['range'],
                                                    'having': {'agg': 'range', 'op': '>=', 'value': 2}}),
        J(thought='끝', finish=True),
        '**근거**\n- 2010-08-01부터 2020-12-31까지 자료가 있는 날 3806개 가운데 하루 수위 변동폭이 2 m 이상인 날은 35개(코드가 계산한 값) [CALC:2]\n\n**판단**\n35건입니다. (근거: [CALC:2])'],
     'answered'),
    ('호출이 거부되면 고쳐서 다시 부름', '2020년 8월 충주댐 방류 승인은 몇 건이야?', [
        J(dams=['충주댐'], items=['방류 승인']),
        J(thought='댐', tool='resolve', args={'name': '충주'}),
        J(thought='승인 조회', tool='kg_find', args={'class': 'Approval', 'where': [['approvalDate', '>=', '2020-08-01']], 'related': [['concernsDam', 'DAM:1003110']]}),
        J(thought='속성 이름을 고친다', tool='kg_find', args={'class': 'Approval', 'where': [['approvalTime', '>=', '2020-08-01'], ['approvalTime', '<', '2020-09-01']],
                                                      'related': [['concernsDam', 'DAM:1003110']]}),
        J(thought='끝', finish=True),
        '**근거**\n- 2020년 8월 충주댐 방류 승인은 3개(코드가 센 값) [CALC:3]: [APR:3412], [APR:3519], [APR:3647]\n\n**판단**\n3건입니다. (근거: [CALC:3])'],
     'answered'),
    ('현재 수위와 제한수위의 차이는 calc로', '충주댐 현재 수위가 제한수위보다 높아?', [
        J(dams=['충주댐'], items=['수위', '제한수위']),
        J(thought='댐', tool='resolve', args={'name': '충주댐'}),
        J(thought='가장 최근 시각의 수위', tool='measure', args={'hms': 'HMS:1003110:수위', 'at': '2026-09-28T23:00'}),
        J(thought='차이', tool='calc', args={'expr': '138.0 - 999.9', 'unit': 'm'}),      # 관찰에 없는 숫자: 거부되어야 한다
        J(thought='끝', finish=True),
        '**근거**\n- 저장된 가장 최근 시각의 수위는 관찰의 값과 같음 [MEA:1003110:2026092823]\n- 홍수기 제한수위 [CRI:CR-02]\n\n**판단**\n차이는 계산된 값이 없음. (근거: [MEA:1003110:2026092823], [CRI:CR-02])'],
     'answered'),
    ('KG에 없는 댐은 거절', '팔당댐 지금 수위 알려줘', [
        J(dams=['팔당댐'], items=['수위']),
        J(thought='댐', tool='resolve', args={'name': '팔당댐'}),
        J(thought='KG에 없음', decline='팔당댐은 KG에 없는 댐임(있는 댐: 충주댐, 소양강댐, 횡성댐, 광동댐)')],
     'declined'),
    ('답변이 숫자를 바꾸면 다시 쓰게 하고, 또 틀리면 관찰을 그대로 제시', '2020년 8월 2일 하루 동안 충주댐 수위가 얼마나 올랐어?', [
        J(dams=['충주댐'], items=['수위']),
        J(thought='댐', tool='resolve', args={'name': '충주댐'}),
        J(thought='그날의 처음, 마지막, 변동폭', tool='measure', args={'hms': 'HMS:1003110:수위', 'start': '2020-08-02', 'end': '2020-08-02', 'every': 'day', 'agg': ['first', 'last', 'range']}),
        J(thought='끝', finish=True),
        '**근거**\n- 136.32 EL.m에서 140.13 EL.m [CALC:2:2020-08-02]\n\n**판단**\n3.91 m 올랐습니다. (근거: [CALC:2:2020-08-02])',
        '**근거**\n- 136.32 EL.m에서 140.13 EL.m [CALC:2:2020-08-02]\n\n**판단**\n약 4.2 m 올랐습니다. (근거: [CALC:9])'],
     'fallback'),
    ('KG에 같은 이름이 없는 항목은 코드가 답 앞에 알림', '충주댐 계획홍수위가 얼마야?', [
        J(dams=['충주댐'], items=['계획홍수위']),
        J(thought='댐', tool='resolve', args={'name': '충주댐'}),
        J(thought='끝', finish=True),
        '**근거**\n- 충주댐의 홍수기 제한수위는 138.0 EL.m [CRI:CR-02]\n\n**판단**\n계획홍수위는 자료에 없음. (근거: [CRI:CR-02])'],
     'answered'),
    ('운영행위의 시각으로 측정값을 읽음(at_id). 다른 승인의 시각을 붙이면 짝 대조에 걸림', '2020년 8월 충주댐 운영행위 때의 수위는?', [
        J(dams=['충주댐'], items=['운영행위', '수위']),
        J(thought='댐', tool='resolve', args={'name': '충주댐'}),
        J(thought='운영행위', tool='kg_find', args={'class': 'Operation', 'where': [['operationTime', '>=', '2020-08-01'], ['operationTime', '<', '2020-09-01']], 'related': [['performedOnDam', 'DAM:1003110']]}),
        J(thought='그 시각의 수위', tool='measure', args={'hms': 'HMS:1003110:수위', 'at_id': 'OPR:3412:1'}),
        J(thought='끝', finish=True),
        '**근거**\n- 운영행위 시각 06:00 [OPR:3412:1]\n- 수위 139.55 EL.m [MEA:1003110:2020080218]\n\n**판단**\n139.55 EL.m (근거: [MEA:1003110:2020080218])',
        '**근거**\n- 운영행위 시각 2020-08-02 18:00 [OPR:3412:1]\n- 수위 139.55 EL.m [MEA:1003110:2020080218]\n\n**판단**\n139.55 EL.m (근거: [MEA:1003110:2020080218])'],
     'answered'),
]

def fake_cypher(query, **p):
    """Neo4j 대역: KG CSV에서 baseline의 다섯 템플릿과 같은 열을 돌려준다."""
    k = T.kg(); dam = next((e for e in k.ent.values() if e['class'] == 'Dam' and e['props'].get('damName') == p.get('dam')), None)
    if query == B.Q_STATE:
        return sorted(({'id': e['id'], 'var': e['props']['variableType'], 'code': e['props']['stationCode']} for _, _, e in k.neighbors(dam['id'], 'hasHydrometeorologicalState')), key=lambda r: r['var'])
    if query == B.Q_CRI:
        return [{'id': e['id'], 'type': e['props']['criterionType'], 'value': e['props']['criterionValue'], 'unit': e['props']['unit']} for _, _, e in k.neighbors(dam['id'], 'appliesToDam')]
    if query == B.Q_EVI:
        return sorted(({'ev': e['id'], 'title': e['props']['sourceTitle'], 'type': e['props']['sourceType'], 'locator': e['props']['sourceLocator']}
                       for d, r, e in k.neighbors(p['id'], 'supportedBy') if d == '->'), key=lambda r: r['ev'])
    if query == B.Q_APPS:
        hit, _ = k.find('Approval', [['approvalTime', '>=', p['s']], ['approvalTime', '<', p['e']]], [['concernsDam', dam['id']]], 1000)
        return [{'approval': e['id'], 'date': e['props']['approvalTime'], 'content': e['props']['approvalContent']} for e in hit]
    if query == B.Q_OPS:
        hit, _ = k.find('Operation', [['operationTime', '>=', p['s'][:16]], ['operationTime', '<', p['e'][:16]]], [['performedOnDam', dam['id']]], 1000)
        out = []
        for e in hit:
            aps = [x['id'] for d, r, x in k.neighbors(e['id'], 'authorizes')] or [None]
            out += [{'op': e['id'], 'type': e['props']['operationType'], 'time': e['props']['operationTime'], 'approval': a} for a in sorted(aps, key=str)]
        return out
    raise ValueError('모르는 템플릿')


BASE = [
    ('기존: 승인, 운영행위, 운영 시각의 상태', '2020년 8월 충주댐 방류 승인과 운영행위, 그때의 수문 상태를 알려줘.',
     [J(intent=['CQ2', 'CQ3', 'CQ4'], dam='충주댐', period={'start': '2020-08-01', 'end': '2020-08-31'}), '(답변 자리)'], 'answered',
     ['[APR:3412]', '[APR:3647]', '[OPR:3412:1]', '[MEA:1003110:2020080218]']),
    ('기존: 현재 상태와 운영기준과 출처', '충주댐 현재 수위가 제한수위보다 높아? 근거도.',
     [J(intent=['CQ1', 'CQ5', 'CQ6'], dam='충주', period='전체'), '(답변 자리)'], 'answered', ['[MEA:1003110:2026092823]', '[CRI:CR-02]', '[EVI:LAW:별표3]']),
    ('기존: 긴 기간은 처음·마지막·최대·최소 행만', '충주댐 2020년 수위 알려줘',
     [J(intent=['CQ2'], dam='충주댐', period={'start': '2020-01-01', 'end': '2020-12-31'}), '(답변 자리)'], 'answered', ['수위 최대 행', '전부 싣지 않고']),
    ('기존: 범위 밖의 댐은 질의 불가', '팔당댐의 현재 수위는?', [J(intent=[], reason='목록 밖의 댐'), '(답변 자리)'], 'refused', ['질의 불가: 목록 밖의 댐']),
    ('기존: 입력 확인에서 걸림(의도 밖, 날짜 형식)', '충주댐 내일 수위는?', [J(intent=['CQ2'], dam='충주댐', period={'at': '내일'}), '(답변 자리)'], 'refused', ['시점 형식 오류']),
]

fail = 0
for title, q, outs, want, must in BASE:
    tr = B.run(q, llm=scripted(outs), cy=fake_cypher)
    miss = [m for m in must if m not in tr['bundle']]
    print('=' * 100); print('[%s] %s' % (title, q)); print('  상태:', tr['status'], '| LLM %d회 | 근거 묶음 %d자' % (tr['llm_calls'], len(tr['bundle'])))
    if tr['status'] != want or miss:
        fail += 1; print('  !! 기대와 다름. 상태 %s, 근거 묶음에 없는 것 %s' % (tr['status'], miss))

for title, q, outs, want in CASES:
    tr = A.run(q, llm=scripted(outs))
    print('=' * 100); print('[%s] %s' % (title, q))
    for s in tr['steps']:
        if s.get('tool'):
            print('  호출 %s %s -> %s' % (s['tool'], json.dumps(s['args'], ensure_ascii=False)[:110], '실행' if s['ok'] else s['observation'][:120]))
    print('  상태:', tr['status'], '| 도구 %d회, LLM %d회' % (tr['tool_calls'], tr['llm_calls']))
    if tr.get('verify'):
        print('  검증:', json.dumps(tr['verify'], ensure_ascii=False))
    print('  용어 대조에서 없는 것:', (tr.get('terms') or {}).get('missing'))
    print('  답:', (tr.get('answer') or tr.get('reason') or '')[:260].replace('\n', ' / '))
    if want and tr['status'] != want:
        fail += 1; print('  !! 기대한 상태 %s와 다름' % want)
print('=' * 100); print('배관 점검 %d건(기존 %d, 개선 %d), 기대와 다른 것 %d건' % (len(BASE) + len(CASES), len(BASE), len(CASES), fail)); sys.exit(1 if fail else 0)
