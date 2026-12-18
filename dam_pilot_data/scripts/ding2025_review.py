#!/usr/bin/env python3
"""Ding 외(2025) SciToolAgent 논문의 쪽별 요지와 리뷰 메모를 JSON으로 쓰고, 메모 정리(md)를 만든다.
Ding, K., Yu, J., Huang, J., Yang, Y., Zhang, Q., Chen, H. (2025). SciToolAgent: a knowledge-graph-driven scientific agent for multitool integration.
Nature Computational Science, 5, 962-972. https://doi.org/10.1038/s43588-025-00849-y
읽은 판: arXiv:2507.20280v1(2025-07-27, 21쪽). 학술지 판은 받지 못했다. 쪽 번호는 arXiv 판의 것이다.
사용: python3 ding2025_review.py <요지.json> <메모.json> <메모_정리.md>
메모작성본은 문장 위치를 낱말 단위로 잡은 뒤 만든다(1단 편집):
  python3 memo_anchor_boxes.py <원문.pdf> <메모.json> <상자.json> <본문 왼쪽 끝>   (본문 왼쪽 끝이 홀수 쪽은 100, 짝수 쪽은 124.6이어서 쪽의 홀짝으로 나누어 두 번 돌리고 합쳤다)
  python3 build_paper_review_pdf.py <원문.pdf> <상자.json> <메모작성본.pdf> memo2
요지는 문단마다 전문을 옮기지 않고 요지만 적었다. 메모의 anchors 'S:문구'는 원문에서 그 문구로 시작하는 문장을 형광펜으로 칠한다.
읽은 범위: 본문 1~18쪽(서론, 결과, 논의, 방법). 참고문헌(19~21쪽)과 부록은 읽지 않았다."""
import json, sys
T = {}; M = {}


def P(page, lead, ko=''):
    T.setdefault(str(page), []).append({'lead': lead, 'ko': ko})


def E(page, t, ko, *a):
    M.setdefault(str(page), []).append({'lead': '#' + t, 'ko': ko, 'anchors': list(a)})


