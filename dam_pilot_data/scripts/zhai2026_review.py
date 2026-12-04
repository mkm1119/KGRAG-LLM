#!/usr/bin/env python3
"""Zhai 외(2026) WaterRAG 논문의 쪽별 요지와 리뷰 메모를 JSON으로 쓰고, 메모 정리(md)를 만든다.
Zhai, M., Zeng, Q., Qiu, R., Li, J., Zhu, Q., Waite, T. D., Ni, B.-J., Duan, H. (2026). WaterRAG: A Multiagent Retrieval-Augmented Generation
Framework to Support Water Industry Transitions to Net-Zero. Environmental Science & Technology, 60, 11529-11541. https://doi.org/10.1021/acs.est.5c15806
사용: python3 zhai2026_review.py <요지.json> <메모.json> <메모_정리.md>
메모작성본은 문장 위치를 낱말 단위로 잡은 뒤 만든다:
  python3 memo_anchor_boxes2.py <원문.pdf> <메모.json> <상자.json> 51.5 315.4
  python3 build_paper_review_pdf.py <원문.pdf> <상자.json> <메모작성본.pdf> memo2
요지는 문단마다 전문을 옮기지 않고 요지만 적었다. 메모의 anchors 'S:문구'는 원문에서 그 문구가 있는 문단을 형광펜으로 칠한다.
읽은 범위: 본문 1~11쪽. 부록(Supporting Information)은 읽지 않았다."""
import json, sys
T = {}; M = {}


def P(page, lead, ko=''):
    T.setdefault(str(page), []).append({'lead': lead, 'ko': ko})


def E(page, t, ko, *a):
    M.setdefault(str(page), []).append({'lead': '#' + t, 'ko': ko, 'anchors': list(a)})


