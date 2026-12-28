#!/usr/bin/env python3
"""Wang 외(2026) 대추 산업 지식그래프 논문의 쪽별 요지와 리뷰 메모를 JSON으로 쓰고, 메모 정리(md)를 만든다.
Wang, J., Feng, J., Wang, D., Tu, Y. (2026). Ontology-Constrained Knowledge Graph Construction and Relation-Grounded Question Answering
for Specialty Crop Knowledge Services: A Jujube Industry Case Study. Applied Sciences, 16(15), 7810. https://doi.org/10.3390/app16157810
사용: python3 wang2026_review.py <요지.json> <메모.json> <메모_정리.md>
메모작성본은 문장 위치를 낱말 단위로 잡은 뒤 만든다(1단 편집, 본문 왼쪽 끝 166):
  python3 memo_anchor_boxes.py <원문.pdf> <메모.json> <상자.json> 166
  python3 build_paper_review_pdf.py <원문.pdf> <상자.json> <메모작성본.pdf> memo2
요지는 문단마다 전문을 옮기지 않고 요지만 적었다. 메모의 anchors 'S:문구'는 원문에서 그 문구로 시작하는 문장을 형광펜으로 칠한다.
읽은 범위: 본문 1~27쪽(초록부터 결론까지). 부록(Supplementary Materials)과 참고문헌은 읽지 않았다."""
import json, sys
T = {}; M = {}


def P(page, lead, ko=''):
    T.setdefault(str(page), []).append({'lead': lead, 'ko': ko})


def E(page, t, ko, *a):
    M.setdefault(str(page), []).append({'lead': '#' + t, 'ko': ko, 'anchors': list(a)})