# ================================================================== 요지
P(1, '#제목·저자', 'SciToolAgent: 여러 도구를 통합하는 지식그래프 기반 과학 에이전트\nKeyan Ding 외 5명(저장대학교). Nature Computational Science, 2025, 5권, 962-972쪽 (이 파일은 arXiv 판)')
P(1, '#초록 (Abstract)')
P(1, 'Scientific research increasingly relies…', '과학 연구는 전문 계산 도구에 의존하지만 도구를 쓰려면 전문 지식이 필요하다. LLM은 여러 도구를 이어 쓰는 데 어려움이 있다. 생물·화학·재료 분야의 도구 수백 개를 자동으로 쓰는 LLM 에이전트 SciToolAgent를 제안한다. 핵심은 도구 지식그래프이며, 그래프 기반 검색 증강 생성으로 도구를 고르고 실행한다. 안전 점검 모듈을 넣었다. 평가 자료에서 기존 방법보다 높은 성능을 보였고, 네 가지 사례로 확인하였다.')
P(2, '#1. 서론 (Introduction)')
P(2, 'Scientific research increasingly depends…', '과학 도구가 복잡하고 다양해져 쓰기 어렵다. 초보 연구자는 전문성이 부족하다. AI로 도구 사용을 조직하는 접근이 유망하다.')
P(2, 'Large language models (LLMs)…', 'LLM에 분야 도구를 붙인 연구가 화학, 생물, 재료, 전자 설계, 역학에서 나왔다. 대부분 ReAct 틀 안에서 문맥 내 학습을 쓴다. 한계는 두 가지이다. 도구 수가 적고(보통 20개 미만), 안전과 윤리를 잘 고려하지 않는다.')
P(2, 'Current agent frameworks…', '단순한 문맥 내 학습은 도구 사이의 의존 관계를 고려하지 못한다. 의존 관계는 주로 순서 관계이다(한 도구의 출력이 다음 도구의 입력). 이를 고려하지 못하면 여러 단계의 작업에서 좋지 않은 해답이 나온다. SciToolAgent는 LLM을 계획자, 실행자, 요약자로 쓴다.')
P(3, '#그림 1', '(a) 도구 모음 (b) 도구 KG의 스키마: 도구마다 입력·출력 형식, 기능, 안전 수준 등 (c) 전체 흐름: 계획자가 KG 기반 검색으로 도구 사슬을 만들고, 실행자가 차례로 실행하고, 안전 점검을 거쳐, 요약자가 결과를 정리하고 필요하면 다시 계획하게 한다.')
P(3, 'key innovations…', '두 가지 핵심은 도구 지식그래프(SciToolKG)와 안전 모듈이다. KG는 도구의 의존 관계, 선행조건, 호환성을 명시적으로 모델링한다.')
P(3, 'We evaluate SciToolAgent…', '평가 자료 SciToolEval(531문항)에서 전체 정확도 94%로 기존 방법보다 10% 높다. 네 가지 사례 연구로 확인하였다.')
P(4, '#2. 결과 (Results)  2.1 개요')
P(4, 'SciToolAgent is an LLM-based agent…', '도구 KG가 LLM과 도구 사이를 매개한다. 도구에는 검색 엔진, 코드 실행기 같은 일반 도구와 분야 전문 도구가 있다. KG는 수작업으로 구축하였다. 계획자는 KG 기반 검색 증강 생성으로 도구 사슬을 만들고, 실행자는 차례로 실행하며 오류가 나면 다시 시도한다. 요약자는 결과를 종합하고, 풀지 못했다고 판단하면 계획자에게 다시 계획하게 한다.')
P(4, '#2.2 SciToolEval에서의 성능')
P(4, 'Dataset…', '531문항. Level-1은 도구 하나로 푸는 152문항, Level-2는 여러 도구가 필요한 379문항.')
P(4, 'Evaluation metrics…', '지표 세 가지: 통과율, 도구 계획 정확도(전문가가 확인한 기준 계획과 비교), 최종 답 정확도(표준 답과 비교).')
P(5, '#그림 2', '(a)~(c) 에이전트 다섯 가지의 비교, (d)~(f) SciToolAgent 안에서 기반 모델 다섯 가지의 비교. 5회 반복의 평균.')
P(5, 'correctness of the output…', '도구 계획 정확도와 최종 답 정확도는 GPT-4o가 기준과의 유사도를 평가한다.')
P(5, 'Baselines…', '비교 대상은 ReAct, Reflexion, CACTUS, ChemCrow. 공정한 비교를 위해 모두에게 전체 도구를 주었다.')
P(5, 'Foundation models…', '기반 모델은 GPT-4o(기본), o1, Qwen2.5-72B, Qwen2.5-7B와 그 미세조정 판.')
P(6, 'Result Analysis…', 'SciToolAgent가 모든 지표에서 앞선다. 여러 도구 문제에서 차이가 더 크다(최종 답 정확도가 ReAct보다 약 20%, Reflexion보다 약 10% 높음). ReAct와 Reflexion은 전체를 보는 계획 전략이 없다. KG와 도구 사슬로 계획 정확도가 오르고 시행착오가 준다.')
P(6, 'Fig. 2d-f show…', 'o1이 가장 좋고 GPT-4o가 그다음이며 비용 대비 가장 낫다. Qwen2.5-7B는 낮지만 KG로 만든 자료로 미세조정하면 약 10% 오른다.')
P(6, '#2.3 사례 연구', '네 가지: 단백질 설계와 분석, 화학 반응성 예측, 화학 합성과 분석, MOF 재료 선별.')
P(7, '#2.3.1 단백질 설계와 분석 (그림 3)', '질문 하나에 대해 다섯 단계의 도구 사슬을 계획하고 실행한 결과.')
P(8, 'In this case, we illustrate…', '서열 생성, 펼침 힘과 에너지 계산, 구조 예측, 진동수 계산, 2차 구조 분석을 차례로 실행하였다. ReAct와 Reflexion은 도구가 틀리거나 빠져 실패하였다.')
P(8, '#2.3.2 화학 반응성 예측', '분자 특징 세 가지로 분류기를 학습해 비교하고(전기적 기술자가 가장 좋음), 이어지는 질문에서 알고리즘 세 가지를 비교하였다(랜덤 포레스트가 가장 좋음). ReAct는 도구를 중복해 불렀고 Reflexion은 환각이 있었다.')
P(9, '#그림 4', '반응성 예측의 질문, 계획, 도구 사슬과 결과.')
P(10, '#2.3.3 화학 합성과 분석 (그림 5)', '반응 생성물 예측, 생성물 설명, 특허 검색, 안전 정보 조회를 이어서 실행한다.')
P(11, 'as shown in Fig. 5a…', '생성물 예측 → 표기 변환 → 설명 생성 → 특허 검색 → 안전 정보 조회. 페놀의 염소화에서는 안전 점검 모듈이 생성물을 유해 물질로 보고 경고하였다. ReAct와 Reflexion은 안전 점검이 없다.')
P(11, '#2.3.4 MOF 재료 선별', '열 안정성, CO2 흡착량, 가격의 세 조건으로 재료를 거른다. 가격 조회 도구가 CAS 번호를 입력으로 받으므로, 구조 파일을 SMILES로, 다시 CAS 번호로 바꾸는 도구를 먼저 부른다.')
P(12, '#그림 6', 'MOF 선별의 흐름과 결과. ReAct는 입력 오류, Reflexion은 환각이 있었다.')
P(13, '#3. 논의 (Discussion)')
P(13, 'SciToolAgent is an LLM-powered agent…', '장점은 KG로 도구의 의존 관계, 입력·출력 형식, 사용 맥락을 담은 것이다. 과제마다 도구 사슬을 만든다.')
P(13, 'One potential limitation…', '한계 1: KG를 수작업으로 구축하였다. 정리하고 갱신하는 노력 때문에 확장에 제약이 있다. 문헌이나 도구 문서에서 자동으로 뽑는 방법이 가능하다.')
P(13, 'Another challenge…', '한계 2: LLM의 능력에 의존한다. 상용 모델은 비용과 접근에 제약이 있다. 미세조정한 작은 모델은 격차를 일부 줄이지만 GPT-4o에 못 미친다.')
P(13, '#4. 방법 (Methods)')
P(14, '#4.1 도구 수집', '생물, 화학, 재료 분야에서 자주 쓰는 도구 500개 이상을 모았다.')
P(14, '#4.2 SciToolKG의 구축', '방향 그래프. 도구 노드와 속성 노드가 있고 간선이 둘을 잇는다. 구축은 세 단계이다: 도구의 특성 정리(목적, 기능, 입력·출력 형식, 분류, 출처, 안전 수준), 스키마 설계, 그래프 채우기. 도구 사이의 관계(입력·출력 형식의 공유, 순서 의존)를 명시적으로 넣었다. 전문가 검증으로 반복하여 다듬었다.')
P(14, '#4.3 SciToolEval의 구축')
P(15, '(1) Tool selection…', '세 단계: GPT-4o가 도구 설명을 보고 질문을 만든다. ReAct와 GPT-4o로 도구를 실행해 답을 만든다(그 질문에 필요한 도구만 준다). 분야 전문가 3명이 질문, 도구 사용, 답을 검토한다.')
P(15, '#4.4 구현  4.4.1 계획자 (Planner)', '질문으로 KG를 조회해 도구 사슬을 만든다. (1) 전체 그래프 검색: 질문과 도구 기능 트리플의 의미 유사도로 도구 k개를 고른다.')
P(16, 'of this step…', '(2) 부분 그래프 탐색: 고른 도구의 d홉 이웃에서 함께 써야 할 도구를 찾는다. (3) 결합과 순위: 두 유사도의 곱으로 상위 n개를 고른다. (4) 도구 사슬 생성: 고른 도구와 이웃 정보를 LLM에 주어 실행 순서를 만든다. d=3, k=5, n=10.')
P(16, '#4.4.2 실행자 (Executor)', '(1) 입력 준비: LLM이 현재 도구의 입력값을 뽑고, KG에 적힌 형식에 맞춘다. (2) 도구 실행: API를 부르고 과정을 기록한다.')
P(17, '(3) Error handling…', '(3) 오류가 나면 입력을 고쳐 다시 시도한다. (4) 안전 점검: 유해 화합물과 독성 단백질의 자료와 비교하여 유사도가 0.95를 넘으면 위험으로 표시한다. KG에 고위험으로 표시된 도구만 점검한다.')
P(17, '#4.4.3 요약자 (Summarizer)', '도구의 출력을 모아 최종 답을 만든다.')
P(18, '(2) Iterative refinement…', '결과가 만족스럽지 않으면 계획자에게 도구 사슬을 고치게 한다(도구의 추가, 삭제, 순서 변경, 재검색).')
P(18, '#4.4.4 기반 모델', 'Qwen2.5-7B를 LoRA로 미세조정하였다. 학습 지시문은 KG와 GPT-4o로 자동 생성하였고 사람이 검토하지 않았다. 계획자, 실행자, 요약자를 따로 미세조정하였다.')

