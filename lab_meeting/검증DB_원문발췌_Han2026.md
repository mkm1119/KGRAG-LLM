# 검증 DB 조사용 원문 발췌 ①: Han 외 (2026)

읽고 직접 정리하기 위한 발췌이다. 요약과 해석은 넣지 않았다.

- 문헌: Han, X., Liu, B., Yang, Z., Tang, W. (2026). Study on the application of knowledge graph and large language model in question answering on water conservancy knowledge field. *Earth Science Informatics*, 19, 88. (파일: `12_수자원지식QA라우팅.pdf`)
- 영문은 PDF에서 추출한 원문이다. PDF 추출 과정에서 생긴 줄 끝 하이픈(con- ducted 등)만 이어 붙였다.
- 번역은 이 발췌용으로 옮긴 것이다. 원문과 다르게 읽히면 원문이 기준이다.
- 표 1, 표 2는 원문의 수치를 그대로 옮겼다.

---

## A. 종단(end-to-end) 평가에 쓴 질문 묶음 (Quantitative evaluation 절)

> "To rigorously assess the system's performance, we conducted a series of quantitative experiments. We constructed a test set of 500 questions, covering the 6 intent categories, with 100 questions designed to be answerable from each of the three sources (KG, KB, and LLM) and an additional 200 questions that required mixed or ambiguous routing. Among these, 200 questions were collected from real-world queries raised by water conservancy professionals (via interviews and system logs), and the remaining 300 were generated from templates and manually verified to ensure natural phrasing. The accuracy of the end-to-end QA system was evaluated by three domain experts, who judged the correctness of the final answer."

번역: 시스템의 성능을 엄밀히 평가하기 위해 일련의 정량 실험을 수행하였다. 6개 의도 범주를 포괄하는 질문 500개의 시험 묶음을 구성하였으며, 세 출처(KG, KB, LLM) 각각에서 답할 수 있도록 설계한 질문이 100개씩이고, 혼합되거나 모호한 경로 선택이 필요한 질문이 추가로 200개이다. 이 가운데 200개는 수리 분야 전문가가 실제로 제기한 질의에서 수집하였고(면담과 시스템 로그), 나머지 300개는 틀(template)에서 생성한 뒤 표현이 자연스러운지 사람이 검증하였다. 종단 QA 시스템의 정확도는 분야 전문가 3명이 최종 답의 정답 여부를 판정하여 평가하였다.

## B. 실제 질의와 합성 질의를 나누어 본 결과

> "To evaluate generalization, we disaggregated the end-to-end accuracy by query source. The system achieved an accuracy of 84.5% on the 200 real-world queries and 87.7% on the 300 synthetic queries. The small gap (3.2%) indicates that the synthetic data generation and augmentation strategies produce patterns that generalize reasonably well to real user questions."

번역: 일반화를 평가하기 위해 종단 정확도를 질의의 출처별로 나누었다. 시스템은 실제 질의 200개에서 84.5%, 합성 질의 300개에서 87.7%의 정확도를 얻었다. 차이가 작다는 점(3.2%)은 합성 자료 생성과 증강 방식이 실제 사용자 질문에도 비교적 잘 일반화되는 양상을 만든다는 것을 나타낸다.

## C. 답변 경로별 결과 (표 1)

> "Our proposed system achieved an overall end-to-end accuracy of 86.4%. When broken down by answer route, the KG-based path performed best, with an accuracy of 94.2%, owing to the structured nature of the data. The KB-based (RAG) path achieved an accuracy of 87.5%, demonstrating the effectiveness of the retrieval-augmented generation. The LLM-only path had the lowest accuracy at 77.0%, highlighting the challenges of open-domain QA."

번역: 제안 시스템의 전체 종단 정확도는 86.4%였다. 답변 경로별로 나누면, 자료가 구조화되어 있는 KG 기반 경로가 94.2%로 가장 높았다. KB 기반(RAG) 경로는 87.5%로 검색 증강 생성의 효과를 보여 주었다. LLM 단독 경로는 77.0%로 가장 낮았으며, 범위가 열린 질의응답의 어려움을 보여 준다.

Table 1. End-to-end QA system accuracy by answer route

| Answer Route | Number of Questions | Accuracy (%) |
|---|---|---|
| Knowledge Graph-Based | 150 | 94.2 |
| Knowledge Base-Based (RAG) | 150 | 87.5 |
| LLM-Based | 150 | 77.0 |
| Mixed/Ambiguous | 50 | 82.0 |
| Overall | 500 | 86.4 |
| Real-World Queries (subset) | 200 | 84.5 |
| Synthetic Queries (subset) | 300 | 87.7 |