# ================================================================== 요지
P(1, '#제목·저자', '온톨로지로 제약한 지식그래프 구축과 관계 기반 질의응답: 특산 작물 지식 서비스를 위한 대추 산업 사례 연구\nJian Wang 외 3명. Applied Sciences, 2026, 16권 15호, 7810')
P(1, '#초록 (Abstract)')
P(1, 'Specialty crop industries generate…', '특산 작물의 지식은 여러 문서와 자료에 흩어져 있다. 대추 산업을 사례로, 온톨로지로 제약한 지식 구축 틀을 만들었다. 검증된 기록으로 온톨로지와 지식그래프 시제품을 만들고, 비정형 글은 정보 추출 부품을 평가하는 데 썼다. 온톨로지는 클래스 38개, 객체 속성 13개, 데이터 속성 71개이다. 개체 인식의 F1은 0.328, 정답 개체를 준 관계 추출의 F1은 0.683, 자동으로 인식한 개체를 쓰면 0.035이다. 검증된 그래프 트리플에서 만든 93문항에서 규칙·그래프 방식의 토큰 F1은 0.973, 꼬리 집합 정확도는 98.9%이다. 따로 둔 사람이 쓴 20문항 가운데 완전히 답한 것은 없고 3문항만 일부 답했다.')
P(2, '#1. 서론 (Introduction)')
P(2, 'Specialty crop industries are…', '특산 작물은 품종, 재배법, 병해충이 지역마다 달라 지식이 여러 형식으로 흩어져 있고, 재배자와 기술자가 찾아 쓰기 어렵다.')
P(2, 'Agricultural knowledge services…', '사용자는 낱낱의 문서가 아니라 품종, 재배, 환경, 병해충, 방제를 이어 주는 구조화된 답이 필요하다. 그래서 자료 수집만이 아니라 의미의 조직이 과제이다.')
P(2, 'Ontology and knowledge graph…', '온톨로지는 개념과 속성, 제약을 정의하는 틀이고, 지식그래프는 그 틀에 따라 여러 자료를 개체와 관계의 그물로 묶는다.')
P(2, 'Despite this progress…', '기존 연구의 한계 네 가지: 전 과정의 지식 구조를 덜 다룸, 작은 말뭉치에서 정보 추출이 불안정함, 관계 추출에 분야 지식이 필요함, 질의응답을 그래프로 검증할 수 있는 평가 자료로 평가한 경우가 적음.')
P(3, 'The jujube…', '대추는 건조 지역의 주요 특산 작물이고 품종 선택부터 판매까지 지식이 이어져 있으나 여러 곳에 흩어져 있다.')
P(3, 'Taking the jujube industry…', '온톨로지 구축, 지식그래프, 개체 인식, 온톨로지로 제약한 관계 추출, 관계 기반 질의응답을 묶은 틀을 만들었다. 한 모델의 구조가 아니라 재현 가능한 지식 구축 과정을 강조한다.')
P(3, 'The main contributions…', '기여 세 가지: 온톨로지와 지식그래프 시제품, 정보 추출 흐름의 평가, 93문항의 관계 기반 평가 자료와 따로 둔 사람이 쓴 20문항.')
P(3, '#2. 재료와 방법  2.1 전체 틀', '온톨로지 구축, 그래프 구축, 개체 인식, 관계 추출, 관계 기반 질의응답을 재현 가능한 하나의 흐름으로 묶었다.')
P(4, 'The overall workflow consists…', '여섯 단계. 자료를 모으고, 위에서 아래로 온톨로지를 만들고, 정형·반정형 자료를 그래프로 옮긴다. 비정형 글은 그래프에 넣지 않고 개체 인식과 관계 추출을 평가하는 데 쓴다.')
P(4, 'Fourth, named entity recognition…', 'BERT 기반 모델 네 가지로 개체 인식을 비교하고, 관계 추출은 정답 개체를 준 조건에서 규칙을 평가했다. 자동으로 인식한 개체를 그대로 넣는 엄격한 진단도 따로 했다.')
P(5, 'Finally, a relation-grounded…', '질의응답 평가 자료의 문항은 그래프의 머리 개체와 관계 종류에 이어지고 꼬리 개체 집합이 정답이다. 질문과 정답이 검증된 트리플에서 나왔으므로 주로 관계 대응과 그래프 검색의 구현을 평가한다. 미리 있던 사람이 쓴 20문항은 따로 점검했다.')
P(5, '#2.2 자료와 말뭉치', '큰 말뭉치가 아니라 통제되고 검증할 수 있는 자료를 만드는 것이 목적이다. 주석 말뭉치는 30문장, 개체 156개, 관계 117개이다. 한 사람이 주석하고 두 사람이 검토했으며 독립 이중 주석이 아니어서 일치도는 계산하지 않았다.')
P(6, 'computed. During data cleaning…', '정리 뒤 유효한 관계 115개를 남겼다. 틀로 문장을 늘려 228문장을 더했고, 최종 말뭉치는 258문장이다. 원래 문장과 거기서 늘린 문장이 학습과 시험에 나뉘어 들어가지 않게 묶어서 다섯 겹으로 나눴다.')
P(7, 'The QA data were prepared…', '질의응답 자료는 두 가지이다. 하나는 앞선 시제품을 시험할 때 사람이 쓴 20문항이고, 다른 하나는 검증된 그래프 트리플에서 만든 93문항이다.')
P(7, '#2.3 대추 산업 온톨로지 설계', '위에서 아래로 만드는 방식을 택했다. 네 단계: 범위 정하기, 클래스와 계층 정하기, 객체 속성 정하기, 데이터 속성 정하기.')
P(8, 'The ontology was implemented…', 'OWL로 구현했다. 반복하여 고쳤고, 겹치는 클래스는 합치고 너무 넓은 관계는 나눴다. 완성 뒤 구조 점검과 Pellet 추론기로 논리 점검을 했다.')
P(9, '#2.4 지식그래프 구축', '검증된 정형·반정형 자료를 온톨로지의 제약에 따라 그래프로 만들었다. 정리한 기록을 표로 묶고, 표의 열을 클래스와 속성에 맞춘 뒤 대응 규칙으로 트리플로 바꿔 Neo4j에 넣었다.')
P(10, 'Quality checking was conducted…', '품질 점검은 구조, 자료, 관계의 세 수준에서 했다.')
P(10, '#2.5 개체 인식 모델', '개체 인식은 그래프를 채울 후보 부품으로 평가했고, 그 예측은 최종 그래프에 쓰지 않았다.')
P(11, 'Four BERT-based…', 'BERT-Softmax, BERT-BiLSTM, BERT-CRF, BERT-BiLSTM-CRF를 같은 나눔과 절차로 비교했다. 지표는 개체 단위 정밀도, 재현율, F1이다.')
P(12, '#2.6 온톨로지로 제약한 관계 추출', '문장 안의 개체 쌍을 모두 만들고, 온톨로지의 유형 제약으로 거르고, 관계를 알리는 표현(트리거)을 찾아 관계를 정한다. 유형 쌍만 쓰는 기준 방식, 트리거 규칙 v1, 다듬은 v2를 비교했다. 규칙은 평가 전에 고정했다.')
P(14, 'A strict end-to-end diagnostic…', '자동으로 인식한 개체를 고정한 v2 규칙에 그대로 넣어 오류가 얼마나 이어지는지 쟀다.')
P(14, '#2.7 관계 기반 질의응답 평가 자료', '검증된 트리플에서 만든다. 선택한 관계 유형마다 머리 개체와 관계 종류에 따라 자연어 질문을 만들고, 머리와 관계가 같은 꼬리는 하나의 정답 집합으로 묶는다. 질문 종류는 사실, 절차, 원인, 비교이다. 낱말이 겹치는 문장을 찾는 기준 방식과, 질문에서 머리 개체와 관계를 알아내 그래프에서 꼬리를 찾는 규칙·그래프 방식을 비교했다.')
P(15, 'The evaluation used both…', '지표는 토큰 단위 정밀도·재현율·F1과, 꼬리 집합이 정답과 완전히 같은 비율이다. 사람이 쓴 20문항은 사람이 검토하여 완전 지원, 일부 지원, 지원 안 됨으로 나눴고 93문항의 지표와 합치지 않았다.')
P(16, '#2.8 재현성과 자료 공개', '온톨로지, 그래프 표, 말뭉치, 규칙, 평가 자료, 실행 기록을 묶어 Figshare에 공개했다.')
P(17, '#3. 결과  3.1 온톨로지와 지식그래프의 규모', '온톨로지는 RDF 트리플 457개, 클래스 38개, 객체 속성 13개, 데이터 속성 71개이다. 자기 자신을 하위로 두는 공리나 계층의 순환이 없고 모순된 클래스도 없다. 지식그래프 자료는 표 18개, 기록 134개, 속성값 405개이다.')
P(18, '#3.2 개체 인식 결과', 'BERT-Softmax의 평균 F1이 0.328로 가장 높지만 겹마다 차이가 커서 일반적인 우열을 말할 수 없다.')
P(19, '#3.3 관계 추출 결과', '세밀한 개체 유형을 쓰면 유형 쌍 기준 방식의 F1이 0.329, 트리거 규칙 v1이 0.607이다.')
P(20, 'The refined ontology-constrained…', 'v2의 F1은 0.683, 재현율은 0.964이나 정밀도는 0.542로 후보 트리플을 지나치게 많이 만든다. 자동으로 인식한 개체를 넣으면 관계 추출의 F1이 0.035로 떨어진다.')
P(20, '#3.4 관계 기반 질의응답 결과', '규칙·그래프 방식의 토큰 F1은 0.973(기준 방식 0.648), 꼬리 집합 정확도는 98.9%이다. 질문과 정답이 모두 검증된 트리플에서 나왔으므로 이 수치는 관계 대응과 그래프 검색 구현의 정확성을 나타낸다.')
P(21, 'The strong QA performance…', '높은 성능은 평가 자료의 설계 범위 안에서 이해해야 한다. 재배자의 열린 질문에 모두 답할 수 있다는 뜻이 아니다.')
P(22, '#3.5 오류 유형', '개체 인식은 겹마다 불안정하고, 관계 추출은 후보를 지나치게 많이 만들며 세밀한 관계를 혼동한다.')
P(23, 'For relation-grounded QA…', '질의응답에서 틀린 경우는 머리 개체는 맞게 찾았으나 가까운 다른 관계로 대응한 것이다. 사람이 쓴 20문항은 일부 지원 3, 지원 안 됨 17, 완전 지원 0이다.')
P(23, '#4. 논의  4.1 주요 결과', '온톨로지 제약과 트리거는 개체가 검증된 조건에서 관계 지정을 개선한다.')
P(24, 'The relation-grounded QA results…', '98.9%는 주로 그래프의 검색 가능성과 구현의 정확성을 나타낸다. 사람이 쓴 문항의 점검은 지금의 그래프와 규칙이 열린 상담 시스템이 아님을 확인해 준다.')
P(24, '#4.2 특산 작물 지식 서비스에 대한 시사점', '온톨로지는 분류의 도구이면서 뒤 단계의 계산을 제약하는 층이다. 다른 작물로 옮기려면 온톨로지와 규칙을 고치고 따로 검증해야 한다.')
P(25, '#4.3 기존 농업 지식그래프 연구와의 비교', '전 과정의 지식 조직, 구성 요소별 평가, 관계 기반 질의응답과 열린 질의응답의 구분이 이 연구의 차이이다.')
P(25, '#4.4 한계', '자료가 작다. 주석은 한 사람이 하고 두 사람이 검토했다.')
P(26, 'Third, the QA evaluation…', '93문항과 정답은 검증된 트리플에서 만들었으므로 높은 점수는 일반화를 뜻하지 않는다. 사람이 쓴 20문항은 과제에서 만든 것이고 농민에게서 뽑은 것이 아니다. 온톨로지와 그래프는 규모와 범위, 외부 검증이 제한적이다.')
P(26, '#5. 결론', '재현 가능한 구성 요소별 작업 흐름이 기여이다.')
P(27, 'Overall, the study provides…', '앞으로 독립적으로 검토한 말뭉치를 늘리고, 개체 인식과 관계 구분을 강화하고, 그래프의 범위를 넓히고, 분야 전문가와 사용자의 평가를 해야 한다.')

