#!/usr/bin/env python3
"""랩미팅 자료(2026.12.18): 기존 구조의 검증·평가와 도구 호출·행위 KG를 이용한 개선.
흐름: 평가 세트 → 기존 구조 검증·평가 → 한계 → 개선 방향 → 개선한 부분의 방법 → 개선한 구조 → 검증·평가와 결과 비교.
10판(예시를 모두 에이전트가 도구를 불러 답한 것으로 바꿈). 수치는 qa/records/20261218_eval180/의 기록에서 8개 파트 160문항만 센 것이다(다시 읽어 고친 판정).
그림은 build_agent_figs_1218_v3.py의 k1~k6과 build_agent_figs_1218.py의 g6. 12/04 자료처럼 그림은 간단한 틀과 실제 예로, 글은 그림마다 서너 줄로 둔다. 서식은 12/04 자료(build_labmeeting_sysvalidation_1204_v19.py)와 같다.
사용: python3 build_labmeeting_agent_1218.py <출력.docx>"""
import os, sys
_d = os.path.dirname(os.path.abspath(__file__))
_p = os.path.join(_d, 'build_labmeeting_kgvalidation_1120.py')
_s = open(_p, encoding='utf-8').read()
exec(compile(_s[:_s.index('# ------------------------------------------------------------------ 사실: KG 크기와 검사 결과')], _p, 'exec'))
import struct


def png_size(p):
    with open(p, 'rb') as f:
        b = f.read(24)
    return struct.unpack('>II', b[16:24])


FIGD = os.path.join(_d, '..', '..', 'lab_meeting', 'agent_figs')
_fn = [0]; _tn = [0]


def IMG(key, cap):
    p = os.path.join(FIGD, key + '.png'); w, h = png_size(p)
    _fn[0] += 1
    add(L.image(key, p, w, h, key)); add(L.caption('그림 %d. %s' % (_fn[0], cap)))


def TBL(cap, rows, widths):
    _tn[0] += 1
    add(label(cite('표 %d. %s' % (_tn[0], cap)))); tbl(rows, widths)


REFS = {
    'KO': 'Kong, L., Arampatzakis, V., Sevetlidis, V. 외(2026), "HeriKGQA: Grounded Knowledge-Graph Question Answering over Cultural Heritage Sensor Data", arXiv:2611.15904',
    'ZH': 'Zhai, M., Zeng, Q., Qiu, R. 외(2026), "WaterRAG: A Multiagent Retrieval-Augmented Generation Framework to Support Water Industry Transitions to Net-Zero", Environmental Science & Technology, Vol. 60, pp. 11529-11541',
    'YA': 'Yao, S., Zhao, J., Yu, D. 외(2023), "ReAct: Synergizing Reasoning and Acting in Language Models", ICLR 2023, arXiv:2210.03629',
    'GA': 'Gao, L., Madaan, A., Zhou, S. 외(2023), "PAL: Program-aided Language Models", ICML 2023, arXiv:2211.10435',
    'WC': 'Vickneswaran, K., Garcia Andarcia, M., Retief, H. 외(2026), "WaterCopilot: An AI-Driven Virtual Assistant for Water Management", arXiv:2601.08559',
    'DA': 'Davletiyarov, B., Khan, J. A., Bartolini, A.(2026), "Symbolic Separation: Grounding Deep Agents in Knowledge Graphs for Trustworthy Operational Data Analytics", arXiv:2609.17107',
    'DI': 'Ding, K., Yu, J., Huang, J. 외(2025), "SciToolAgent: A Knowledge Graph-Driven Scientific Agent for Multi-Tool Integration", arXiv:2507.20280',
}