# ================================================================== 메모 (논문에 있는 내용만 적는다. anchors는 메모의 줄에 해당하는 문장의 첫머리)
E(1, '초록의 요지',
  '- 생물, 화학, 재료 분야의 과학 도구 수백 개를 자동으로 쓰는 LLM 에이전트 SciToolAgent를 제안한다\n- 핵심은 도구 지식그래프이며, 그래프 기반 검색 증강 생성으로 도구를 고르고 실행한다\n- 안전 점검 모듈을 넣었다\n- 평가 자료에서 기존 방법보다 높은 성능을 보였다',
  'S:Here, we present SciToolAgent', 'S:At its core, SciToolAgent leverages', 'S:The agent also incorporates', 'S:Extensive evaluations on a')
E(2, '연구 배경',
  '- 과학 연구는 전문 계산 도구에 갈수록 의존한다\n- 도구가 복잡하고 다양해져 쓰는 데 장벽이 있다\n- 초보 연구자는 도구를 쓸 전문성이 부족할 수 있다',
  'S:Scientific research increasingly depends', 'S:While these tools have become', 'S:Beginner researchers may lack')
E(2, 'LLM과 도구를 결합한 기존 연구',
  '- 화학, 생물, 재료 등에서 LLM에 분야 도구를 붙인 연구가 나왔다\n- 대부분 ReAct 틀 안에서 문맥 내 학습으로 추론과 도구 실행을 결합한다',
  'S:Recent research has demonstrated promising', 'S:These systems typically leverage')