# ================================================================== 메모 (논문에 있는 내용만 적는다. anchors는 메모의 줄에 해당하는 문장의 첫머리)
E(1, '연구 목적',
  '- 대추 산업을 사례로, 온톨로지로 제약한 지식 구축 틀을 만들었다\n- 검증된 기록으로 온톨로지와 지식그래프 시제품을 만들고, 비정형 글은 정보 추출 부품을 평가하는 데 썼다',
  'S:Taking the jujube', 'S:A lifecycle-oriented domain ontology and a curated')
E(1, '질의응답 평가의 결과',
  '- 검증된 그래프 트리플에서 만든 93문항에서 규칙·그래프 방식의 토큰 F1은 0.973, 꼬리 집합 정확도는 98.9%이다\n- 따로 둔 사람이 쓴 20문항의 점검에서는 일부 지원 3문항, 완전 지원 0문항이다\n- 결과는 이 사례에 한정된 탐색적 근거이다',
  'S:On a 93-question benchmark', 'S:A separate 20-question human-authored', 'S:The results provide case-specific')
E(2, '연구 배경',
  '- 사용자는 낱낱의 문서가 아니라 품종, 재배, 환경, 병해충, 방제를 이어 주는 구조화된 답이 필요하다\n- 과제는 자료 수집만이 아니라 의미의 조직이다',
  'S:In practical agricultural scenarios', 'S:Therefore, the central challenge')
