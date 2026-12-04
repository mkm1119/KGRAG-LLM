#!/usr/bin/env python3
"""Han 외(2026) 수리 지식 질의응답 논문의 쪽별 요지와 리뷰 메모를 JSON으로 쓴다.
Han, X., Liu, B., Yang, Z., Tang, W. (2026). Study on the application of knowledge graph and large language model in question answering
on water conservancy knowledge field. Earth Science Informatics, 19, 88. https://doi.org/10.1007/s12145-026-02140-8
사용: python3 han2026_review.py <요지.json> <메모.json>
요지는 문단마다 전문을 옮기지 않고 요지만 적었다. 메모의 anchors 'S:문구'는 원문에서 그 문구가 있는 문단을 형광펜으로 칠한다."""
import json, sys
T = {}; M = {}


def P(page, lead, ko=''):
    T.setdefault(str(page), []).append({'lead': lead, 'ko': ko})


def E(page, t, ko, *a):
    M.setdefault(str(page), []).append({'lead': '#' + t, 'ko': ko, 'anchors': list(a)})


# ================================================================== 요지
P(1, '#제목·저자', '수리 지식 질의응답에서 지식그래프와 대규모 언어모델의 적용 연구\nXubo Han, Bing Liu, Zhengyu Yang, Wenzhe Tang(칭화대 수리공학과, 중국수리수전과학연구원 등)\nEarth Science Informatics (2026) 19:88')
P(1, '#초록 (Abstract)')
P(1, 'Accurate question answering…', 'KG는 수리 분야 질의응답의 바탕이 되지만 자료 구조가 복잡하고, 학습 자료를 사람이 표시하는 비용이 크며, 규칙이나 그래프만으로 만든 시스템은 답할 수 있는 범위가 좁다.\n이 연구는 KG, 문서 지식베이스, LLM을 묶은 시스템을 만들었다. 질문에 따라 경로를 고른다. KG에 있는 지식은 틀에 맞춘 조회로 답하고, 문서에 있는 내용은 유사도로 찾은 문서를 LLM이 요약하여 출처와 함께 답하며, 나머지는 LLM이 직접 답한다.\n결과: 개체명 인식 F1 91.5%, 개체 연결 1순위 정확도 7.2%p 향상, 질문 500개에 대한 전체 정확도 86.4%')
P(1, '#서론 (Introduction)')
P(1, 'Question answering (QA) systems…', '질의응답 시스템은 지식을 어디에 저장하느냐에 따라 KG, 지식베이스, 일반 문서를 쓴다. KG는 개체 사이의 관계를 담아 조회와 추론에 유리하다.')
P(2, 'domains possess independent…', '분야마다 KG와 문서 저장소가 따로 있고, 이를 대상으로 한 질의응답 시스템이 농업, 원격탐사, 수리 분야에 쓰이고 있다.')
P(2, 'In recent years, driven by…', '중국의 스마트 수리 사업과 디지털 트윈 유역 사업에서 KG를 쓴 사례들(수리 대상과 지식의 연결, 태호의 수량 변화 분석, 장강 디지털 트윈의 지식 플랫폼, 비상 계획 생성)을 든다.')
P(2, 'Despite these advances…', '남은 문제 네 가지: ① 자료 구조가 복잡하고 조건이 붙은 여러 단계 질의가 많다. ② 딥러닝 모델은 사람이 표시한 학습 자료가 많이 필요하다. ③ KG 하나나 문서 하나만 쓰는 시스템은 한쪽 질문에 약하다. ④ 주된 지식 저장소에 답이 없으면 응답하지 못한다.')
P(2, 'To address the above issues…', '기여: (1) 기존 KG에서 틀로 학습 자료를 자동 생성하는 방법(5만 쌍), (2) 개체의 인기도를 가중한 개체 연결 알고리즘')
P(3, '(3) An extensible QA system…', '(3) KG, 문서 지식베이스, LLM을 묶고 경로를 고르는 구조, (4) 구성요소별 지표와 전체 정확도, 구성요소 제거 실험을 포함한 평가')
P(3, '#방법 (Methods)')
P(3, 'The overall framework…', '전체 구조(그림 1): 질문 분석이 사용자의 질문과 의도를 파악하고, 답변 생성이 그 결과에 따라 지식을 찾아 답을 만든다.')
P(3, '#개체명 인식 모델, 개체 순위 알고리즘', '개체명 인식 모델은 질문에서 개체 표현을 찾는다. 개체 순위 알고리즘은 찾은 표현마다 KG에서 알맞은 후보 개체를 골라 연결한다.')
P(3, '#그림 1', '네 단계(개체명 인식, 개체 연결, 의도 인식, 답변 생성)와 세 가지 답변 경로(KG, 문서+RAG, LLM 단독)')
P(4, '#의도 인식 모델, 지식베이스, 지식그래프', '의도 인식은 정해진 범주 가운데 하나로 분류하는 문제로 둔다. 지식베이스는 사용자가 넣은 문서를 조각으로 나눈 것으로, 고정된 KG를 보완하는 갱신 가능한 저장소다. KG는 개체 50만 개 이상, 관계 120만 개 이상이며 Neo4j에 저장하고 Cypher로 조회한다.')
P(4, '#LLM', 'LLM(ChatGLM2-6B)은 자료 보안과 응답 속도를 위해 내부에 설치했다. LLM은 답변 생성 단계에만 쓰고, 개체 추출과 의도 인식은 미세조정한 작은 전용 모델로 한다.')
P(4, '#핵심 기술: 개체명 인식 모델', '개체와 관계를 함께 뽑는 PRGC 구조를 쓰고, 인코더를 중국어 사전학습 모델(RoBERTa-Large)로 바꿨다.')
P(4, 'Dataset construction for NER…', '학습 자료 만들기 ①: 업무 요구에 맞춰 질문 틀 20개를 만들고 틀마다 범주를 붙였다(범주 6개).')
P(5, '2) Retrieve all entities…', '② KG의 개체를 범주에 맞게 틀에 채우고 채운 위치를 기록해 4만 건을 만들었다. ③ 무작위 가림, 삭제, 삽입, 동의어 치환으로 5만 건으로 늘렸다.\n학습 80%, 검증 10%, 시험 10%로 나눴다. 시험 묶음은 사람이 검토하여 표현이 실제와 같은지, 학습 묶음과 같은 틀이 없는지 확인했다. 최종 평가에는 전문가 면담에서 모은 실제 질의 200개를 더했다.')
P(5, '#의도 인식 모델', '문장 전체를 대표하는 토큰의 표현에 분류층을 붙여 여섯 범주로 분류한다(그림 3).')
P(6, 'Dataset construction for intent…', '의도 인식 학습 자료: 질문과 추출한 개체를 이어 붙인 것을 입력으로, 틀의 범주를 정답으로 쓴다. 같은 비율로 나누고 시험 묶음은 실제 질의의 분포와 맞는지 사람이 확인했다.')
P(6, 'Entity ranking algorithm…', '개체 유사도 계산 방법 세 가지(사전 기반, 통계 기반, 이 연구의 임베딩과 인기도 결합)를 든다.')
P(6, '#시스템의 구성', '처리 순서: 개체 추출, 개체 연결, 의도 인식, 답변 생성. 의도와, KG와 지식베이스에서 정보를 얻을 수 있는지에 따라 세 경로 중 하나를 고른다.')
P(6, 'Entity extraction…', '개체명 인식 모델의 시험 묶음 성능: 정밀도 92.3%, 재현율 90.7%, F1 91.5%')
P(6, 'Entity linking…', '개체 연결 ①: KG의 모든 개체를 벡터로 바꿔 Faiss에 저장한다.')
P(7, '#그림 4', '시스템 흐름(a)과 KG 경로(b), 문서 경로(c), LLM 경로(d)의 예')
P(7, '(2) For each entity mention…', '② 표현마다 가까운 후보 5개를 찾는다. ③ 후보의 연결 수(들어오고 나가는 관계의 수)로 인기도 점수를 계산한다. ④ 유사도와 인기도 점수를 더해 다시 순위를 매긴다.\n주석 2,000건에서 1순위 정확도가 78.4%에서 85.6%로 올랐다.')
P(8, 'Intent recognition…', '의도 인식 모델의 시험 묶음 성능: 가중 평균 F1 93.8%')
P(8, '#답변 생성', '· KG 경로: 연결한 개체로 Cypher 질의를 실행하여 개체나 경로를 답으로 돌려준다.\n· 문서 경로(RAG): 파일 150개(저수지 운영 매뉴얼 50, 과거 홍수 보고서 60, 규정과 논문 40)를 조각 약 18,500개로 나눴다. 가까운 조각 3개를 찾고, 유사도가 0.65보다 낮으면 LLM 경로로 넘긴다. LLM이 출처와 함께 요약한다.\n· LLM 경로: 질문과 연결한 개체의 속성을 프롬프트로 넣는다. 환각 위험이 있어 일반 지식 질문에만 쓰고, 운영이나 안전에 관한 질문은 KG와 문서에서 근거를 얻지 못하면 답하지 않게 했다.')
P(8, '#실험 평가')
P(8, 'Quantitative evaluation…', '평가 세트: 질문 500개(의도 범주 6개). 200개는 전문가 면담과 시스템 로그에서 모은 실제 질의, 300개는 틀에서 만든 뒤 표현이 자연스러운지 사람이 확인한 것이다. 분야 전문가 3명이 최종 답이 맞는지 판정했다.')
P(9, 'Performance on real vs. synthetic…', '실제 질의 84.5%, 틀에서 만든 질의 87.7%. 전체 86.4%. 경로별로는 KG 94.2%, 문서(RAG) 87.5%, LLM 단독 77.0%, 혼합·모호 82.0%')
P(9, 'Sensitivity to retrieval threshold…', '유사도 기준을 0.4~0.9로 바꿔 보니 0.65에서 문서 경로의 정확도가 가장 높았다. 낮추면 무관한 문맥이 들어오고, 높이면 LLM 경로로 넘어가는 경우가 늘어난다.')
P(9, 'Ablation…', '구성요소 제거: 인기도를 넣으면 개체 연결 정확도가 78.4%에서 85.6%로 오른다(통계적으로 유의). KG만 쓰면 질문의 절반에 답하지 못하고(전체 48.4%), LLM만 쓰면 73.5%, 제안한 시스템은 86.4%이다.')
P(9, 'LLM evaluation…', 'LLM 경로의 일반 지식 질문 50개를 다른 모델로도 시험했다(72.0%, 76.0%, 80.0%). 경로를 고르는 구조는 모델에 묶이지 않는다고 본다.')
P(10, '#표 3', '경로별 질문 예, 답을 만드는 방식, 돌려준 답, 응답 시간(모두 1초 미만)')
P(10, 'Failure mode analysis…', '실패 유형을 구성요소별로 다섯 가지로 나눴다(표 4).')
P(11, '#표 4', '① 개체명 인식 오류(표기가 다른 이름을 놓침), ② 개체 연결 모호(같은 이름의 다른 개체), ③ 의도 오분류(다른 경로로 감), ④ 검색 누락(답이 두 조각에 걸치거나 표현이 다름), ⑤ LLM 환각. 유형마다 대응 방법을 적었다.')
P(11, 'Demonstration…', '시스템을 온라인에 배포했다. KG 경로가 맡는 질문은 홍수 조절 운영 규칙과 과거 홍수 사례의 두 종류이다.')
P(11, '#결론과 전망', '(1) 기존 KG로 학습 자료를 만드는 방법, (2) 인기도를 넣은 개체 연결 알고리즘')
P(12, '(3) By integrating LLM…', '(3) LLM을 묶어 새로 넣은 문서에 대한 질문과 그 밖의 질문에도 답할 수 있게 했다. 전체 정확도 86.4%')
P(12, 'However, although…', '한계: ① KG가 수리 지식 전체를 덮지 못한다. ② 문서 검색 성능이 조각 나누는 방법과 문서 품질에 좌우된다. ③ LLM 단독 경로는 환각 위험이 있고 검증할 수 없다.')
P(12, 'Future research…', '앞으로: 문서에서 온톨로지를 자동으로 배워 KG를 넓히고, 검색을 혼합 방식으로 바꾸고, LLM의 답을 믿을 수 있는 지식과 대조하는 검증 단계를 넣는다.')