E(2, '기존 연구의 한계',
  '- 쓰는 도구의 수가 적다(보통 20개 미만)\n- 안전과 윤리를 잘 고려하지 않는다',
  'S:However, current approaches face two')
E(2, '도구 사이의 의존 관계',
  '- 단순한 문맥 내 학습은 도구 사이의 의존 관계를 고려하지 못한다\n- 의존 관계는 주로 순서 관계이다. 한 도구의 출력이 다음 도구의 입력이 되므로 실행 순서가 정확해야 한다\n- 이를 고려하지 못하면 여러 단계의 작업에서 좋지 않은 해답과 낮은 효율로 이어진다',
  'S:Current agent frameworks that rely', 'S:These dependencies are predominantly', 'S:The failure to account')
E(2, '연구 목적',
  '- 많은 과학 도구를 LLM과 통합하는 에이전트 SciToolAgent를 제안한다\n- LLM을 계획자(Planner), 실행자(Executor), 요약자(Summarizer)로 쓴다\n- 핵심은 두 가지이다: 수백 개 도구의 관계를 담은 도구 지식그래프(SciToolKG)와 안전 모듈',
  'S:In this study, we present', 'S:Specifically, SciToolAgent utilizes advanced', 'S:SciToolAgent introduces two')
E(3, '도구 지식그래프와 안전 모듈',
  '- 도구 KG는 도구의 의존 관계, 선행조건, 호환성을 명시적으로 모델링하여 도구의 선택과 조합을 돕는다\n- 안전 모듈은 실행 과정을 계속 살펴 해로운 결과를 막는다',
  'S:The SciToolKG enables informed tool', 'S:Our safety module continuously monitors')
E(3, '평가의 개요',
  '- 평가 자료 SciToolEval은 과학 문제 531개이다\n- 전체 정확도 94%로 기존 방법보다 10% 높다',
  'S:We evaluate SciToolAgent using', 'S:Quantitative analysis demonstrates')
E(4, '전체 구조',
  '- 기존 틀은 도구 사이의 의존을 보지 못해 실패하며, 도구 KG가 LLM과 도구 사이를 매개한다\n- 도구는 검색 엔진과 코드 실행기 같은 일반 도구와 분야 전문 도구이다\n- 도구 사이의 관계를 세우기 위해 KG를 수작업으로 구축하였다\n- KG는 계획 과정에서 도구의 선택과 조합을 결정하는 데 쓰인다',
  'S:While traditional frameworks often fail', 'S:The toolset involved in SciToolAgent', 'S:To establish the intricate relationships', 'S:This SciToolKG plays a crucial')