E(2, '기존 연구의 한계',
  '- 특산 작물 산업의 전 과정 지식 구조는 체계적으로 덜 다뤄졌다\n- 작은 분야 말뭉치에서의 정보 추출은 여전히 어렵다\n- 관계 추출에는 분야 지식을 명시적으로 써야 한다\n- 질의응답 시스템은 예시로 보여 주는 경우가 많고, 그래프로 검증할 수 있는 평가 자료로 평가한 경우는 적다',
  'S:First, many studies focus', 'S:Second, information extraction', 'S:Third, relation', 'S:Fourth, question answering systems')
E(3, '연구의 틀',
  '- 온톨로지 구축, 지식그래프, 개체 인식, 온톨로지로 제약한 관계 추출, 관계 기반 질의응답을 묶었다\n- 한 모델의 구조가 아니라 재현 가능한 지식 구축 과정을 강조한다',
  'S:The framework integrates lifecycle-oriented', 'S:Rather than treating a single model')
E(3, '기여',
  '- 검증된 자료로 온톨로지와 지식그래프 시제품을 만들고 구조와 논리의 일관성을 점검했다\n- 정보 추출 흐름을 개체 인식 비교, 규칙의 단계별 비교, 엄격한 전 과정 진단으로 평가했다\n- 93문항의 관계 기반 평가 자료를 만들고, 미리 있던 사람이 쓴 20문항을 따로 두어 그래프에서 만든 질문 밖의 범위를 살폈다',
  'S:First, a lifecycle-oriented jujube', 'S:Second, an ontology-constrained information', 'S:Third, a 93-question')
E(4, '전체 흐름',
  '- 여섯 단계: 자료 준비, 온톨로지 설계, 그래프 구축, 정보 추출, 관계 기반 질의응답, 평가\n- 온톨로지는 위에서 아래로 만들었다\n- 정형·반정형 자료는 그래프로 옮기고, 비정형 글은 그래프에 직접 넣지 않고 개체 인식과 관계 추출의 평가에 썼다',
  'S:The overall workflow consists of six', 'S:Second, a lifecycle-oriented jujube', 'S:Third, structured and semi-structured')