# ================================================================== 요지
P(1, '#제목·저자', 'WaterRAG: 물 산업의 탄소중립 전환을 지원하는 다중 에이전트 검색 증강 생성 프레임워크\nMudi Zhai 외 7명. Environmental Science & Technology, 2026, 60권, 11529-11541쪽')
P(1, '#초록 (Abstract)')
P(1, 'Achieving net-zero carbon…', '하수처리의 탄소중립에는 여러 분야의 정보를 모아야 하는데, 일반 LLM은 이 분야의 전문 지식이 부족하다. 논문 7,637편과 공학 자료 11종을 지식 저장소로 삼고, 검색·검토·평가 에이전트가 협력하는 WaterRAG를 제안한다. 질문 370개에서 답의 정확성 통과율이 80.5%로, GPT-4.1 단독(64.9%)보다 높다.')
P(1, '#서론 (Introduction)')
P(1, 'As the fifth-largest source…', '하수 부문은 온실가스의 주요 배출원이고 여러 나라가 2050년 탄소중립을 약속했다. 관련 근거가 수천 편의 논문과 공학 문서에 흩어져 있어 일관된 답을 얻기 어렵다.')
P(1, 'Large language models…', '일반 LLM은 전문 분야에서 지식이 부족하다.')
P(2, 'engineering problems…', '미세조정으로 분야 지식을 넣은 연구(WaterGPT)가 있다.')
P(2, 'Although recent studies…', '미세조정의 한계: 큰 모델은 비용이 크고, 작은 모델은 큰 일반 모델을 넘지 못한다. 지식이 모델의 내부 값에 암묵적으로 저장되어 학습이 어렵고, 지어낸 답이 나오기 쉽다.')
P(2, 'Beyond fine-tuning…', '검색 증강 생성(RAG)은 밖에서 찾아온 자료를 근거로 답하므로 지어낸 답이 줄고 출처를 제시할 수 있다. 여러 에이전트가 협력하는 방식이 다른 분야에서 성과를 냈으나, 하수 분야에는 없었다.')
P(2, 'Here, we introduce WaterRAG…', '하수처리와 탄소 배출 관리를 위한 다중 에이전트 RAG인 WaterRAG를 제안한다.')
P(3, 'wastewater by grounding…', '단독 LLM, 단순 RAG, WaterRAG를 분야 과제로 비교 평가했다.')
P(3, '#방법 (Methods): 자료 준비', '2000년~2025년 7월의 논문을 세 주제로 모으고 GPT-4.1로 제목과 초록을 읽어 무관한 것을 걸렀다. 교과서, 지침, 표준 등 공학 자료 11종을 더해 논문 7,637편과 공학 문서 11종의 저장소를 만들었다. 문서는 문장 경계를 지켜 256토큰 이하의 조각으로 나누고 앞 조각의 두 문장을 겹쳤다.')
P(3, '#WaterRAG의 전체 흐름', '저장소 구축, 검색, 생성의 세 단계(그림 1). 조각을 벡터로 바꿔 색인한다. 질문이 오면 가까운 조각 30개를 찾고, LLM이 다시 순위를 매겨 10개를 남긴다. 남긴 조각, 질문, 조각에 충실하게 답하라는 지시를 LLM에 주어 답을 만든다.')
P(4, 'generated answer and relevant…', '질의응답에는 검색을 한 번 하고, 답을 만드는 LLM 세 가지(Llama-3.1-8B, GPT-4o, GPT-4.1)를 시험했다. 단순 RAG, 인터넷 검색을 쓰는 GPT-4.1과도 비교했다.')
P(4, '#다중 에이전트 흐름', '리뷰 작성 과제에서는 검색, 검토, 평가 에이전트가 반복한다(그림 2). 평가 에이전트가 빠진 정보를 지적하면 검색 에이전트가 다시 찾는다. 점수가 9를 넘거나 4회에 이르면 멈춘다.')
P(4, '#WaterRAG의 평가', '표준 답이 있는 질문 370개를 구성했다. 138개(객관식 90, 서술형 48)는 GPT-4.1에 세 주제의 문헌을 주어 생성했다.')
P(5, '46 questions) and then manually…', '생성한 문항은 전문가가 걸러, 너무 쉽거나 모호하거나 실무를 대표하지 않는 것을 뺐다. 232개(객관식 114, 서술형 118)는 기존 문제집에서 모았다.')
P(5, 'We employed LLM-as-a-Judge…', '답의 품질과 검색의 품질을 LLM이 채점했다. 별도의 GPT-4.1이 채점자이다. 답의 지표는 정확성과 관련성이다. 객관식은 고른 선택지를 정답과 맞춰 보고, 서술형은 LLM 채점 점수가 0.5 이상이면 통과이다. 정확성 통과율은 맞은 답의 수를 전체 문항 수로 나눈 값이다. 관련성은 기준값 0.9이다. 검색의 품질은 충실성, 문맥 정밀도, 문맥 재현율, 문맥 관련성으로 평가했다.')
P(5, 'To validate the reliability…', 'LLM 채점의 신뢰도를 확인하기 위해 문항의 10%를 무작위로 뽑아 LLM과 사람 전문가가 함께 채점했다. Cohen의 Kappa는 약 0.8이다.')
P(5, 'To evaluate the performance… review', '리뷰 과제 10개는 정답이 하나로 정해지지 않으므로 사람 전문가와 LLM이 함께 평가했다.')
P(6, '#결과와 논의: 질의응답', '관련성 통과율은 모두 90%를 넘는다. 정확성 통과율은 단독 LLM이 38.79%(Llama-3.1-8B), 57.82%(GPT-4o), 64.91%(GPT-4.1)이고, WaterRAG를 쓰면 64.12%, 77.87%, 80.51%가 된다. 작은 모델에서 향상 폭이 더 크다.')
P(6, 'For example, as shown in Question 1…', '질문 네 개의 예(그림 4). 단독 모델은 틀린 선택지를 골랐고 WaterRAG는 여러 문헌을 종합해 맞는 답과 수치를 제시했다.')
P(6, 'We further analyzed the incorrect…', 'WaterRAG가 틀린 답을 분석해 세 원인으로 나눴다. 검색 실패 46%, 지식 저장소에 자료가 없음 38%, 추론 오류나 지어낸 답 16%. 틀린 답의 84%가 근거 부족에서 나왔다.')
P(7, 'Retrieval failure primarily…', '검색 실패는 질문의 표현과 문헌의 표현이 다를 때 주로 생겼다(예: "폐수에서 자원을 회수한 고대의 방법"과 "사람의 배설물을 비료로"). 자료 없음은 매우 구체적인 공학 실무 질문에서 생겼다. 추론 오류는 계산 문제에서 주로 생겼다.')
P(7, '#WaterRAG의 검색', '단독 GPT-4.1 대비 향상: WaterRAG 15.6, 단순 RAG 7.89, 인터넷 검색 3.54. 통과율은 WaterRAG 80.51%, 단순 RAG 72.80%, 인터넷 검색 68.45%. 검색 지표에서는 문맥 재현율이 0.80에서 0.93으로 가장 크게 올랐다.')
P(8, 'the ablation results…', '의미 단위로 조각을 나누면 11.94%, 재순위화를 넣으면 12.98% 오른다. 문헌에서 만든 138문항 가운데 120문항에서 표준 답과 같은 문헌을 찾았다(단순 RAG는 92문항).')
P(8, '#리뷰 생성', '리뷰 과제 10개에서 LLM 채점은 WaterRAG 9.45, 단순 RAG 8.51, GPT-4.1 7.33이고, 사람 전문가의 평가도 같은 순서이다(7.77, 6.32, 5.17).')
P(9, 'resource-intensive…', '리뷰 하나에 13.65분, 0.39달러가 든다. 인용한 문헌 수는 평균 46.8편으로 단순 RAG(23.6편)보다 많다.')
P(10, '#사례 연구', '하수처리장 한 곳의 자료를 주고 탄소중립 방안을 묻는 사례. 개념 검증이며 현장 적용이나 운영 검증은 아니라고 밝혔다.')
P(11, '#시사점', '일반 LLM은 하수처리 분야에서 지식의 한계가 있다. 실무자와의 긴밀한 상호작용과 반복이 필요하다.')