E(4, '세 구성요소',
  '- 계획자: KG 기반 검색 증강 생성으로 질문을 풀 도구 사슬을 만든다\n- 실행자: 도구를 차례로 실행하고 오류가 나면 다시 시도한다\n- 안전 점검 모듈이 도구의 해로운 응답을 찾는다\n- 요약자: 도구의 출력을 종합해 최종 답을 만든다\n- 풀지 못했다고 요약자가 판단하면 계획자에게 도구 사슬을 고치게 한다',
  'S:The Planner utilizes retrieve-augmented', 'S:The Executor implements these tools', 'S:A retrieve-based safety check', 'S:The Summarizer compiles and synthesizes', 'S:In case of failure to solve')
E(4, '평가 자료',
  '- 531문항이며 두 수준으로 나눈다\n- Level-1: 도구 하나로 푸는 152문항. Level-2: 여러 도구가 필요한 379문항',
  'S:Dataset: To quantitatively evaluate', 'S:The final dataset is divided', 'S:The process of dataset construction')
E(4, '평가지표',
  '- 통과율: 끝까지 수행한 질문의 비율\n- 도구 계획 정확도: 에이전트가 고른 도구와 순서를 전문가가 확인한 기준 계획과 비교\n- 최종 답 정확도: 최종 답을 표준 답과 비교',
  'S:Evaluation metrics: To rigorously assess')
E(5, '판정 방법',
  '- 도구 계획 정확도와 최종 답 정확도는 GPT-4o가 생성한 응답과 기준의 유사도를 평가한다',
  'S:For both tool planning accuracy')
E(5, '비교 대상',
  '- ReAct, Reflexion, CACTUS, ChemCrow와 비교하였다\n- ReAct는 생각, 행동(도구 선택), 관찰을 되풀이한다\n- 공정한 비교를 위해 비교 대상에도 전체 도구를 주었다',
  'S:Baselines: We compare SciToolAgent', 'S:The ReAct framework involves', 'S:While their default toolsets are limited')
E(5, '기반 모델',
  '- GPT-4o(기본), o1, Qwen2.5-72B를 썼다\n- 작은 모델 Qwen2.5-7B는 도구 학습용 지시문으로 미세조정하였다',
  'S:Foundation models: In our experiments', 'S:Additionally, we explore Qwen2.5-7B', 'S:Given its reduced inference capacity')
E(6, '에이전트 비교 결과',
  '- SciToolAgent가 모든 지표에서 다른 에이전트보다 높다\n- 여러 도구 문제에서 차이가 더 크다. 최종 답 정확도가 ReAct보다 약 20%, Reflexion보다 약 10% 높다\n- ChemCrow, CACTUS보다 두 수준 모두에서 10~12% 높다\n- 도구 하나 과제는 도구를 고르고 실행하고 답을 정리하면 된다. 여러 도구 과제는 여러 도구를 고르고 계획을 세워 정해진 순서로 실행해야 한다',
  'S:SciToolAgent outperformed the other agents', 'S:SciToolAgent demonstrates a more significant', 'S:Compared to ReAct-based agents', 'S:For the task of using a single tool', 'S:For the task of using multiple tools')
E(6, '차이의 원인',
  '- ReAct와 Reflexion은 여러 도구가 필요하고 후보 도구가 많을 때 계획과 실행에 한계가 있다\n- 두 방식 모두 전체를 보는 계획 전략이 없다\n- Reflexion은 시행착오가 많아 도구 계획 정확도가 낮다\n- SciToolAgent는 KG를 써서 도구 계획의 정확도를 높인다\n- 도구 사슬로 전체 관점에서 단계를 계획하여 시행착오 비용을 줄인다\n- 실행할 때 도구 사슬이 현재 하위 과제에 집중하게 한다',
  'S:Empirically, we observe that ReAct', 'S:Both approaches lack a comprehensive', 'S:Although Reflexion employs a feedback', 'S:SciToolAgent utilizes SciToolKG, significantly', 'S:Owing to the introduction', 'S:During tool execution, the chain-of-tools')
E(6, '기반 모델 비교 결과',
  '- o1이 모든 지표에서 가장 높고 GPT-4o가 그다음이다\n- Qwen2.5-72B는 도구 계획 정확도와 최종 답 정확도가 조금 낮다\n- Qwen2.5-7B는 특히 도구 계획에서 낮다\n- KG로 만든 자료로 미세조정한 Qwen2.5-7B는 약 10% 올라 큰 모델에 가까워진다\n- GPT-4o가 정확도와 비용의 균형이 가장 좋아 기본 모델로 썼다',
  'S:OpenAI o1 consistently outperforms', 'S:Qwen2.5-72B performs competitively', 'S:In contrast, Qwen2.5-7B shows', 'S:However, a finetuned version', 'S:Notably, GPT-4o achieves an optimal')