E(5, '질의응답 평가 자료의 개요',
  '- 문항마다 그래프의 머리 개체와 관계 종류에 이어지고, 그에 해당하는 꼬리 개체 집합이 정답이다\n- 질문과 정답이 검증된 트리플에서 나왔으므로, 이 자료는 주로 관계 대응과 그래프 검색의 구현을 평가한다\n- 미리 있던 사람이 쓴 20문항은 그래프가 어디까지 답하는지 보는 작은 도전 자료로 따로 점검했다',
  'S:Each benchmark question was linked', 'S:Because the questions and gold answers', 'S:In addition, 20 pre-existing')
E(5, '자료의 성격',
  '- 큰 말뭉치가 아니라 통제되고 검증할 수 있는 자료를 만드는 것이 목적이다\n- 주석 말뭉치는 30문장, 개체 156개, 관계 117개이다\n- 한 사람이 주석하고 두 사람이 검토했다. 독립 이중 주석이 아니어서 주석자 간 일치도는 계산하지 않았다',
  'S:The purpose of data preparation', 'S:The original annotated corpus contained', 'S:This was an initial-annotation-plus-review')
E(7, '질의응답 자료의 두 가지',
  '- 사람이 쓴 20문항: 앞선 시제품을 시험할 때 만든 것이다\n- 이 문항은 관계 기반 평가 자료보다 먼저 있었고, 그래프 트리플에서 만든 것이 아니며, 농민의 실제 상담을 대표한다고 주장하지 않는다\n- 온톨로지, 그래프, 검색 구현이 의도한 지식 요구에 답할 수 있는지를 보는 적합성 질문 방식의 점검에 썼다',
  'S:First, 20 human-authored', 'S:These questions predated', 'S:They were used in a competency-style')
E(7, '관계 기반 평가 자료',
  '- 검증된 그래프 트리플에서 만들었다\n- 문항마다 머리 개체 하나와 관계 종류 하나에 대응하고, 일치하는 꼬리 개체를 모두 모아 정답으로 했다\n- 모은 뒤 93문항을 남겼다\n- 이 설계는 자동 검증을 지원하고, 따로 둔 20문항의 점검은 그래프에서 만든 검색과 사람이 쓴 넓은 질문 사이의 경계를 드러낸다',
  'S:Second, a relation-grounded QA benchmark', 'S:In this benchmark, each question', 'S:After aggregation, 93', 'S:This design supports automatic verification')
E(7, '온톨로지 설계',
  '- 생산 과정이 비교적 뚜렷하고 전문가가 정한 지식 구조가 있어 위에서 아래로 만드는 방식을 택했다\n- 네 단계: 범위, 클래스와 계층, 객체 속성, 데이터 속성',
  'S:Considering the relatively clear production', 'S:The ontology design followed four steps')
E(8, '객체 속성의 설계',
  '- 객체 속성은 그래프의 표현뿐 아니라 관계 추출과 질의응답을 위해서도 설계했다\n- 관계의 정의는 후보 개체 쌍을 제약할 만큼 명시적이고, 규칙으로 맞출 수 있을 만큼 안정적이어야 한다',
  'S:Object properties were designed not only', 'S:Therefore, relation definitions were required')
E(8, '온톨로지의 반복 수정',
  '- 일관성을 높이기 위해 반복하여 구축했다\n- 후보 클래스와 속성을 분야 지식과 기존 정형 자료에서 얻고, 말뭉치를 준비하며 본 개체 유형, 관계 유형, 그래프 구축의 요구에 따라 고쳤다\n- 모호하거나 겹치는 클래스는 합치고, 그래프 검색에 너무 넓은 관계는 더 쓸 수 있는 형태로 나눴다',
  'S:To improve consistency, ontology construction', 'S:Candidate classes and properties were first', 'S:Ambiguous or overlapping classes')
E(8, '온톨로지의 점검',
  '- 완성 뒤 기계로 확인할 수 있는 구조 점검과 논리 점검을 했다\n- RDF/OWL을 읽어 선언된 클래스와 속성, 자기 자신을 하위로 두는 공리, 계층의 순환, 정의역과 치역의 참조를 확인했다',
  'S:After finalization, the ontology', 'S:RDF/OWL parsing was used')
E(9, '점검의 범위',
  '- 사람이 쓴 20문항도 적합성 질문 방식의 범위 점검에 썼다\n- 이 절차는 표현된 지식의 내부 일관성과 검색 가능성을 평가한다. 의미의 완전성을 종합적으로 평가한 것이나 여러 전문가의 정식 검증은 아니다',
  'S:The 20 pre-existing human-authored questions were also', 'S:These procedures evaluate the internal')