# ================================================================== 메모
E(1, '연구 목적',
  '- KG, 문서 지식베이스, LLM을 묶어 수리 분야 질문에 답하는 시스템을 만들었다\n- 질문에 따라 KG 조회, 문서 검색(RAG), LLM 단독의 세 경로 중 하나로 답한다\n- 질문 500개에 대한 전체 정확도는 86.4%이다',
  'S:research of an extensible water conservancy', 'S:to provide direct text answers')
E(2, '기존 시스템의 문제',
  '- 학습 자료를 사람이 표시하는 비용이 크다\n- KG만 쓰면 KG에 없는 질문에 약하고, 문서만 쓰면 관계를 따라가는 질문에 약하다\n- 주된 저장소에 답이 없으면 응답하지 못한다\n→ 우리도 KG 조회를 기본으로 하고 문서 검색을 붙이는 구조라 같은 문제를 갖는다',
  'S:industry are characterized by complex data', 'S:complex reasoning over structured', 'S:To address the above issues')
E(4, 'LLM을 어디에 쓰는가',
  '- LLM(6B, 내부 설치)은 답변 생성에만 쓴다\n- 개체 추출과 의도 인식은 미세조정한 작은 전용 모델이 한다\n- 이유: 결과가 일정하고, 비용이 적고, 빠르다\n→ 우리도 조회는 규칙으로 하고 LLM은 질문 해석과 답변 작성에 쓴다. 이 논문은 질문 해석도 LLM에 맡기지 않았다는 점이 다르다',
  'S:reasoning, and natural language generation are', 'S:recognition, we employ lightweight')