E(8, '사례 1: 단백질 설계와 분석',
  '- 여러 단계의 작업을 도구 사슬로 처리한다(서열 생성, 펼침 힘과 에너지, 구조 예측, 진동수, 2차 구조)\n- ReAct와 Reflexion은 도구가 틀리거나 빠져 이 과제를 풀지 못하였다',
  'S:In this case, we illustrate how', 'S:In contrast, the baseline methods ReAct')
E(8, '사례 2: 화학 반응성 예측',
  '- 아마이드 축합 반응의 반응성을 예측한다\n- 분자 특징 세 가지 가운데 전기적 기술자가 가장 좋았다\n- 이어지는 질문에서 알고리즘 세 가지를 전기적 기술자로 비교하였다\n- 랜덤 포레스트의 정확도가 가장 높았다\n- ReAct는 도구를 중복해 불렀고 Reflexion은 환각이 있었다',
  'S:In this case, we employ SciToolAgent', 'S:The results (Fig. 4d) indicate', 'S:Based on this finding, a follow-up', 'S:The results (Fig. 4e) reveal', 'S:Notably, ReAct encountered tool redundancy')
E(10, '사례 3: 화학 합성과 분석',
  '- 반응 예측, 생성물의 특성, 특허 확인, 안전성 평가를 이어서 자동으로 한다',
  'S:In this case, we demonstrate how')
E(11, '사례 3의 도구 사슬과 안전 점검',
  '- 반응 생성물을 예측하는 도구를 먼저 쓴다\n- 표기를 바꾸고 설명을 만든 뒤 특허를 검색하고 안전 정보를 조회한다\n- 페놀의 염소화에서는 안전 점검 모듈이 생성물을 유해 물질로 보고 경고하였다\n- ReAct와 Reflexion은 합성 과정에 안전 점검이 없다',
  'S:Specifically, SciToolAgent first employs', 'S:Following this, the agent converts', 'S:However, the internal safety check', 'S:Conversely, neither ReAct nor Reflexion', 'S:Next, the agent conducts a patent', 'S:Finally, for explosiveness assessment')
E(11, '사례 4: MOF 재료 선별',
  '- 열 안정성 예측, CO2 흡착량 예측, 가격 조회를 차례로 한다\n- 가격 조회 도구는 CAS 번호를 입력으로 받으므로, 구조 파일을 SMILES로, 다시 CAS 번호로 바꾼다(앞 도구의 출력이 뒤 도구의 입력이 되는 예)',
  'S:In response, SciToolAgent generates a plan', 'S:As the pricing retrieval tool requires')
E(12, '사례 4의 결과',
  '- 세 조건을 모두 만족하는 재료를 찾았다\n- ReAct는 입력 오류가, Reflexion은 환각이 있었다',
  'S:For instance, by filtering MOFs', 'S:In contrast, ReAct encountered input errors')
E(13, '장점',
  '- 도구의 의존 관계, 입력·출력 형식, 사용 맥락을 담은 KG로 다양한 도구를 통합한 것이 가장 큰 장점이다\n- 과제의 요구에 맞는 도구 사슬을 그때그때 만든다',
  'S:The primary advantage of SciToolAgent', 'S:By contrast, SciToolAgent can dynamically')
E(13, '한계 1: KG의 수작업 구축',
  '- KG를 수작업으로 구축한 것이 한계이다\n- 도구 정보를 정리하고 갱신하는 노력 때문에 확장에 제약이 있다\n- 문헌이나 도구 문서의 정보에서 자동으로 뽑는 방법으로 보완할 수 있다\n- 외부 도구를 넣기 쉽게 표준 API와 틀을 제공한다',
  'S:One potential limitation of SciToolAgent', 'S:Although SciToolKG captures relationships', 'S:Automated approaches, such as using', 'S:To facilitate extensibility, we provide')