E(9, '지식그래프 구축',
  '- 검증된 정형·반정형 자료를 온톨로지의 제약에 따라 그래프로 만들었다\n- 표의 열을 온톨로지의 클래스와 속성에 맞췄다\n- 대응 규칙으로 정형 기록을 트리플로 바꿨다\n- 그래프는 Neo4j에 저장했다',
  'S:The jujube industry knowledge graph was constructed', 'S:Third, table fields were aligned', 'S:To bridge relational data', 'S:The graph was stored in Neo4j')
E(10, '품질 점검',
  '- 세 수준에서 점검했다\n- 구조: 클래스와 속성 정의의 이름, 계층, 정의역과 치역의 일치\n- 자료: 중복 기록, 빈 칸, 일관되지 않은 표시, 잘못된 값\n- 관계: 추출한 트리플을 개체 목록, 온톨로지가 정한 관계 종류, 관계 양 끝의 제약에 맞춰 확인',
  'S:Quality checking was conducted at three levels', 'S:At the schema level', 'S:At the data level', 'S:At the relation level')
E(10, '그래프의 성격',
  '- 큰 공개 그래프가 아니라 선별하여 만든 지식그래프 시제품이다\n- 개체 인식의 예측은 최종 그래프의 직접적인 출처로 쓰지 않았다',
  'S:The constructed graph should be understood', 'S:Its predictions were not used')
E(12, '관계 추출의 방식',
  '- 대추 산업의 관계는 분야 지식의 제약을 강하게 받으므로, 온톨로지로 제약한 규칙 기반 방식을 택했다\n- 정답 개체를 준 조건에서 평가하여 개체 인식의 오류와 분리했다\n- 두 규칙 묶음은 다섯 겹 평가 전에 고정했고 모든 시험 겹에 그대로 적용했다',
  'S:Therefore, this study adopted an ontology-constrained', 'S:The relation extraction task was evaluated in a gold-entity', 'S:Both rule inventories were frozen')
E(14, '관계 기반 평가 자료의 설계',
  '- 열린 자연어 생성이 아니라 그래프로 검증할 수 있는 질의응답을 평가하도록 설계했다\n- 문항마다 검증된 그래프 관계에 근거하고 머리 개체와 관계 종류에 이어진다\n- 정답이 맞는지를 그래프 구조에 맞춰 자동으로 확인할 수 있어 평가가 재현 가능하다',
  'S:The benchmark was designed to assess', 'S:Each question was grounded', 'S:This design made the evaluation')
E(14, '문항을 만든 방법',
  '- 선택한 관계 유형마다 머리 개체와 관계 종류에 따라 자연어 질문을 만들었다\n- 머리 개체와 관계 종류가 같은 꼬리가 여럿이면 하나의 정답 집합으로 묶었다\n- 이렇게 묶어서, 맞는 답 여러 개를 돌려준 시스템이 감점되지 않게 했다\n- 질문의 종류: 사실, 절차, 원인, 비교',
  'S:For each selected relation pattern', 'S:When multiple tail entities', 'S:This aggregation avoided', 'S:The benchmark covered several types')
E(14, '비교한 두 방식',
  '- 낱말 겹침 기준 방식: 질문과 낱말이 겹치는 문장이나 글 조각을 찾아 돌려준다\n- 규칙·그래프 방식: 질문에서 머리 개체와 관계 의도를 알아내고, 그래프의 관계 종류에 대응한 뒤 꼬리 개체 집합을 찾아온다',
  'S:The first was a keyword sentence baseline', 'S:It first identified the head entity')
E(15, '평가지표',
  '- 토큰 단위 정밀도, 재현율, F1: 예측한 답과 정답의 토큰을 견준다\n- 토큰 지표는 표현의 차이, 개체의 순서, 맞는 꼬리가 여럿인 경우에 영향을 받는다\n- 그래서 꼬리 집합이 정답과 완전히 같은 비율(꼬리 집합 정확도)을 함께 썼다',
  'S:Token-level precision, recall, and F1-score were calculated', 'S:However, token-level metrics may be insufficient', 'S:Therefore, this study also used tail-set')
E(15, '사람이 쓴 20문항의 점검 방법',
  '- 검증된 트리플에서 만든 것이 아니며, 실제 농민 상담의 대표 표본으로 다루지 않았다\n- 문항마다 사람이 검토하여, 그래프와 검색 결과가 의도한 지식 요구에 답했는지에 따라 완전 지원, 일부 지원, 지원 안 됨으로 나눴다\n- 이 결과는 93문항의 지표와 합치지 않았다',
  'S:They were not generated from the', 'S:Each question was manually reviewed', 'S:The challenge-set findings were not combined')
