#!/usr/bin/env python3
"""랩미팅 자료(2026.12.04, 18판): 전체 시스템 검증 방법. 조사한 문헌에서 전체 시스템을 검증한 문헌 선별 → 방법의 구분 → 문헌의 방법(그림) → 비교와 선택 → 본 연구의 방법(그림).
- 문장을 문서체(~하였다, ~이다)로 쓰고, 요약의 이번 주 칸은 연구한 내용으로 적는다.
- 그림은 build_sysval_figs_v9.py의 m1~m3과 build_sysval_figs_v16.py의 u1~u5, 예시 x1, x2와 수식 e1, e3, e4, e5를 쓴다. 그림과 지표마다 예를 넣는다. 3~5장은 같은 네 항목(평가 자료, 채점, 평가지표, 비교와 오류 분류)으로 맞추고, 그림과 수식에 불렛을 붙인다. 문헌마다 검증 자료의 구성, 시스템과 채점, 결과의 세 칸으로 그린다.
사용: python3 build_labmeeting_sysvalidation_1204_v18.py <출력.docx>"""
import os, sys
_d = os.path.dirname(os.path.abspath(__file__))
_p = os.path.join(_d, 'build_labmeeting_kgvalidation_1120.py')
_s = open(_p, encoding='utf-8').read()
exec(compile(_s[:_s.index('# ------------------------------------------------------------------ 사실: KG 크기와 검사 결과')], _p, 'exec'))
from PIL import Image as _Im
FIGD = os.path.join(_d, '..', '..', 'lab_meeting', 'sysval_figs')
_fn = [0]


def IMG(key, cap):
    p = os.path.join(FIGD, key + '.png'); w, h = _Im.open(p).size
    _fn[0] += 1
    add(L.image(key, p, w, h, key)); add(L.caption('그림 %d. %s' % (_fn[0], cap)))


REFS = {
    'KO': 'Kong, L., Arampatzakis, V., Sevetlidis, V. 외(2026), "HeriKGQA: Grounded Knowledge-Graph Question Answering over Cultural Heritage Sensor Data", arXiv:2611.15904',
    'HA': 'Han, X., Liu, B., Yang, Z., Tang, W.(2026), "Study on the application of knowledge graph and large language model in question answering on water conservancy knowledge field", Earth Science Informatics, Vol. 19, No. 6, p.88',
    'ZH': 'Zhai, M., Zeng, Q., Qiu, R. 외(2026), "WaterRAG: A Multiagent Retrieval-Augmented Generation Framework to Support Water Industry Transitions to Net-Zero", Environmental Science & Technology, Vol. 60, pp. 11529-11541',
}

REFS.update({
    'GR': 'Draetta, L., Stranisci, M. A., Corallo, F. 외(2025), "Beyond the Metrics: an Investigation into the Reliability of Evaluation Metrics for Domain Specific Graph-based Question Answering", RAGE-KG 2025, CEUR-WS Vol-4079',
    'HE': 'Nuñez, G., Zárate, M., Fillottrani, P. R.(2026), "HERMES: Grounding Fidelity Evaluation in GraphRAG-Based Marine Knowledge Graphs Across LLM Configurations", RAGE-KG 2026',
    'KM': 'Kommineni, V. K., König-Ries, B., Samuel, S.(2024), "From human experts to machines: An LLM supported approach to ontology and knowledge graph construction", arXiv:2403.08345',
    'HU': 'Huaman, E.(2026), "Knowledge Graphs Quality Assessment in the Era of LLMs: A Conceptual Framework", arXiv:2610.31684',
    'GA': 'Purohit, S., Chin, G., Mackey, P. S., Cottam, J. A.(2024), "GraphAide: Advanced Graph-Assisted Query and Reasoning System", 2024 IEEE International Conference on Big Data, pp. 3485-3493',
    'OD': 'Zhou, Y., Bao, T., Shu, X., Li, Y., Li, Y.(2023), "BIM and ontology-based knowledge management for dam safety monitoring", Automation in Construction, Vol. 145, 104649',
    'BF': 'Bezerra, C., Freitas, F.(2017), "Verifying Description Logic Ontologies based on Competency Questions and Unit Testing", ONTOBRAS 2017, CEUR-WS Vol-1908, pp. 159-164',
})

def EQ(key):
    p = os.path.join(FIGD, key + '.png'); w, h = _Im.open(p).size
    add(L.image(key, p, w, h, key, width=int(L.W * (w / 2.5) / 900)))