E(13, '한계 2: LLM에 대한 의존',
  '- 성능이 바탕이 되는 LLM의 능력에 의존한다\n- 상용 모델은 비용과 기술 면에서 모든 연구자가 쓸 수 있는 것이 아니다\n- 분야 자료로 미세조정하면 공개 모델과 상용 모델의 격차를 일부 줄인다\n- 미세조정한 Qwen2.5-7B도 복잡한 도구 계획과 여러 단계 추론에서는 GPT-4o에 못 미친다',
  'S:Another challenge lies in the reliance', 'S:While proprietary models such as GPT-4o', 'S:Our experiments with open-source models', 'S:However, even with fine-tuning')
E(13, '향후 과제',
  '- KG의 유지를 자동화하고, 도구를 더 넣고, 공개 LLM의 능력을 높이는 것이 향후 과제이다',
  'S:Future work will focus on automating')
E(14, '도구 수집',
  '- 생물, 화학, 재료 분야에서 자주 쓰는 도구를 골랐다\n- 도구는 500개가 넘는다',
  'S:We then curated a list', 'S:The current toolset in SciToolAgent includes')
E(14, '도구 KG의 구조',
  '- 방향 그래프 G = (V, E)이다\n- 도구 노드는 도구 하나하나를, 속성 노드는 도구의 속성과 정보를 나타낸다\n- 도구 KG는 도구의 관계, 의존, 사용 방법을 구조화하여 담는 에이전트의 뼈대이다\n- 간선은 도구 노드와 속성 노드 사이의 의미 관계이다',
  'S:Formally, SciToolKG is represented', 'S:Specifically, the tool nodes represent', 'S:The Scientific Tool Knowledge Graph (SciToolKG) serves', 'S:The edges captures the semantic')
E(14, '도구 KG의 구축 절차',
  '- 세 단계이다: 도구의 특성 정리, 스키마 설계, 그래프 채우기\n- 특성 정리: 도구마다 목적, 기능, 입력·출력 형식, 분류, 출처, 안전 수준을 정한다\n- 이 속성은 주로 도구의 문서에서 가져왔다\n- 스키마: 도구와 속성을 노드로, 기능 의존 같은 관계를 간선으로 둔다\n- 채우기: 도구의 정보를 트리플로 넣는다\n- 도구 사이의 관계(입력·출력 형식의 공유, 순서 의존)를 명시적으로 넣었다\n- 전문가 검증으로 반복하여 다듬었다',
  'S:The construction of SciToolKG followed', 'S:The initial phase involved defining', 'S:These attributes were mainly derived', 'S:Then, a hierarchical schema', 'S:The final stage involved populating', 'S:In particular, relationships between tools', 'S:To ensure accuracy and usability')
E(15, '평가 자료의 구축',
  '- 질문 생성: 도구의 설명을 넣어 GPT-4o가 질문을 만든다\n- 답 생성: ReAct와 GPT-4o로 도구를 실행해 답을 만든다\n- 그 질문에 필요한 도구만 주어 도구 호출의 정확도를 높였다\n- 검토: 분야 전문가 3명이 질문, 도구 사용, 답을 검토한다\n- 최종 531문항. Level-1은 도구 하나로 하는 단순 조회, Level-2는 여러 도구를 차례로 또는 나란히 쓰는 문제이다',
  'S:For single tool calling', 'S:Once the questions are generated', 'S:Therefore, only the tools relevant', 'S:We invite three domain-specific experts', 'S:Finally, SciToolEval consists of 531', 'S:These questions cover single and multiple')
E(15, '계획자: 전체 그래프 검색',
  '- 계획자는 질문을 해석하고 KG를 조회하여 도구 사슬을 만든다\n- KG 기반 검색 증강 생성으로 필요한 도구를 찾고 순서를 정한다\n- 질문과 KG의 도구 기능 트리플 사이의 의미 유사도로 관련 도구를 고른다\n- 처음 고른 도구의 이웃(d홉)을 KG에서 살핀다',
  'S:It leverages LLMs to interpret', 'S:Specifically, a retrieve-augmented generation approach', 'S:This is achieved by calculating', 'S:(1) Full-graph retrieval', 'S:(2) Sub-graph exploration')
E(16, '계획자: 부분 그래프 탐색과 도구 사슬',
  '- 고른 도구의 이웃에서 함께 쓸 도구를 찾고, 두 유사도를 곱한 점수로 순위를 매긴다\n- 고른 도구와 KG의 이웃 정보를 LLM에 주어 도구 사슬을 만든다\n- 도구 사슬은 의존 관계와 기능에 맞는 순서가 되도록 한다\n- 설정: d = 3, k = 5, n = 10\n- 의미 유사도는 글 임베딩 벡터 사이의 코사인 거리로 잰다',
  'S:To optimize the utilization of these tools', 'S:Based on the selected tools and the neighborhood', 'S:This chain is optimized to ensure', 'S:Unless otherwise specified, the parameters', 'S:For measuring semantic similarity')