(읽을 때 확인할 점: A의 본문은 "출처별 100개씩 + 혼합 200개"라고 적었고, 표 1은 "경로별 150개씩 + 혼합 50개"로 적혀 있다. 두 숫자가 다르다. 원문이 그렇게 되어 있다.)

## D. 구성을 바꾸어 비교한 실험 (표 2)

> "Ablation on Answer Generation Routing: We compared our full system against two variants: (1) a "KG-Only" system that attempts to answer all questions from the knowledge graph and fails for 50% of the questions outside its schema, and (2) an "LLM-Only" system that uses ChatGLM2-6B directly for all questions. The results are shown in Table 2. Our full system not only provides 100% coverage but also significantly outperforms the LLM-only system in accuracy (86.4% vs. 73.5%). The KG-Only system achieves high accuracy on the questions it can answer but fails entirely on the other half, demonstrating the critical need for an extensible, multi-source architecture."

번역: 답변 생성 경로 선택에 대한 제거 실험: 전체 시스템을 두 변형과 비교하였다. (1) 모든 질문을 지식그래프에서 답하려 하여 스키마 밖의 질문 50%에 실패하는 "KG-Only" 시스템, (2) 모든 질문에 ChatGLM2-6B를 직접 쓰는 "LLM-Only" 시스템이다. 결과는 표 2와 같다. 전체 시스템은 답변 범위 100%를 제공할 뿐 아니라 정확도에서도 LLM-Only 시스템을 크게 앞선다(86.4% 대 73.5%). KG-Only 시스템은 답할 수 있는 질문에서는 정확도가 높지만 나머지 절반에서는 전혀 답하지 못하여, 확장 가능한 다중 출처 구조가 필요함을 보여 준다.

Table 2. Ablation study on system architecture

| System Variant | Coverage (%) | Accuracy (on answered) | Overall Accuracy |
|---|---|---|---|
| Proposed System | 100 | 86.4 | 86.4 |
| KG-Only | 50 | 96.8 | 48.4 |
| LLM-Only | 100 | 73.5 | 73.5 |

## E. 구성요소를 따로 잰 부분

> "Ablation on Entity Linking: As mentioned in Sect. "Entity linking", incorporating entity popularity into the linking algorithm improved top-1 accuracy from 78.4% (embedding-only) to 85.6% (with popularity). McNemar's test confirmed that this 7.2% gain is statistically significant (p < 0.01), validating the algorithm's contribution to the overall system's performance, especially in the KG-based answer path."

번역: 개체 연결에 대한 제거 실험: 개체 인기도를 연결 알고리즘에 넣으면 top-1 정확도가 78.4%(임베딩만 사용)에서 85.6%(인기도 포함)로 높아졌다. McNemar 검정으로 이 7.2%의 향상이 통계적으로 유의함을 확인하였으며(p < 0.01), 특히 KG 기반 답변 경로에서 이 알고리즘이 전체 시스템 성능에 기여함을 뒷받침한다.

초록의 해당 문장:

> "the NER model achieves an F1-score of 91.5% on a held-out test set"

번역: NER(개체명 인식) 모델은 따로 떼어 둔 시험 묶음에서 F1 91.5%를 얻었다.

## F. 틀린 경우를 구성요소별로 나눈 부분 (Failure mode analysis 절, 표 4)

> "Based on our evaluation and real-world deployment observations, we identify five common failure scenarios across different system components. Table 4 summarizes these failure modes with illustrative examples and the corresponding mitigation strategies implemented or planned."

번역: 평가와 실제 운용에서의 관찰을 바탕으로, 시스템 구성요소에 걸친 다섯 가지 흔한 실패 상황을 식별하였다. 표 4는 이 실패 유형을 예시, 그리고 적용하였거나 계획한 완화 방안과 함께 정리한 것이다.

Table 4. Failure mode analysis and mitigation strategies (완화 방안 열은 생략하고 앞의 세 열만 옮김)

| Failure Mode | Component | Example |
|---|---|---|
| NER Error | Entity Extraction | Input: "What is the flood level at the Three Gorges?" — NER fails to recognize "Three Gorges" due to variant mention (e.g., "Sanxia") or incomplete context |
| Entity Linking Ambiguity | Entity Linking | "What is the length of the Yangtze?" — "Yangtze" could refer to the river (primary entity) or a ship (less frequent entity) |
| Intent Misclassification | Intent Recognition | A question about "flood control rules" misclassified as "historical flood cases," leading to an incorrect answer path |
| Retrieval Miss | KB-based (RAG) | Relevant document not retrieved due to chunking boundary issues (e.g., answer split across two chunks) or query-document lexical mismatch |
| LLM Hallucination | LLM-based Answer | "What is the source of the Yellow River?" — LLM invents a nonexistent location instead of providing the correct answer (Bayankala Mountains) |

