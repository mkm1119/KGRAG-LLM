#!/usr/bin/env python3
"""실행 기록의 답을 평가 자료의 정답과 비교해 판정하고 정확도를 낸다. 2026.12.04 랩미팅의 검증 방법에 따른다. stdlib만 사용.

 - 판정: LLM이 질문, 정답, 시스템의 답을 읽고 정답/오답으로 판정한다(지시문 qa/prompts/judge.md).
 - 실시간 질문(파트 1, judge=human)은 LLM이 판정하지 않고 사람이 판정할 표(human_sheet.csv)에 싣는다.
 - 보조 확인: 정답의 핵심 수치가 답에 들어 있는지 코드로 본다. 판정에는 쓰지 않고, LLM 판정과 어긋나는 문항을 사람이 다시 보도록 표시한다.
 - 사람 대조: LLM 판정이 믿을 만한지 보려고, 보조 확인과 어긋난 문항 전부와 나머지에서 난수로 뽑은 문항을 human_sheet.csv에 싣는다.
 - 정확도 = 정답 수 ÷ 판정한 문항 수. 전체와 파트별로 낸다. 사람 판정을 채우기 전에는 LLM이 판정한 문항만으로 낸다.
사용:
  python3 qa/eval/judge.py qa/runs/<실행 폴더>                 # 판정하고 judged.json, summary.json, human_sheet.csv를 그 폴더에 쓴다
  python3 qa/eval/judge.py qa/runs/<실행 폴더> --human <채운 human_sheet.csv>   # 사람 판정을 합쳐 정확도를 다시 낸다
"""
import argparse, csv, glob, json, os, random, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import common as C

NUM = re.compile(r'(?<![\w.])-?\d[\d,]*(?:\.\d+)?')
SAMPLE = 10


def numbers(text):
    out = []
    for m in NUM.findall(text or ''):
        try:
            out.append(float(m.replace(',', '')))
        except ValueError:
            pass
    return out


def number_check(gold_numbers, answer):
    """정답의 핵심 수치가 답에 있는지. 반올림을 허용한다(상대 오차 0.5% 또는 절대 0.01). 반환: 'all' | 'some' | 'none' | None(수치 없는 정답)"""
    if not gold_numbers:
        return None
    got = [abs(x) for x in numbers(answer)]
    hit = sum(1 for g in gold_numbers if any(abs(abs(g) - a) <= max(0.01, 0.005 * abs(g)) for a in got))
    return 'all' if hit == len(gold_numbers) else ('some' if hit else 'none')


def judge_llm(q, gold, answer, llm):
    msgs = [{'role': 'system', 'content': C.prompt('judge')},
            {'role': 'user', 'content': '■ 질문\n%s\n\n■ 정답\n%s\n\n■ 시스템의 답\n%s' % (q, gold, answer or '(답 없음)')}]
    raw = llm(msgs, max_tokens=300); j, _ = C.parse_json(raw)
    if not j or j.get('verdict') not in ('정답', '오답'):
        raw2 = llm(msgs + [{'role': 'assistant', 'content': raw}, {'role': 'user', 'content': 'JSON 객체 하나만 다시 출력하세요.'}], max_tokens=300)
        j, _ = C.parse_json(raw2); raw += '\n--- 재시도 ---\n' + raw2
    if not j or j.get('verdict') not in ('정답', '오답'):
        return None, raw
    return j['verdict'] == '정답', j.get('reason', '')


def summarize(rows):
    S = {}
    for cat in ['전체'] + sorted({r['category'] for r in rows}, key=lambda c: [r['id'] for r in rows if r['category'] == c][0]):
        rs = [r for r in rows if cat == '전체' or r['category'] == cat]; done = [r for r in rs if r.get('correct') is not None]
        S[cat] = {'문항': len(rs), '판정함': len(done), '정답': sum(1 for r in done if r['correct']),
                  '정확도(%)': round(100.0 * sum(1 for r in done if r['correct']) / len(done), 1) if done else None}
    return S