E(17, '온톨로지와 지식그래프의 규모',
  '- 최종 온톨로지: RDF 트리플 457개, 클래스 38개, 객체 속성 13개, 데이터 속성 71개\n- 지식그래프 자료: 표 18개, 기록 134개, 비어 있지 않은 속성값 405개',
  'S:The final ontology contained 457', 'S:The knowledge graph dataset consisted of 18')
E(17, '온톨로지 점검의 결과',
  '- 자기 자신을 하위로 두는 공리와 계층의 순환이 없고, Pellet은 모순된 클래스가 없다고 보고했다\n- 이 결과는 내부의 논리적 일관성을 뒷받침하지만, 의미의 완전성의 근거나 여러 전문가의 검증을 대신하는 것으로 해석해서는 안 된다',
  'S:No self-subclass axioms', 'S:These results support the internal logical')
E(18, '개체 인식의 결과',
  '- BERT-Softmax의 평균 F1이 0.328로 가장 높다\n- 겹마다의 표준편차가 크다. 시험 표본이 작고 고르지 않기 때문이다',
  'S:Among the four models, BERT-Softmax', 'S:The standard deviations across folds')
E(20, '관계 추출의 결과',
  '- 다듬은 규칙 v2의 평균 F1은 0.683, 재현율은 0.964이다\n- 정밀도는 0.542로 보통 수준이다\n- 자동으로 인식한 개체를 고정한 v2 규칙에 넣으면 정밀도 0.022, 재현율 0.086, F1 0.035로 떨어진다\n- 최종 그래프는 계속 검증된 기록과 트리플에 의존했다',
  'S:The refined ontology-constrained trigger rules v2', 'S:However, the precision of the best-performing', 'S:When these predicted entities were supplied', 'S:The final curated graph therefore')
E(20, '질의응답의 결과',
  '- 질문과 정답 꼬리 집합이 모두 검증된 트리플에서 나왔으므로, 지표는 주로 관계 대응과 그래프 검색 구현의 정확성을 평가한다\n- 일반적인 열린 질의응답 능력의 독립적인 근거로 해석해서는 안 된다\n- 규칙·그래프 방식의 토큰 F1은 0.973, 낱말 겹침 기준 방식은 0.648이다\n- 꼬리 집합 정확도는 98.9%이다',
  'S:Because both the questions and the gold tail sets', 'S:They should not be interpreted as independent', 'S:Its token-level F1-score reached 0.973', 'S:The rule-graph engine also achieved a tail-set')
E(21, '결과의 해석 범위',
  '- 높은 성능은 평가 자료의 설계 범위 안에서 이해해야 한다\n- 이 평가 자료는 그래프로 검증할 수 있는 구조화된 질문을 평가한 것이고, 제한 없는 농업 상담을 평가한 것이 아니다\n- 재배자나 기술자의 열린 질문에 모두 답할 수 있다는 뜻이 아니다',
  'S:The strong QA performance should be understood', 'S:The relation-grounded QA benchmark evaluated', 'S:Therefore, the result demonstrates')
E(23, '질의응답의 오류',
  '- 틀린 경우의 전형: 머리 개체는 맞게 찾았으나 질문을 가까운 다른 관계 종류에 대응했다\n- 관계 기반 질의응답은 그래프의 완전성뿐 아니라 관계 의도를 정확히 알아내는 데에도 달려 있다',
  'S:A typical error occurred', 'S:This indicates that relation-grounded QA depends')
E(23, '사람이 쓴 20문항의 결과',
  '- 사람이 뜻을 검토한 결과: 일부 지원 3문항, 지원 안 됨 17문항, 완전 지원 0문항\n- 일부 지원은 그래프의 속성이 불완전하거나 답이 불완전한 경우이다\n- 지원 안 됨은 지금의 그래프에 표현되지 않은 관계, 설명, 권고, 맥락 지식이 필요한 경우가 많았다\n- 이 문항은 과제에서 만든 것이고 농민에게서 뽑은 것이 아니므로, 사용자 성능 평가가 아니라 작은 적합성 질문 방식의 분석이다',
  'S:After manual semantic review, three', 'S:Partial cases reflected', 'S:Because these questions were project-authored')
