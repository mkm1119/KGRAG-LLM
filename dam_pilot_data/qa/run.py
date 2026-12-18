#!/usr/bin/env python3
"""질문 파일을 한 구조로 돌려 기록을 남긴다.
사용:
  python3 qa/run.py --structure baseline --questions-file qa/dev_questions.json     # 기존 구조(Neo4j 필요: NEO4J_HOME)
  python3 qa/run.py --structure actionkg --questions-file qa/eval/questions.json   # 기존 구조 + 도구 호출 + 행위 KG(Neo4j 필요). 개선 구조
  python3 qa/run.py --structure tooluse  --questions-file qa/dev_questions.json     # 기존 구조 + 도구 호출(행위 KG 없음)
  python3 qa/run.py --structure freepath --questions-file qa/dev_questions.json     # 참고용: LLM이 길을 정하는 구조
  python3 qa/run.py --structure tooluse --question "..."
tooluse의 답변 검증은 기본이 끔이다. 켜려면 환경변수 QA_VERIFY=1
평가 자료: --questions-file qa/eval/questions.json (180개)
기록은 qa/runs/<구조>_<시각>/<id>.json 에 저장된다(질문, 단계별 LLM 출력, 조회·도구 결과, 근거 묶음, 답변, LLM 호출 수, 걸린 시간).
"""
import argparse, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--structure', required=True, choices=['baseline', 'actionkg', 'tooluse', 'freepath'])
    ap.add_argument('--question'); ap.add_argument('--questions-file'); ap.add_argument('--out'); ap.add_argument('--category')
    a = ap.parse_args()
    S = __import__(a.structure)
    qs = [{'id': 'q1', 'question': a.question}] if a.question else json.load(open(a.questions_file, encoding='utf-8'))
    qs = [dict(q, id=q.get('id', 'q%d' % (n + 1))) for n, q in enumerate(qs)]
    if a.category:                                     # 한 파트만 돌린다. 예: --category "현재 상태"
        qs = [q for q in qs if q.get('category') == a.category]
    d = C.run_dir(a.structure, a.out)
    for q in qs:
        try:
            tr = S.run(q['question'])
        except Exception as e:
            tr = {'question': q['question'], 'structure': a.structure, 'status': 'failed', 'reason': '%s: %s' % (type(e).__name__, e)}
        tr['id'] = q['id']; C.save(d, q['id'], tr)
        print('[%s] %s -> %s (LLM %s회, %s초)' % (q['id'], q['question'][:40], tr.get('status'), tr.get('llm_calls'), tr.get('seconds')))
        print('   ', (tr.get('answer') or tr.get('reason') or '')[:240].replace('\n', ' '))
    print('저장:', d)


if __name__ == '__main__':
    main()