def main(argv=None, llm=C.chat):
    ap = argparse.ArgumentParser(); ap.add_argument('run_dir'); ap.add_argument('--human'); ap.add_argument('--gold', default=os.path.join(HERE, 'gold.json'))
    a = ap.parse_args(argv)
    gold = {g['id']: g for g in json.load(open(a.gold, encoding='utf-8'))}
    jp = os.path.join(a.run_dir, 'judged.json')
    if a.human:                                        # 사람 판정을 합친다
        rows = json.load(open(jp, encoding='utf-8')); by = {r['id']: r for r in rows}; agree = [0, 0]
        for h in csv.DictReader(open(a.human, encoding='utf-8-sig')):
            v = (h.get('사람 판정(정답/오답)') or '').strip(); r = by.get(h['id'])
            if not r or v not in ('정답', '오답'):
                continue
            r['human'] = v == '정답'
            if r['judge'] == 'human':
                r['correct'] = r['human']
            else:                                      # LLM 판정과 사람 판정의 일치를 센다. 다르면 사람 판정을 따른다
                agree[1] += 1; agree[0] += int(r.get('llm_correct') == r['human']); r['correct'] = r['human']
        S = summarize(rows); S['LLM 판정과 사람 판정의 일치'] = {'대조한 문항': agree[1], '일치': agree[0]}
    else:
        rows = []
        for f in sorted(glob.glob(os.path.join(a.run_dir, 'e*.json'))):
            tr = json.load(open(f, encoding='utf-8')); g = gold.get(tr.get('id'))
            if not g:
                continue
            r = {'id': g['id'], 'category': g['category'], 'split': g['split'], 'judge': g['judge'], 'question': g['question'], 'gold': g['gold'],
                 'answer': tr.get('answer') or '', 'status': tr.get('status'), 'structure': tr.get('structure')}
            if g['judge'] == 'human':
                r['correct'] = None
            else:
                ok, why = judge_llm(g['question'], g['gold'], r['answer'], llm)
                r['llm_correct'] = ok; r['llm_reason'] = why; r['correct'] = ok
                r['number_check'] = number_check(g['gold_numbers'], r['answer'])
                r['disagree'] = (ok is True and r['number_check'] == 'none') or (ok is False and r['number_check'] == 'all') or ok is None
            rows.append(r); print('[%s] %s -> %s' % (r['id'], r['category'], {True: '정답', False: '오답', None: '사람 판정'}[r['correct']] if r['judge'] == 'human' or r['correct'] is not None else '판정 실패'))
        S = summarize(rows)
        # 사람이 볼 표: 실시간 질문 전부, 보조 확인과 어긋난 문항 전부, 나머지에서 난수로 뽑은 문항
        rest = [r for r in rows if r['judge'] == 'llm' and not r.get('disagree')]; random.Random(20261217).shuffle(rest)
        pick = [r for r in rows if r['judge'] == 'human'] + [r for r in rows if r.get('disagree')] + rest[:SAMPLE]
        rf = os.path.join(a.run_dir, 'realtime_ref.json'); ref = json.load(open(rf, encoding='utf-8')) if os.path.exists(rf) else []

        def refs(q):                                   # 실시간 질문: 따로 기록한 참고값(realtime_ref.py)을 정답 칸에 싣는다
            xs = ['%s 관측 %s (조회 %s): %s' % (x['dam'], x['observed'], x['asked_kst'], ', '.join('%s %s' % kv for kv in x['values'].items())) for x in ref if x.get('values') and x['dam'] in q]
            return '참고값(판정 기준은 eval/README): ' + ' / '.join(xs) if xs else '참고값 기록 없음(realtime_ref.py를 돌리지 않음)'
        with open(os.path.join(a.run_dir, 'human_sheet.csv'), 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f); w.writerow(['id', '파트', '싣는 이유', '질문', '정답', '시스템의 답', 'LLM 판정', 'LLM 판정 이유', '사람 판정(정답/오답)', '메모'])
            for r in sorted(pick, key=lambda r: r['id']):
                why = '실시간 질문' if r['judge'] == 'human' else ('LLM 판정과 수치 확인이 어긋남' if r.get('disagree') else 'LLM 판정 대조용 표본')
                w.writerow([r['id'], r['category'], why, r['question'], refs(r['question']) if r['judge'] == 'human' else r['gold'], r['answer'], {True: '정답', False: '오답', None: ''}[r.get('llm_correct')], r.get('llm_reason', ''), '', ''])
    json.dump(rows, open(jp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(S, open(os.path.join(a.run_dir, 'summary.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('-' * 60)
    for k, v in S.items():
        print(k, json.dumps(v, ensure_ascii=False))
    return rows, S


if __name__ == '__main__':
    main()
