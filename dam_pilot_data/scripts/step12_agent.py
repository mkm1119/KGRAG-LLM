#!/usr/bin/env python3
"""STEP 12: KG를 거치는 에이전트 구조. 기존 고정 절차(step11_pipeline.py)와 같은 질문으로 비교하려고 따로 둔다. stdlib만 사용.

흐름
  질문 -> (LLM) 도구 하나를 고름 -> (코드) 온톨로지와 대조해 검증하고 실행 -> 관찰을 LLM에 돌려줌 -> ... 반복(최대 MAX_STEPS)
       -> (LLM) 관찰만으로 답변 작성 -> (코드) 답변의 출처 번호와 숫자를 관찰과 대조 -> 실패하면 한 번 다시 쓰게 하고, 또 실패하면 관찰을 그대로 제시
도구: resolve, kg_find, kg_neighbors, document, measure, calc (agent_tools.py). Neo4j 없이 KG CSV를 직접 읽는다.

환경변수: LLM_BASE_URL, LLM_MODEL, LLM_API_KEY(선택), LLM_NO_THINK(선택), PIPELINE_TODAY(선택, 오늘 날짜 고정)
사용:
  python3 scripts/step12_agent.py --question "충주댐에서 2010~2020년에 하루 수위 변동이 2m 이상인 날이 몇 건이야?"
  python3 scripts/step12_agent.py --questions-file 05_retrieval/question_set_tasks82.json
전 과정(단계별 LLM 출력, 호출, 관찰, 답변, 검증)을 05_retrieval/runs_agent/<시각>/에 저장한다.
"""
import argparse, importlib.util, json, os, re, sys, time, urllib.request
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__)); R5 = os.path.join(HERE, '..', '05_retrieval')
_s = importlib.util.spec_from_file_location('agent_tools', os.path.join(HERE, 'agent_tools.py')); T = importlib.util.module_from_spec(_s); _s.loader.exec_module(T)
MAX_STEPS = 8
WEEK = '월화수목금토일'


def chat(messages, temperature=0.0, max_tokens=1200):
    base, model = os.environ['LLM_BASE_URL'].rstrip('/'), os.environ['LLM_MODEL']
    body = {'model': model, 'messages': messages, 'temperature': temperature, 'max_tokens': max_tokens}
    if os.environ.get('LLM_NO_THINK'):
        body['chat_template_kwargs'] = {'enable_thinking': False}
    req = urllib.request.Request(base + '/chat/completions', data=json.dumps(body).encode('utf-8'),
                                 headers={'Content-Type': 'application/json', 'Authorization': 'Bearer ' + os.environ.get('LLM_API_KEY', 'none')})
    out = json.loads(urllib.request.urlopen(req, timeout=600).read().decode('utf-8'))
    return re.sub(r'<think>.*?</think>', '', out['choices'][0]['message']['content'] or '', flags=re.S).strip()


def today():
    v = os.environ.get('PIPELINE_TODAY')
    return datetime.strptime(v, '%Y-%m-%d') if v else datetime.now()


def system_prompt():
    t = today(); st = T.r9.store()
    now = ['- 오늘 날짜: %s (%s요일). "어제", "지난달" 같은 말은 이 날짜로 계산해 실제 날짜로 바꾼다.' % (t.strftime('%Y-%m-%d'), WEEK[t.weekday()]),
           '- 저장된 측정자료의 마지막 시각: ' + ', '.join('%s %s' % (n, st.latest(c).strftime('%Y-%m-%d %H:%M')) for c, n in T.M.CODES.items())]
    p = open(os.path.join(R5, 'agent_prompt.md'), encoding='utf-8').read()
    return p.replace('{SCHEMA}', T.kg().schema_text()).replace('{MAX_STEPS}', str(MAX_STEPS)).replace('{NOW}', '\n'.join(now))


def parse_step(txt):
    """LLM 출력에서 JSON 객체 하나를 읽는다. 못 읽으면 None."""
    m = re.search(r'\{.*\}', txt or '', flags=re.S)
    if not m:
        return None
    try:
        j = json.loads(m.group(0), strict=False)
    except Exception:
        return None
    return j if isinstance(j, dict) else None


# ---- 답변 검증: 출처 번호와 숫자를 관찰과 대조한다
def verify(answer, obs_text, question):
    valid = set(T.TAG.findall(obs_text)); used = T.TAG.findall(answer or '')
    bad_tags = sorted({u for u in used if u not in valid})
    body = T.TAG.sub(' ', answer or '')
    body = re.sub(r'\[[^\]]*\]', ' ', body)
    known = {abs(x) for x in T.numbers(obs_text) | T.numbers(question)}
    bad_nums = sorted({x for x in (abs(v) for v in T.numbers(body)) if x not in known and not (x == int(x) and x <= 31)
                       and not any(abs(x - k) <= 5e-5 * max(1.0, abs(k)) for k in known)})
    return {'n_tags': len(used), 'bad_tags': bad_tags, 'bad_numbers': [T.num(float(b)) for b in bad_nums], 'no_tags': bool(valid) and not used}