E(4, '질문 틀',
  '- 업무 요구에 맞춰 질문 틀 20개를 만들고 범주 6개를 붙였다\n→ 우리 검증 세트의 ② 질문 만들기와 같은 방식이다',
  'S:existing water conservancy knowledge graph')
E(5, '틀에 KG의 개체를 채워 자료를 만든다',
  '- KG의 개체를 범주에 맞게 틀에 채워 4만 건, 문장 변형으로 5만 건\n- 학습 80%, 검증 10%, 시험 10%\n- 시험 묶음은 사람이 검토: 표현이 실제와 같은지, 학습 묶음과 같은 틀이 없는지\n- 실제 질의 200개를 최종 평가에 더했다\n→ ⑤ 학습용·검증용 나누기의 근거. 같은 틀이 양쪽에 있으면 안 된다',
  'S:populated entities to form the entity extraction', 'S:Perform Easy Data Augmentation', 'S:manually reviewed to ensure it reflects realistic')
E(6, '의도 인식 자료도 같은 방식',
  '- 질문과 개체를 이어 붙여 입력으로, 틀의 범주를 정답으로 쓴다\n- 시험 묶음은 실제 질의의 분포와 맞는지 사람이 확인했다',
  'S:test set manually verified for distribution consistency')
E(8, '경로별 답변과 답하지 않는 경우',
  '- KG 경로: Cypher 질의로 개체나 경로를 돌려준다\n- 문서 경로: 가까운 조각 3개, 유사도 0.65 미만이면 LLM 경로로 넘긴다\n- LLM 경로: 일반 지식 질문에만 쓴다\n- 운영이나 안전에 관한 질문은 KG와 문서에서 근거를 못 얻으면 답하지 않는다\n→ 우리 세트에 "자료에 없음"이 정답인 질문을 넣는 것과 이어진다',
  'S:soning. Specific entities or paths are returned', 'S:18,500 text chunks', 'S:cal queries, the system is configured to provide')
