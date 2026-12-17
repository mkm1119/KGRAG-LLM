#!/usr/bin/env python3
"""step12_agent.py의 배관 점검. LLM을 부르지 않고, 미리 적어 둔 출력을 차례로 돌려주는 가짜 LLM으로 돌린다.
확인하는 것은 코드 쪽(도구 실행, 호출 검증과 거부, 관찰 전달, 답변의 출처·숫자 대조, 다시 쓰기, 관찰 그대로 제시)이다.
LLM이 도구를 제대로 고르는지는 여기서 알 수 없다. 이 결과를 시스템의 성능으로 쓰지 말 것.
사용: python3 scripts/test_step12_agent.py
"""
import importlib.util, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('step12', os.path.join(HERE, 'step12_agent.py')); A = importlib.util.module_from_spec(_s); _s.loader.exec_module(A)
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

fail = 0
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
print('=' * 100); print('배관 점검 %d건, 기대와 다른 것 %d건' % (len(CASES), fail)); sys.exit(1 if fail else 0)