# ================================================================== 메모 (논문에 있는 내용만 적는다. anchors는 메모의 줄에 해당하는 문장의 첫머리)
E(1, '연구 배경',
  '- 탄소중립에 필요한 근거가 수천 편의 논문과 공학 문서에 흩어져 있어 일관된 답을 얻기 어렵다\n- 일반 LLM은 전문 분야의 지식이 부족하여 복잡한 공학 문제를 푸는 능력이 충분하지 않다',
  'S:Currently, critical evidence', 'S:However, in highly specialized fields')
E(2, '미세조정의 한계',
  '- 큰 모델의 미세조정은 비용이 크고 어렵다\n- 분야 지식이 모델의 내부 값에 암묵적으로 저장되어 효과적으로 학습시키기 어렵다',
  'S:Fine-tuning large-scale LLMs is often costly', 'S:These issues stem from the fact')
E(2, '검색 증강 생성(RAG)',
  '- 밖에서 찾아온 자료를 근거로 답을 만들어 지어낸 답을 줄이고 출처를 제시한다\n- 하수 부문에는 이러한 프레임워크가 없었다',
  'S:Unlike fine-tuning, which primarily adapts', 'S:However, no such framework has been designed')
E(2, '연구 목적',
  '- 하수처리와 탄소 배출 관리를 위한 다중 에이전트 RAG 프레임워크 WaterRAG를 제안한다',
  'S:Here, we introduce WaterRAG')
E(3, '지식 저장소',
  '- 논문 7,637편과 공학 문서 11종으로 분야 지식 저장소를 구축했다\n- 문서는 최대 256토큰의 조각으로 나누었다',
  'S:Based on these sources, a comprehensive', 'S:The maximum length of each chunk')
E(3, '검색과 생성',
  '- 질문과 유사한 조각을 벡터 색인에서 찾는다\n- 처음 30개를 찾고 재순위화 뒤 10개를 남기는 설정이 가장 좋았다\n- 찾은 조각, 질문, 조각에 충실하게 답하라는 지시를 LLM에 준다',
  'S:It then searched the vector index', 'S:The optimal setting was determined', 'S:Subsequently, the retrieved chunks')
E(4, '비교 대상',
  '- 검색 없이 단독으로 쓴 LLM 세 가지(Llama-3.1-8B, GPT-4o, GPT-4.1)\n- 단순 RAG, 인터넷 검색을 쓰는 GPT-4.1',
  'S:For Q&A tasks requiring rapid response', 'S:In addition, we compared WaterRAG against')
E(4, '평가 자료',
  '- 표준 답이 있는 질문 370개를 구성했다\n- 138개(객관식 90, 서술형 48)는 GPT-4.1에 문헌을 주어 생성했다',
  'S:This study constructed a total of 370', 'S:Among these, 138 literature-derived questions')
E(5, '평가 자료 (계속)',
  '- 생성한 문항은 전문가가 걸러, 너무 쉽거나 모호하거나 실무를 대표하지 않는 것을 제외했다\n- 232개(객관식 114, 서술형 118)는 기존 문제집에서 모았다',
  'S:46 questions) and then manually screened', 'S:Additionally, 232 engineering')
E(5, '채점 방법',
  '- 답의 품질과 검색의 품질을 LLM이 채점한다(LLM-as-a-Judge)\n- 별도의 GPT-4.1이 정해 둔 기준과 주어진 문맥에 따라 답마다 점수를 매긴다\n- 객관식은 고른 선택지를 정답과 맞춰 보고, 서술형은 LLM 채점 점수 0.5를 기준으로 판정한다',
  'S:We employed LLM-as-a-Judge to', 'S:In this setup, an independent', 'S:For multiple-choice questions, correctness')
E(5, '평가지표',
  '- 정확성 통과율: 맞은 답의 수를 전체 질문 수로 나눈 값\n- 관련성 통과율: 답을 질문과 비교하여 LLM이 채점, 기준값 0.9\n- 검색의 품질: 충실성, 문맥 정밀도, 문맥 재현율, 문맥 관련성',
  'S:The answer correctness pass rate was calculated', 'S:Answer relevancy pass rate was assessed', 'S:Score of faithfulness, context precision')
