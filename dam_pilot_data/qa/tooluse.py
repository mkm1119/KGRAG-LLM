#!/usr/bin/env python3
"""기존 구조 + 도구 호출. 기존 구조(baseline.py)의 과정 1~4를 그대로 실행하고, 답변 앞에 도구 호출 단계 하나만 더한다. stdlib만 사용.

  과정 1~4. baseline과 같은 코드를 부른다(의도·값 추출, 입력 확인, 의도별 Cypher 템플릿과 저장소 조회, 근거 묶음)
  과정 4-1. 도구 호출 (LLM이 고르고 코드가 실행)  근거 묶음을 본 LLM이 도구를 부르거나 끝낸다(최대 MAX_CALLS번)
            measure  과정 1~3에서 확정된 댐의 측정 변수만, 저장된 측정자료에서 읽거나 묶어서 계산한다
            calc     사칙연산. 숫자는 근거 묶음, 도구 결과, 질문에 있는 값만 받는다
            (실시간 조회 도구의 자리: 지금은 없다. API 키와 망이 없어 저장된 자료만 읽는다)
  과정 5. 답변  baseline과 같은 지시문(prompts/answer.md)

기존 구조와 같게 두는 것
 - 도구를 한 번도 부르지 않았거나 성공한 호출이 없으면 근거 묶음은 baseline의 것과 글자까지 같다.
 - 도구 결과가 있으면 baseline 근거 묶음의 "근거 사용 원칙" 앞에 도구 결과 구역 하나를 끼운다. 나머지는 그대로다.
 - 과정 1~3에서 질의 불가가 되었거나 댐이 정해지지 않은 질문은 도구 단계를 거치지 않는다.
 - 도구 단계에서 JSON을 얻지 못하면 그때까지의 결과만 가지고 답변으로 넘어간다.
답변 검증(출처 번호와 숫자 대조, 한 번 다시 쓰기)은 따로 켜는 선택 사항이다. 기본은 끔. 켜기: run(..., verify=True) 또는 환경변수 QA_VERIFY=1
"""
import os, re, time

import common as C
import baseline as B
import tools as T

MAX_CALLS = 5
M_KEYS = ('start', 'end', 'at', 'every', 'agg', 'having', 'order', 'limit')


def scope_text(R):
    st = C.store(); lo, hi = st.range(R['station_code'])
    return '\n'.join(['- 댐: %s (이 댐의 자료만 읽을 수 있음)' % R['dam'],
                      '- 변수: ' + ', '.join('%s(%s)' % (h['var'], C.UNITS[h['var']]) for h in R['hms']),
                      '- 저장된 시간 자료: %s ~ %s' % (lo.strftime('%Y-%m-%d %H:%M'), hi.strftime('%Y-%m-%d %H:%M'))])


def system_prompt(R):
    return C.prompt('tools').replace('{SCOPE}', scope_text(R)).replace('{MAX_CALLS}', str(MAX_CALLS)).replace('{NOW}', C.now_block())


def call_tool(name, args, n, R, known):
    """도구 하나를 실행한다. measure는 변수 이름을 과정 3에서 얻은 이 댐의 측정 변수 id로 바꿔서 부른다. 반환: (성공 여부, 글)"""
    if name == 'calc':
        return T.run('calc', args, n, known)
    if name != 'measure':
        return False, '없는 도구 %r. 쓸 수 있는 도구: measure, calc' % (name,)
    if not isinstance(args, dict):
        return False, 'args는 JSON 객체여야 함'
    vs = args.get('var'); vs = [vs] if isinstance(vs, str) else (vs or [])
    ids = {h['var']: h['id'] for h in R['hms']}
    bad = [v for v in vs if v not in ids]
    if not vs or bad:
        return False, '호출 거부: var에는 이 댐의 변수 이름을 넣는다(%s)%s' % (', '.join(ids), '. 없는 이름: %s' % ', '.join(map(str, bad)) if bad else '')
    a = {k: args[k] for k in M_KEYS if k in args}
    for k in ('having', 'order'):
        if isinstance(a.get(k), dict) and a[k].get('var') not in (None, *vs):
            return False, '호출 거부: %s의 var는 var에 넣은 변수여야 함' % k
    return T.run('measure', dict(a, hms=[ids[v] for v in vs]), n)