E(8, '평가 세트와 채점',
  '- 질문 500개, 의도 범주 6개\n- 200개는 실제 질의(면담, 로그), 300개는 틀에서 만든 뒤 사람이 표현을 확인\n- 분야 전문가 3명이 최종 답이 맞는지 판정\n- 미리 만든 정답이 있었는지는 적혀 있지 않다\n→ 우리는 정답을 미리 만들어 두기로 했다. 이 부분은 이 논문과 다르다',
  'S:200 questions that required mixed', 'S:generated from templates and manually verified', 'S:was evaluated by three domain experts')
E(9, '나눠서 본 결과',
  '- 실제 질의 84.5%, 틀 질의 87.7%. 틀로 만든 질문이 조금 쉽다\n- 경로별: KG 94.2%, 문서 87.5%, LLM 단독 77.0%\n- KG만 쓰면 절반에 답하지 못한다(전체 48.4%)\n→ ⑥ 채점에서 정확도를 범주별, 경로별로 나눠 보는 근거',
  'S:significantly outperforms the LLM-only system', 'S:the other half, demonstrating the critical need')
E(10, '실패를 구성요소별로 나눈다',
  '- 개체명 인식 오류, 개체 연결 모호, 의도 오분류, 검색 누락, LLM 환각\n- 유형마다 어느 구성요소의 문제인지와 대응 방법을 붙였다\n→ ⑥ 원인 가리기의 근거. 다만 건수는 나와 있지 않다',
  'S:we identify five common failure scenarios')
E(12, '논문이 밝힌 한계',
  '- KG가 분야 전체를 덮지 못한다\n- 문서 검색은 조각 나누는 방법과 문서 품질에 좌우된다\n- LLM 단독 경로는 환각 위험이 있고 검증할 수 없다',
  'S:the existing water', 'S:and lacks verifiability, which is a significant')
E(12, '우리 검증에 가져올 것과 못 가져올 것',
  '가져올 것\n- 틀에 KG의 값을 채워 질문을 만든다\n- 시험 쪽에 학습 쪽과 같은 틀을 넣지 않는다\n- 실제 질의를 따로 모아 틀 질의와 점수를 비교한다\n- 정확도를 범주별, 경로별로 나눠 본다\n\n못 가져올 것\n- 정답을 미리 만들지 않고 전문가가 답을 보고 판정했다. 같은 세트로 여러 번 채점하기 어렵다\n- 실패 유형의 건수가 없어 어느 단계가 가장 약한지는 알 수 없다')

json.dump(T, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(M, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('요지', sum(len(v) for v in T.values()), '메모', sum(len(v) for v in M.values()))