E(5, 'LLM 채점의 신뢰도',
  '- 문항의 10%를 무작위로 뽑아 LLM과 사람 전문가가 함께 평가했다\n- Cohen의 Kappa 계수는 약 0.8로 두 평가가 높게 일치한다',
  'S:To validate the reliability of LLM-as-a-judge', 'S:Cohen’s Kappa coefficient')
E(6, '질의응답 결과',
  '- 단독 LLM의 정확성 통과율은 38.79%, 57.82%, 64.91%이고, WaterRAG를 쓰면 64.12%, 77.87%, 80.51%이다\n- 작은 모델(Llama-3.1-8B)에 WaterRAG를 쓰면 단독 GPT-4o를 넘고 단독 GPT-4.1에 가까워진다',
  'S:Compared to the standalone baselines', 'S:WaterRAG (64.12%) elevates the standalone')
E(6, '틀린 답의 원인',
  '- 검색 실패가 46%로 가장 많고, 지식 저장소에 자료가 없는 경우가 38%, 추론 오류나 지어낸 답이 16%이다\n- 검색 실패와 자료 없음이 84%로, 대부분의 실패는 답을 만드는 단계가 아니라 근거의 부족에서 나왔다',
  'S:Retrieval failure was the most', 'S:Together, retrieval failure and missing knowledge')
E(7, '원인별 사례',
  '- 검색 실패: 질문의 표현과 원문의 표현이 의미상 어긋난 경우가 많았다\n- 자료 없음: 답이 든 조각이 저장소에 없는 경우로, 매우 구체적인 공학 실무 질문에서 나타났다\n- 추론 오류: 주로 계산 문제에서 나타났다',
  'S:This was often associated with a semantic', 'S:In these cases, no answer-bearing chunks', 'S:These mainly occurred in calculation-based')
E(7, '검색 방식의 비교',
  '- 단독 GPT-4.1 대비 WaterRAG 15.6, 단순 RAG 7.89, 인터넷 검색 3.54의 향상\n- 문맥 재현율이 단순 RAG 0.80에서 WaterRAG 0.93으로 가장 크게 올랐다',
  'S:As shown in Figure 3d, WaterRAG, Naive RAG', 'S:In particular, compared with Naive RAG')
E(8, '검색 구성요소의 효과',
  '- 의미 단위로 조각을 나누면 성능이 11.94% 오른다\n- 재순위화를 넣으면 12.98% 오른다\n- 문헌에서 만든 138문항 가운데 120문항에서 표준 답과 같은 문헌을 찾았다(단순 RAG는 92문항)',
  'S:Relative to fixed token-based segmentation', 'S:Likewise, enabling reranking', 'S:Among the 138 literature-derived questions, WaterRAG')
E(10, '한계',
  '- 사례 연구는 개념 검증이며 현장 적용이나 운영 검증이 아니다\n- 실제 적용 전에 현장 확인, 시범 시험, 운영자의 평가가 필요하다',
  'S:Notably, WaterRAG provides evidence-grounded', 'S:On-site verification, pilot testing')
E(11, '향후 과제',
  '- 분야 지식의 구조를 강화하고 실무자와의 상호작용과 반복을 늘려야 한다',
  'S:Strengthening domain knowledge structures')

json.dump(T, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(M, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
md = ['# Zhai 외(2026) 논문 리뷰 메모', '',
      'Zhai, M., Zeng, Q., Qiu, R., Li, J., Zhu, Q., Waite, T. D., Ni, B.-J., Duan, H. (2026). WaterRAG: A Multiagent Retrieval-Augmented Generation Framework to Support Water Industry Transitions to Net-Zero. Environmental Science & Technology, 60, 11529-11541.', '',
      '- 메모 제목과 같은 색 형광펜으로 원문의 해당 문장을 표시함(Zhai2026_메모작성본.pdf)',
      '- 메모에는 논문에 있는 내용만 적었음',
      '- 문단별 요지는 Zhai2026_리뷰용.pdf의 가운데 칸에 있음(전문 번역이 아니라 요지)',
      '- 읽은 범위는 본문 1~11쪽이며 부록은 읽지 않았음', '']
for pg in sorted(M, key=int):
    md += ['---', '', '## %s쪽' % pg, '']
    for e in M[pg]: md += ['### ' + e['lead'][1:], '', e['ko'], '']
open(sys.argv[3], 'w', encoding='utf-8').write('\n'.join(md))
print('요지', sum(len(v) for v in T.values()), '메모', sum(len(v) for v in M.values()))