# ================================================================== 표지·요약
add(title('기존 구조의 검증·평가와 도구 호출·행위 KG를 이용한 개선', '').replace('<w:br/><w:t xml:space="preserve"></w:t>', ''))
add(dateline('2026.12.18. · 문경민'))
add(h1('요약'))
add(table([[a, cite(b)] for a, b in [
    ('지난주', '· 전체 시스템을 검증하는 방법을 정하였다. LLM으로 평가 자료를 만들고, LLM이 시스템의 답을 정답과 비교하며, 평가지표는 정확도이다.'),
    ('이번 주', '① 정한 방법으로 기존 구조를 검증하였다. 평가 세트 160문항 가운데 96문항이 정답이었다(60.0%).\n'
                '② 틀린 답에서 한계를 찾았다. 계산을 못 하고, 정해 둔 경로 밖의 조회를 못 하고, 자료가 부족하였다(규정 조문).\n'
                '③ 개선 방법으로 도구 호출을 더하고, 부를 수 있는 도구와 그 제약을 KG에 정의하였다(행위 KG) {YA,DI,DA}.\n'
                '④ 개선한 구조를 같은 평가 세트로 검증하였다. 140문항이 정답이었고(87.5%), 기존 구조가 맞힌 문항은 모두 맞혔다.'),
    ('다음 주', '· 남은 오답의 절반을 차지하는 질문 해석 단계를 개선한다.\n'
                '· 측정값을 API로 읽는 도구를 평가에 넣는다.')]], [1300, 8672], header=False, firstcol=True, sz=22))

# ================================================================== 1
add(h1('1. 기존 구조의 평가 방법', pagebreak=True))
add(label('평가 세트'))
IMG('e1', '평가 세트를 만드는 방법: 파트 1~4의 문항이 만들어지는 실제 예')
IMG('e2', '평가 세트를 만드는 방법: 파트 5~8의 문항이 만들어지는 실제 예')
lis('문항마다 ① LLM이 질문과 계산 조건을 쓰고, ② 코드가 원자료에서 조건에 맞는 값을 찾아, ③ 계산한 것이 정답이다. 노란 칸이 계산에 쓰인 값이다.',
    '파트는 질문에 답하는 데 필요한 일로 나누었다. 한 시각의 값 읽기(1), 기간의 값 더하기(2), 두 값의 차이(3), 조건에 맞는 날 세기(4), 승인 기록 세기(5), 조문 찾기(6), 승인과 측정자료 잇기(7), 자료가 없음을 알기(8).',
    '이렇게 질문 160개(8개 파트 × 20개)를 만들었고 연구자가 검토하였다. 정답을 만드는 데 질의응답 시스템은 쓰지 않았다 {KO}.')
add(label('기존 구조와 검증'))
IMG('k1', '기존 구조와 검증하는 방법, 예')
lis('기존 구조: 질문의 의도를 분류하고, 의도마다 정해 둔 경로로 KG와 저장소를 조회하여, 조회한 근거만으로 답한다.',
    '검증: LLM에 질문, 정답, 기존 구조의 답을 주고 판정 기준에 따라 정답과 오답으로 판정하게 한다. 자료에 없는 것을 묻는 질문은 거절하면 정답이다 {KO}.',
    '정답의 숫자가 답에 들어 있는지를 코드로도 대조하여, LLM의 판정과 어긋나는 문항을 다시 확인하였다.')

# ================================================================== 2
add(h1('2. 기존 구조의 결과와 한계'))
add(label('결과'))
IMG('k2', '기존 구조의 파트별 정답 수(파트마다 20문항)')
lis('160문항 가운데 96문항이 정답이었다(정확도 60.0%).',
    '한 시각의 값을 읽는 질문과 자료에 없는 것을 거절하는 질문은 거의 다 맞혔다. 계산이 필요한 질문, 두 자료를 이어야 하는 질문, 규정을 묻는 질문에서 틀렸다.')
add(label('한계'))
IMG('k3', '틀린 답에서 찾은 기존 구조의 한계와 예')
lis('① 계산을 못 한다. 한 달의 시간값 744개가 LLM의 입력 한도 때문에 근거에 다 실리지 않는다.',
    '② 정해 둔 경로 밖의 조회를 못 한다. 승인 기록은 찾지만 그 방류 시작 시각의 측정값을 읽는 경로가 없다.',
    '③ 자료가 부족하다. 규정 조문이 KG와 저장소에 들어 있지 않다(규정 파트 20문항 가운데 15문항 오답).',
    '④ 질문을 잘못 읽는다. "2017년 8월"을 8월 1일 하루로 읽는다. 의도 분류 단계의 문제이다.')