# ================================================================== 표지·요약
add(title('전체 시스템 검증 방법', '').replace('<w:br/><w:t xml:space="preserve"></w:t>', ''))
add(dateline('2026.12.04. · 문경민'))
add(h1('요약'))
add(table([[a, cite(b)] for a, b in [
    ('지난주', '· KG에 넣은 사실이 맞는지를 검증표로 확인하는 방법을 정리하였다.\n· 전체 시스템이 질문에 제대로 답하는지는 확인할 방법이 없었다.'),
    ('이번 주', '① 전체 시스템을 검증하는 방법은 답을 무엇에 비추어 누가 판정하는지에 따라 네 가지이다. 정답과 프로그램이 비교하는 방법, 정답과 LLM이 비교하는 방법, 전문가가 판정하는 방법, 정답 없이 근거와 대조하는 방법이다 {KO,ZH,HA,HE}.\n\n'
                '② 프로그램 비교는 답이 수치일 때만 쓸 수 있고, 전문가 판정은 시스템을 고칠 때마다 다시 판정하여야 한다. LLM 비교는 글로 된 답을 반복하여 채점할 수 있으나, 채점의 일부를 사람과 대조하여야 한다.\n\n'
                '③ 본 연구에는 만들어진 평가 자료가 없고 실무자에게 매번 평가를 맡길 수 없으므로, LLM으로 평가 자료를 만들어 전문가가 검토하고 LLM이 시스템의 답을 정답과 비교하는 방법이 맞다. 평가지표는 정확도이며, LLM만 사용한 경우와 비교한다.'),
    ('다음 주', '· 질의 해석, 근거 구성, 응답 단계에서 LLM을 사용하여 질의를 분석하는 방법을 적용한다.')]], [1300, 8672], header=False, firstcol=True, sz=22))

# ================================================================== 1 조사
add(h1('1. 조사: 전체 시스템을 검증하는 방법'))
lis('전체 시스템의 검증은 시스템에 질문을 넣고, 마지막에 나온 답을 평가하는 일이다.',
    '11월에 조사한 검증 문헌과 새로 찾은 문헌 가운데, 이 일을 실제로 수행한 문헌 7편을 조사하였다.',
    '조사한 결과, 검증 방법은 답을 무엇에 비추어 누가 판정하는지에 따라 네 가지로 나뉘었다.')
add(label(cite('표 1. 전체 시스템을 검증하는 네 가지 방법')))
tbl([['방법', '평가 자료', '검증', '평가지표', '비교 대상', '문헌'],
     ['① 정답과 프로그램이 비교', '질문과 정답. 정답은 원자료에서 계산', '답의 수치가 정답과 같은지 프로그램이 비교', '정확도', '다른 방식의 시스템', 'Kong 외 {KO}, Zhou 외 {OD}'],
     ['② 정답과 LLM이 비교', '질문과 표준 답. LLM이 생성하고 전문가가 선별', '글로 된 답을 LLM이 표준 답과 비교하여 채점', '통과율', 'LLM만 사용한 경우', 'Zhai 외 {ZH}, Kommineni 외 {KM}'],
     ['③ 전문가가 판정', '질문만. 정답은 없음', '전문가가 답을 읽고 옳은지 판정', '정확도', 'LLM만, KG만 사용한 경우', 'Han 외 {HA}, Draetta 외 {GR}'],
     ['④ 정답 없이 근거와 대조', '질문만. 정답은 없음', '답의 내용이 찾아온 근거에 있는지 LLM이 대조', '근거 충실도', '답을 만드는 LLM끼리', 'Nuñez 외 {HE}']],
    [1750, 2000, 2350, 1100, 1500, 1272])

# ================================================================== 2 방법
add(h1('2. 방법별 정리', pagebreak=True))
P('네 방법을 같은 다섯 칸으로 그렸다. ① 평가 자료를 어떻게 만들고, ② 시스템에 넣어, ③ 답을 어떻게 검증하고, ④ 어떤 지표로 나타내며, ⑤ 무엇과 비교하는지이다.')
add(h2(cite('1) 정답과 프로그램이 비교하는 방법: Kong 외(2026) {KO}')))
IMG('w1', '정답과 프로그램이 비교하는 방법')
lis('평가 자료: 빈칸이 있는 질문 문장(질문 틀)에 현장과 센서의 이름을 넣어 질문 500개를 만들었다. 정답은 시스템을 쓰지 않고 원자료에서 따로 계산하였다.',
    '검증: 답에 들어 있는 수치가 정답과 같으면 정답이다. 그림의 예는 55.2%라고 답하였으나 정답이 57.1%여서 오답이 된 경우이다.',
    '결과: 500개 가운데 495개가 정답으로 정확도 99.0%이다. 다른 방식은 37.6~80.8%이다.',
    '한계: 답이 수치일 때만 쓸 수 있다. 질문 틀로 만든 질문은 실제 질문보다 쉬워, 실제 질문에서는 78.8%였다.')
add(h2(cite('2) 정답과 LLM이 비교하는 방법: Zhai 외(2026) {ZH}')))
IMG('w2', '정답과 LLM이 비교하는 방법')
lis('평가 자료: LLM이 문헌을 읽고 문항과 표준 답을 만들었고, 전문가가 쉽거나 모호한 문항을 제외하였다. 여기에 기존 문제집을 더하여 370문항이다.',
    '검증: 글로 된 답은 표현이 달라도 옳을 수 있어 프로그램으로 비교할 수 없다. LLM이 답과 표준 답을 함께 읽고 점수를 매기며, 0.5 이상이면 통과이다.',
    '결과: 통과율 80.5%이다. LLM만 사용한 경우는 64.9%이다.',
    '한계: LLM의 채점이 틀릴 수 있다. 그래서 문항의 10%를 사람도 채점하여 일치하는 정도를 확인하였다(κ 약 0.8). 다른 문헌에서는 사람과 LLM의 판정이 200개 가운데 42개에서 달랐다 {KM}.')