def tool_stage(R, b, question, call, tr):
    msgs = [{'role': 'system', 'content': system_prompt(R)}, {'role': 'user', 'content': b}]
    known = T.numbers(b) | T.numbers(question); obs = []; seen = set(); retried = False
    while True:
        over = tr['tool_calls'] >= MAX_CALLS
        if over:
            tr['tool_stage'] = 'limit'; break
        raw = call(msgs, max_tokens=700); j, _ = C.parse_json(raw); step = {'raw': raw, 'parsed': j}; tr['steps'].append(step)
        msgs.append({'role': 'assistant', 'content': raw})
        if j is None or not (j.get('finish') or j.get('tool')):
            if retried:
                tr['tool_stage'] = 'bad_json'; break
            retried = True
            msgs.append({'role': 'user', 'content': 'JSON 객체 하나만 출력하세요. 도구 호출이면 {"tool": ..., "args": {...}}, 끝이면 {"finish": true}'}); continue
        if j.get('finish'):
            tr['tool_stage'] = 'finished'; break
        name, args = j.get('tool'), j.get('args') or {}
        tr['tool_calls'] += 1; n = tr['tool_calls']
        key = (name, C.json.dumps(args, sort_keys=True, ensure_ascii=False))
        if key in seen:
            msgs.append({'role': 'user', 'content': '앞에서 이미 한 호출과 같습니다(결과도 같습니다). 다른 호출을 하거나 {"finish": true}로 끝내세요.'}); continue
        seen.add(key)
        ok, text = call_tool(name, args, n, R, known)
        step.update(tool=name, args=args, ok=ok, observation=text)
        if ok:
            obs.append({'n': n, 'tool': name, 'text': text}); known |= T.numbers(text)
        msgs.append({'role': 'user', 'content': '도구 결과 %d%s:\n%s' % (n, '' if ok else ' (실패)', text)})
    return obs


MARK = '\n■ 근거 사용 원칙'


def add_tool_results(b, obs):
    """baseline 근거 묶음의 '근거 사용 원칙' 앞에 도구 결과 구역 하나를 끼운다. 다른 글자는 건드리지 않는다."""
    if not obs:
        return b
    n = len(re.findall(r'^■ 근거 \d+\.', b, flags=re.M)) + 1
    sec = ['\n■ 근거 %d. 도구 결과. 코드가 측정자료 저장소에서 읽거나 계산한 값이다. [CALC:...]가 붙은 값은 코드가 계산한 값이다.' % n]
    sec += ['(도구 호출 %d, %s)\n%s' % (o['n'], o['tool'], o['text']) for o in obs]
    i = b.rfind(MARK)
    return b[:i] + '\n' + '\n'.join(sec) + '\n' + b[i:]


def run(question, llm=C.chat, cy=None, verify=None):
    """질문 하나를 처리한다. 반환: 기록(dict). status는 baseline과 같다: answered, refused"""
    verify = os.environ.get('QA_VERIFY') == '1' if verify is None else verify
    t0 = time.time(); tr = {'question': question, 'structure': 'tooluse', 'llm_calls': 0, 'tool_calls': 0, 'steps': []}

    def call(msgs, **kw):
        tr['llm_calls'] += 1
        return llm(msgs, **kw)

    # 과정 1~4: baseline.run과 같은 순서, 같은 함수
    raw, j = B.intent_llm(question, call); tr['intent_raw'], tr['intent'] = raw, j
    if not j:
        R = {'status': 'refused', 'reason': '의도 JSON을 얻지 못함'}
    elif not j.get('intent'):
        R = {'status': 'refused', 'reason': j.get('reason', '의도 없음')}
    else:
        R = B.retrieve(j, cy)
    b0 = B.bundle(R, question); tr['bundle_baseline'] = b0
    # 과정 4-1: 도구 호출
    obs = []
    if R['status'] == 'ok' and R.get('hms'):
        obs = tool_stage(R, b0, question, call, tr)
    else:
        tr['tool_stage'] = 'skipped'
    b = add_tool_results(b0, obs); tr['bundle'] = b; tr['bundle_same_as_baseline'] = b == b0
    # 과정 5: 답변 (baseline과 같은 지시문)
    ans = B.answer_llm(b, call)
    if verify:
        from freepath import verify as check
        hard = lambda c: c['bad_tags'] or c['bad_numbers'] or c['no_tags']
        chk = check(ans, b, question); tr['verify'] = {'first': chk, 'retry': False}
        if hard(chk):
            why = []
            if chk['bad_tags']:
                why.append('근거 묶음에 없는 출처 번호: %s' % ', '.join('[%s]' % x for x in chk['bad_tags']))
            if chk['bad_numbers']:
                why.append('근거 묶음에 없는 숫자: %s' % ', '.join(chk['bad_numbers']))
            if chk['no_tags']:
                why.append('사실 문장에 출처 번호가 없음')
            ans = call([{'role': 'system', 'content': C.prompt('answer')}, {'role': 'user', 'content': b}, {'role': 'assistant', 'content': ans},
                        {'role': 'user', 'content': '검증에서 걸렸습니다. ' + '; '.join(why) + '. 같은 형식으로 답변 전체를 다시 쓰세요.'}], max_tokens=2500)
            tr['verify'].update(retry=True, final=check(ans, b, question))
    tr['answer'] = ans
    tr['status'] = 'answered' if R['status'] == 'ok' else 'refused'; tr['reason'] = R.get('reason')
    tr['seconds'] = round(time.time() - t0, 1)
    return tr