## G. 학습 자료를 만든 방법 (Dataset construction for NER 절)

> "1) Design question seed templates according to business requirements, and assign a category label to each template. A total of 20 seed templates were designed, covering 6 common question categories (e.g., inquire about builder, inquire about location, inquire about a flood event). 2) Retrieve all entities in the knowledge graph, randomly populate the seed templates with these entities according to their categories, and record the position indices of the populated entities to form the entity extraction dataset D. Here, the template sentences after population serve as the dataset samples, and the recorded position indices act as the labels. This process yielded an initial dataset D of 40,000 samples. 3) Perform Easy Data Augmentation on the entity extraction dataset D; the specific operations include Random Mask, Random Delete, Random Insertion, and Synonym Replacement. Through this process, the NER dataset De−ner is obtained, which was expanded to 50,000 samples. The dataset was split into training (80%), validation (10%), and test (10%) sets. The test set was manually reviewed to ensure it reflects realistic question phrasing and contains no templates identical to the training set. Moreover, the test set was further enriched with real-world linguistic variations (e.g., synonyms, rephrased questions) to ensure robust evaluation of generalization. Additionally, 200 real-world queries collected from professional interviews were added to the final evaluation set (see Sect. "Quantitative evaluation")."

번역: 1) 업무 요구에 따라 질문 씨앗 틀을 설계하고 틀마다 범주 라벨을 붙인다. 6개의 흔한 질문 범주(예: 건설자 문의, 위치 문의, 홍수 사건 문의)를 포괄하는 씨앗 틀 20개를 설계하였다. 2) 지식그래프의 모든 개체를 가져와 범주에 따라 씨앗 틀에 무작위로 채워 넣고, 채워 넣은 개체의 위치를 기록하여 개체 추출 자료 D를 만든다. 채워진 틀 문장이 표본이 되고 기록한 위치가 라벨이 된다. 이 과정으로 처음에 40,000건의 자료 D를 얻었다. 3) 자료 D에 쉬운 자료 증강(Easy Data Augmentation)을 적용한다. 구체적으로 무작위 가림, 무작위 삭제, 무작위 삽입, 동의어 치환이다. 이 과정으로 NER 자료 De−ner를 얻었으며 50,000건으로 늘었다. 자료는 학습(80%), 검증(10%), 시험(10%)으로 나누었다. 시험 묶음은 실제적인 질문 표현을 반영하고 학습 묶음과 같은 틀이 들어 있지 않도록 사람이 검토하였다. 또한 일반화를 견고하게 평가하기 위해 시험 묶음에 실제 언어 변형(예: 동의어, 바꾸어 쓴 질문)을 더 넣었다. 아울러 전문가 면담에서 수집한 실제 질의 200개를 최종 평가 묶음에 추가하였다.

의도 인식용 자료(Dataset construction for intent recognition 절):

> "Here, Q serves as the sample, and the category of the seed template acts as the label, resulting in the question classification dataset De−cls. This dataset was also split into training (80%), validation (10%), and test (10%) sets, with the test set manually verified for distribution consistency with real-world user queries."

번역: 여기서 Q가 표본이 되고 씨앗 틀의 범주가 라벨이 되어 질문 분류 자료 De−cls가 만들어진다. 이 자료도 학습(80%), 검증(10%), 시험(10%)으로 나누었으며, 시험 묶음은 실제 사용자 질의와 분포가 맞는지 사람이 확인하였다.

---

## 직접 채울 칸

발췌 A~G만 보고 채운다. 원문에 없으면 "원문에 없음"이라고 적는다.

| 질문 | 내가 읽은 내용 | 근거가 된 발췌(A~G) |
|---|---|---|
| 1. 평가 자료 한 건은 무엇으로 이루어져 있는가? | | |
| 2. 질문은 어디서 왔고, 정답은 누가 무엇을 보고 정했는가? | | |
| 3. 시스템의 답이 맞았는지를 무엇으로 판정했는가? | | |
| 4. 틀렸을 때 어느 구성요소의 문제인지를 어떻게 나누어 봤는가? | | |
| 5. 학습용 자료와 평가용 자료는 어떻게 나뉘어 있는가? | | |
| 6. 이 논문에서 확인되지 않는 것, 의문이 남는 것은? | | |