# ================================================================== 3
add(h1('3. 개선 방법: 도구 호출과 행위 KG'))
TBL('한계와 개선 방법', [['한계', '개선 방법', '문헌'],
     ['① 계산을 못 함', '계산을 LLM이 아니라 코드(도구)가 한다', '{KO}, {GA}'],
     ['② 정해 둔 경로 밖의 조회를 못 함', 'LLM이 필요한 도구를 골라 부른다(도구 호출)', '{YA}'],
     ['③ 자료가 부족함', '규정 조문을 저장소에 넣어 검색 도구로 찾는다', '{WC}'],
     ['④ 질문을 잘못 읽음', '이번 범위에 넣지 않음(다음 주)', '-'],
     ['도구를 부를 때 LLM의 환각과 혼란', '부를 수 있는 도구와 제약을 KG에 정의하고 실행 전에 대조한다(행위 KG)', '{DI}, {DA}']],
    [3300, 5372, 1300])
IMG('k4', '개선한 구조와 실제 실행의 예')
lis('기존 구조의 과정은 바꾸지 않고, 답변 앞에 행위 호출 단계를 더하였다. 행위는 LLM이 부를 수 있는 도구이다.',
    '행위 KG를 적용한 이유: LLM이 도구를 부를 때 없는 변수나 기간을 지어내거나(환각) 어떤 도구를 써야 할지 혼란스러워하는 것을 줄이기 위해서이다 {DI,DA}.',
    'LLM이 근거를 보고 필요한 행위를 요청하면, 코드가 행위 KG와 대조한 뒤 실행하고 결과를 근거에 더한다.',
    '예의 첫째 줄은 계산 행위(A3)를, 둘째 줄은 규정 조문을 찾는 행위(A6)를 부른 경우이다.')
IMG('a1', '행위 6개의 역할과 작동(실제 실행 기록)')
lis('행위는 조회 3개(A1, A2, A6)와 계산 3개(A3, A4, A5)이다. LLM은 입력만 정하고, 값을 읽고 계산하는 일은 모두 코드가 한다.',
    '출력은 출처 번호와 함께 근거에 더해지고, LLM은 그 값을 옮겨 답한다.')
IMG('k7', '기존 온톨로지와 KG에 더한 행위 층과 호출이 KG를 지나는 예')
lis('온톨로지에 행위 클래스 1개와 관계 3개를 더하고, KG에 행위 개체 6개를 채웠다. 기존 클래스와 개체는 바꾸지 않았다.',
    '예: 코드는 요청된 행위에서 "읽는 변수" 관계를 따라가 변수 개체를 찾고, 개체를 찾는다. 왼쪽은 변수를 찾아 허용된 계산인지 견주고, 오른쪽은 승인 개체에서 방류 시작 시각을 찾아 그 시각의 값을 읽는다.',
    '규정·법령 11건의 조문 430개를 저장소에 넣어 A6이 찾게 하였다.')

# ================================================================== 4
add(h1('4. 개선한 구조의 결과와 비교'))
IMG('k5', '두 구조의 파트별 정답 수와 문항의 변화')
lis('같은 평가 세트에서 96문항(60.0%)이던 정답이 140문항(87.5%)으로 늘었다.',
    '계산이 필요한 파트와 두 자료를 잇는 파트, 규정 파트에서 늘었다. 기존 구조가 맞힌 96문항은 모두 그대로 맞혔다.',
    '규정 파트는 조문을 더한 효과이다. 나머지 7개 파트는 두 구조가 같은 자료를 읽으며, 91문항에서 124문항으로 늘었다.')
IMG('k6', '한계마다 같은 질문에 대한 두 구조의 답')
lis('한계 ①~③의 예는 정답으로 바뀌었다. ④는 그대로 틀렸다.',
    '남은 오답 20문항 가운데 9문항이 ④(질문 해석)이고, 8문항은 행위는 불렀으나 입력을 잘못 넣은 것이다.')
add(label('다음 주'))
lis('다음 주에는 질문 해석 단계를 개선하고, 측정값을 API로 읽는 도구를 평가에 넣는다.')

# ================================================================== 참고문헌
add(h1('참고문헌'))
assert set(ORDER) <= set(REFS), set(ORDER) - set(REFS)
for i, k in enumerate(ORDER, 1):
    add(L.para('[%d] %s' % (i, REFS[k]), 17))

T.save(OUT, ''.join(B), L.IMGS, page_numbers=True)
print('saved', OUT, 'refs', ORDER)