def answer_step(question, observations, llm):
    obs_text = '\n\n'.join('■ 관찰 %d (%s)\n%s' % (k + 1, o['tool'], o['text']) for k, o in enumerate(observations))
    msgs = [{'role': 'system', 'content': open(os.path.join(R5, 'agent_answer_prompt.md'), encoding='utf-8').read()},
            {'role': 'user', 'content': '■ 질문: %s\n\n%s' % (question, obs_text)}]
    ans = llm(msgs, max_tokens=2000); chk = verify(ans, obs_text, question); out = {'first': chk, 'retry': False, 'fallback': False}
    if chk['bad_tags'] or chk['bad_numbers'] or chk['no_tags']:
        why = []
        if chk['bad_tags']:
            why.append('관찰에 없는 출처 번호: %s' % ', '.join('[%s]' % b for b in chk['bad_tags']))
        if chk['bad_numbers']:
            why.append('관찰에 없는 숫자: %s (다시 계산하지 말고 관찰의 값을 그대로 옮긴다)' % ', '.join(chk['bad_numbers']))
        if chk['no_tags']:
            why.append('사실 문장에 출처 번호가 없음')
        msgs += [{'role': 'assistant', 'content': ans}, {'role': 'user', 'content': '검증에서 걸렸습니다. ' + '; '.join(why) + '. 같은 형식으로 답변 전체를 다시 쓰세요.'}]
        ans2 = llm(msgs, max_tokens=2000); chk2 = verify(ans2, obs_text, question); out.update(retry=True, final=chk2)
        if chk2['bad_tags'] or chk2['bad_numbers'] or chk2['no_tags']:
            out['fallback'] = True
            ans = '답변이 검증(출처 번호와 숫자 대조)을 통과하지 못해, 도구가 돌려준 결과를 그대로 제시합니다.\n\n' + obs_text
        else:
            ans = ans2
    return ans, out


def run(question, llm=chat):
    """질문 하나를 처리한다. 반환: 기록(dict). status: answered, fallback, declined, asked, failed"""
    t0 = time.time()
    tr = {'question': question, 'structure': 'agent', 'steps': [], 'llm_calls': 0, 'tool_calls': 0}

    def call(msgs, **kw):
        tr['llm_calls'] += 1
        return llm(msgs, **kw)

    msgs = [{'role': 'system', 'content': system_prompt()}, {'role': 'user', 'content': '질문: ' + question}]
    known = set(T.numbers(question)); obs = []; bad_json = 0; last_call = None
    while True:
        over = tr['tool_calls'] >= MAX_STEPS
        if over:
            msgs.append({'role': 'user', 'content': '도구 호출 한도에 이르렀습니다. 지금까지의 관찰로 답할 수 있으면 {"finish": true}, 없으면 {"decline": "이유"}를 출력하세요.'})
        raw = call(msgs, max_tokens=700); j = parse_step(raw); step = {'raw': raw, 'parsed': j}; tr['steps'].append(step)
        msgs.append({'role': 'assistant', 'content': raw})
        if j is None:
            bad_json += 1
            if bad_json >= 3 or over:
                tr.update(status='failed', reason='LLM 출력에서 JSON을 얻지 못함'); break
            msgs.append({'role': 'user', 'content': 'JSON 객체 하나만 출력하세요. 예: {"thought": "...", "tool": "resolve", "args": {"name": "충주댐"}}'}); continue
        if j.get('decline'):
            tr.update(status='declined', answer='■ 답할 수 없음: %s' % j['decline']); break
        if j.get('ask'):
            tr.update(status='asked', answer='■ 확인이 필요함: %s' % j['ask']); break
        if j.get('finish') or over:
            if not obs:
                tr.update(status='failed', reason='근거 없이 끝내려 함'); break
            ans, chk = answer_step(question, obs, call)
            tr.update(status='fallback' if chk['fallback'] else 'answered', answer=ans, verify=chk); break
        name, args = j.get('tool'), j.get('args') or {}
        if (name, json.dumps(args, sort_keys=True, ensure_ascii=False)) == last_call:
            msgs.append({'role': 'user', 'content': '방금과 같은 호출입니다. 다른 호출을 하거나 finish, decline, ask 가운데 하나로 끝내세요.'}); tr['tool_calls'] += 1; continue
        last_call = (name, json.dumps(args, sort_keys=True, ensure_ascii=False))
        tr['tool_calls'] += 1; n = tr['tool_calls']
        ok, text = T.run(name, args, n, known)
        step.update(tool=name, args=args, ok=ok, observation=text)
        if ok:
            obs.append({'tool': name, 'text': text}); known |= T.numbers(text)
        msgs.append({'role': 'user', 'content': '관찰 %d%s:\n%s' % (n, '' if ok else ' (실패)', text)})
    tr['seconds'] = round(time.time() - t0, 1)
    return tr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--question'); ap.add_argument('--questions-file'); ap.add_argument('--out')
    a = ap.parse_args()
    qs = [{'id': 'q1', 'question': a.question}] if a.question else json.load(open(a.questions_file, encoding='utf-8'))
    qs = [dict(q, id=q.get('id', 'q%d' % (n + 1))) for n, q in enumerate(qs)]
    run_dir = a.out or os.path.join(R5, 'runs_agent', datetime.now().strftime('%Y%m%d_%H%M%S')); os.makedirs(run_dir, exist_ok=True)
    for q in qs:
        try:
            tr = run(q['question'])
        except Exception as e:
            tr = {'question': q['question'], 'structure': 'agent', 'status': 'failed', 'reason': '%s: %s' % (type(e).__name__, e)}
        tr['id'] = q['id']
        json.dump(tr, open(os.path.join(run_dir, q['id'] + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('[%s] %s -> %s (도구 %s회, LLM %s회, %s초)' % (q['id'], q['question'][:40], tr.get('status'), tr.get('tool_calls'), tr.get('llm_calls'), tr.get('seconds')))
        print('   ', (tr.get('answer') or tr.get('reason') or '')[:300].replace('\n', ' '))
    print('저장:', run_dir)


if __name__ == '__main__':
    main()