E(16, '실행자: 입력 준비',
  '- LLM이 현재 도구에 필요한 입력값을 뽑는다\n- 입력은 KG에 기록된 도구의 형식에 맞춘다\n- 실행자는 계획한 도구 사슬을 실행하고 입력, 실행 과정, 오류를 다룬다\n- 도구의 API를 불러 실행하고 과정을 살핀다',
  'S:The Executor uses LLMs to extract', 'S:Inputs are formatted according', 'S:The Executor aims to ensure', 'S:(2) Tool execution')
E(17, '실행자: 오류 처리와 안전 점검',
  '- 오류가 나면 정해 둔 규칙으로 입력을 고친다\n- 유해 화합물과 독성 단백질을 모은 안전 자료를 만들어 결과와 비교한다\n- KG에 고위험으로 표시된 도구만 안전 점검을 거친다\n- 안전 자료와의 유사도가 0.95를 넘으면 위험할 수 있는 결과로 표시한다',
  'S:When an error is detected', 'S:To this end, we first construct', 'S:To ensure the efficiency of execution', 'S:exceeds a certain threshold')
E(17, '요약자: 출력의 종합',
  '- 실행이 끝나면 도구의 출력을 모아 최종 답을 만든다\n- 문제를 푸는 과정이 성공했는지 평가하고, 필요하면 계획자에게 도구 사슬을 고치게 한다',
  'S:After execution, the Summarizer compiles', 'S:It also assesses the success')
E(18, '요약자: 다시 계획하기',
  '- 결과가 만족스럽지 않으면 계획자에게 계획을 고치게 한다\n- 실패의 원인을 찾고 도구 사슬의 수정(추가, 삭제, 순서 변경, 재검색)을 제안한다',
  'S:If the initial chain-of-tools fails', 'S:This refinement involves identifying')
E(18, '작은 모델의 미세조정',
  '- 학습 지시문은 평가 자료와 같은 방식으로 KG와 GPT-4o를 써서 자동 생성하였다\n- 지시문은 양이 많으나 사람이 검토하지 않았다\n- LoRA로 Qwen2.5-7B를 미세조정하였다\n- 계획자, 실행자, 요약자를 따로 미세조정하였다\n- 미세조정으로 지시를 따르는 능력이 크게 올랐다',
  'S:The instruction generation process is similar', 'S:This approach yields a large number', 'S:We fine-tuned Qwen2.5-7B using', 'S:Separate fine-tuning was conducted', 'S:This fine-tuning process significantly')

json.dump(T, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(M, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
md = ['# Ding 외(2025) 논문 리뷰 메모', '',
      'Ding, K., Yu, J., Huang, J., Yang, Y., Zhang, Q., Chen, H. (2025). SciToolAgent: a knowledge-graph-driven scientific agent for multitool integration. Nature Computational Science, 5, 962-972. https://doi.org/10.1038/s43588-025-00849-y', '',
      '- 읽은 판은 arXiv 판(arXiv:2507.20280v1, 21쪽)이며 쪽 번호도 arXiv 판의 것임. 학술지 판과 문장이나 수치가 다를 수 있음',
      '- 메모 제목과 같은 색 형광펜으로 원문의 해당 문장을 표시함(Ding2025_메모작성본.pdf)',
      '- 메모에는 논문에 있는 내용만 적었음',
      '- 문단별 요지는 Ding2025_리뷰용.pdf의 가운데 칸에 있음(전문 번역이 아니라 요지)',
      '- 읽은 범위는 본문 1~18쪽이며 참고문헌과 부록은 읽지 않았음', '']
for pg in sorted(M, key=int):
    md += ['---', '', '## %s쪽' % pg, '']
    for e in M[pg]:
        md += ['### ' + e['lead'][1:], '', e['ko'], '']
open(sys.argv[3], 'w', encoding='utf-8').write('\n'.join(md))
print('요지', sum(len(v) for v in T.values()), '메모', sum(len(v) for v in M.values()), '형광펜 문장', sum(len(e['anchors']) for v in M.values() for e in v))