add(h2(cite('3) 전문가가 판정하는 방법: Han 외(2026) {HA}')))
IMG('w3', '전문가가 판정하는 방법')
lis('평가 자료: 실제 질의 200개와 질문 틀로 만든 300개이다. 정답은 미리 만들지 않았다.',
    '검증: 전문가 3명이 답을 직접 읽고 옳은지 판정하였다.',
    '결과: 정확도 86.4%이다. LLM만 사용한 경우는 73.5%이다.',
    '한계: 시스템을 고칠 때마다 전문가가 답을 다시 읽어야 한다. 다른 문헌에서는 전문가 두 명의 판정이 서로 달랐다(κ 0.315, 0.154) {GR}.')
add(h2(cite('4) 정답 없이 근거와 대조하는 방법: Nuñez 외(2026) {HE}')))
IMG('w4', '정답 없이 근거와 대조하는 방법')
lis('평가 자료: 전문가가 작성한 질문 10개이다. 정답은 만들지 않았다.',
    '검증: 답을 낱개 주장으로 나누고, 주장마다 시스템이 찾아온 근거에 그 내용이 있는지를 LLM이 대조한다.',
    '결과: 근거 충실도의 평균은 0.50이다.',
    '한계: 답이 맞는지는 알 수 없고, 답이 근거에서 나왔는지만 확인한다.')

# ================================================================== 3 본 연구
add(h1('3. 본 연구의 검증 방법', pagebreak=True))
add(label(cite('표 2. 본 연구의 여건과 방법의 선택')))
tbl([['본 연구의 여건', '선택', '해당 방법'],
     ['댐 운영 분야에는 만들어져 있는 평가 자료가 없다', 'LLM으로 질문과 정답을 생성한다', '② {ZH}'],
     ['LLM이 만든 질문과 정답은 틀릴 수 있다', '전문가가 평가 자료를 한 번 검토한다', '② {ZH,KM}'],
     ['시스템을 고칠 때마다 실무자에게 평가를 맡길 수 없다', '전문가 판정(③) 대신, LLM이 시스템의 답을 정답과 비교한다', '② {ZH}'],
     ['시스템이 LLM만 쓸 때보다 나은지를 보여야 한다', '같은 평가 자료로 LLM만 사용한 경우와 비교한다', '②, ③ {ZH,HA}']],
    [4200, 4372, 1400])
IMG('w5', '본 연구의 검증 방법과 예')
lis('평가 자료: LLM에 원자료(연계운영규정 별표3, 방류 승인 기록, 측정자료)를 주어 질문과 정답을 만든다. 전문가는 평가 자료를 한 번만 검토한다.',
    '검증: 질문을 전체 시스템에 넣고, LLM이 시스템의 답을 평가 자료의 정답과 비교하여 정답과 오답으로 판정한다.',
    '자료에 없는 것을 묻는 질문은 답을 거절하면 정답이다. 그림의 둘째 예가 이에 해당한다 {KO}.',
    'LLM의 판정이 믿을 만한지는 일부 문항을 사람도 채점하여 확인한다 {ZH}.',
    '그림의 예는 2026년 11월 13일에 시스템을 실행한 기록의 질문과 답이다. 당시의 판정은 사람이 읽고 내린 것이다.')
add(label('평가지표: 정확도'))
EQ('e1')
lis('평가 자료의 질문 가운데 시스템이 정답을 낸 질문의 비율이다. 조사한 문헌에서 가장 널리 쓰인 지표이다 {KO,ZH,HA}.',
    '예: 그림의 세 질문에서는 2 ÷ 3 × 100 = 67%이다.',
    '전체에 대하여 산출하고, 질문의 범주별로도 산출하여 어떤 질문에 약한지를 확인한다.')
add(label('비교 대상'))
lis('같은 평가 자료를 KG와 저장소 없이 LLM만으로 답하게 하여 정확도를 비교한다. 문헌에서도 이 비교로 시스템의 효과를 보였다(64.9%에서 80.5% {ZH}, 73.5%에서 86.4% {HA}).')
add(label('이후에 검토할 것'))
lis('방법 ④의 근거 충실도: 본 연구의 시스템은 답에 출처를 붙이므로, 붙인 출처가 답을 뒷받침하는지를 확인하는 데 쓸 수 있다 {HE}.',
    '평가 자료의 규모: 문헌의 규모는 10개에서 500개까지이다.')

# ================================================================== 참고문헌
add(h1('참고문헌'))
assert set(ORDER) <= set(REFS), set(ORDER) - set(REFS)
for i, k in enumerate(ORDER, 1):
    add(L.para('[%d] %s' % (i, REFS[k]), 17))

T.save(OUT, ''.join(B), L.IMGS, page_numbers=True)
print('saved', OUT, 'refs', ORDER)