E(23, '오류 분석의 종합',
  '- 전 과정 관계 추출의 낮은 점수와 사람이 쓴 문항의 제한된 지원 범위는, 독립적으로 검토한 더 큰 말뭉치, 더 엄격한 관계 구분, 더 넓은 그래프 범위, 계속되는 사람의 검증이 필요함을 보여 준다',
  'S:The low strict end-to-end relation score')
E(24, '주요 결과의 논의',
  '- 그래프 구조의 검색은, 질문이 검증된 머리와 관계의 유형에서 만들어지고 필요한 꼬리가 그래프에 있을 때 매우 정확하다\n- 98.9%는 주로 그 조건에서의 그래프 검색 가능성과 구현의 정확성을 나타낸다\n- 따로 한 사람이 쓴 문항의 점검은, 지금의 그래프와 규칙이 열린 농업 상담 시스템이 아님을 확인해 준다',
  'S:The relation-grounded QA results show', 'S:The 98.9% exact-tail score mainly', 'S:In contrast, the separate human-authored')
E(25, '기존 연구와의 차이',
  '- 구성 요소별 평가로 긍정적인 근거와 부정적인 근거를 함께 보고했다\n- 관계 기반 질의응답과 열린 농업 질의응답을 구분했다\n- 관계 기반 평가 자료와 열린 도전 자료를 나누어, 질의응답 성능을 과장하지 않고 더 투명한 평가 절차를 제시했다',
  'S:The NER architecture comparison, frozen', 'S:Third, this study distinguishes', 'S:By separating the relation-grounded')
E(26, '한계: 질의응답 평가',
  '- 93문항과 정답 꼬리 집합은 검증된 그래프 트리플에서 만들었으므로, 높은 점수는 제한 없는 질문으로의 일반화가 아니라 그래프 검색 가능성, 관계 대응, 구현의 정확성을 잰다\n- 사람이 쓴 20문항은 그래프에서 만든 자료보다 먼저 있었지만, 과제에서 만든 것이고 농민에게서 뽑은 것이 아니다',
  'S:The 93 questions and their gold tail sets', 'S:Although this small set predates')
E(26, '한계: 온톨로지와 그래프',
  '- 온톨로지와 그래프는 규모, 범위, 외부 검증이 제한적이다\n- 지금의 틀은 온톨로지의 변화와 그래프의 갱신에 수동이나 반자동의 수정이 필요하다\n- 앞으로 통제된 온톨로지 변화를, 더 큰 독립 주석과 분야 전문가의 검토와 함께 해야 한다',
  'S:Fourth, the ontology and graph remain', 'S:The current framework supports structured', 'S:Future work should combine controlled ontology')
E(27, '결론과 향후 연구',
  '- 제한된 자료에서 특산 작물 지식을 조직하고, 점검하고, 검색하는 재현 가능한 사례 중심의 작업 흐름을 제시한다\n- 향후: 독립적으로 검토한 말뭉치 확대, 세밀한 개체 인식과 관계 구분의 강화, 그래프 범위의 확대, 분야 전문가와 사용자의 정식 평가, 다른 작물로의 통제된 이전 시험',
  'S:Overall, the study provides a reproducible', 'S:Future work should expand')

json.dump(T, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(M, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
md = ['# Wang 외(2026) 논문 리뷰 메모', '',
      'Wang, J., Feng, J., Wang, D., Tu, Y. (2026). Ontology-Constrained Knowledge Graph Construction and Relation-Grounded Question Answering for Specialty Crop Knowledge Services: A Jujube Industry Case Study. Applied Sciences, 16(15), 7810. https://doi.org/10.3390/app16157810', '',
      '- 메모 제목과 같은 색 형광펜으로 원문의 해당 문장을 표시함(Wang2026_메모작성본.pdf)',
      '- 메모에는 논문에 있는 내용만 적었음',
      '- 문단별 요지는 Wang2026_리뷰용.pdf의 가운데 칸에 있음(전문 번역이 아니라 요지)',
      '- 읽은 범위는 본문 1~27쪽(초록부터 결론까지)이며 부록과 참고문헌은 읽지 않았음', '']
for pg in sorted(M, key=int):
    md += ['---', '', '## %s쪽' % pg, '']
    for e in M[pg]: md += ['### ' + e['lead'][1:], '', e['ko'], '']
open(sys.argv[3], 'w', encoding='utf-8').write('\n'.join(md))
print('요지', sum(len(v) for v in T.values()), '메모', sum(len(v) for v in M.values()))
