#!/usr/bin/env python3
"""기존 구조 + 도구 호출 + 행위 KG. 기존 구조(baseline.py)의 과정 1~4를 그대로 실행하고, 답변 앞에 행위 호출 단계를 더한다. stdlib만 사용.

  과정 1~4. baseline과 같은 코드(의도·값 추출, 입력 확인, 의도별 Cypher 템플릿과 저장소 조회, 근거 묶음)
  과정 4-0. 의도에 따른 행위  KG에 "이 의도에 쓰인다"(servesIntent)고 적힌 행위를 코드가 실행한다. 현재 상태를 묻는 질문(CQ1)이면 실시간 값을 읽는다
  과정 4-1. 행위 호출  근거 묶음을 본 LLM이 지식그래프에 정의된 행위를 부르거나 끝낸다(최대 MAX_CALLS번)
            부를 수 있는 행위와 입력 형식은 KG의 행위 층에서 읽어 지시문에 넣는다
            호출은 실행 전에 KG와 대조한다(actions.py). 맞지 않으면 실행하지 않고 이유를 돌려준다
  과정 5. 답변  baseline과 같은 지시문(prompts/answer.md)

tooluse.py(도구만 붙인 구조)와 다른 점
 - 도구의 목록과 제약이 코드가 아니라 KG에 있다. 행위를 더하려면 KG에 개체를 더한다.
 - 시각을 KG의 승인·운영행위 개체에서 받을 수 있다(승인의 방류 시작 시각은 approvalContent를 나눠 넣은 속성).
 - 규정 조문 검색(A6)이 있다. 댐이 정해지지 않은 질문도 행위 호출 단계를 거친다(댐이 필요 없는 행위만 쓸 수 있다).
기존 구조와 같게 두는 것
 - 행위를 부르지 않았거나 성공한 호출이 없으면 근거 묶음은 baseline의 것과 글자까지 같다.
 - 행위 결과가 있으면 baseline 근거 묶음의 "근거 사용 원칙" 앞에 구역 하나를 끼운다.
   질의 불가였던 질문에 행위 결과가 생긴 경우에만 "질의 불가" 줄을 "정해진 절차로는 조회되지 않음"으로 바꾼다(답변 지시문이 질의 불가이면 답하지 말라고 하기 때문).
"""
import json, re, time

import common as C
import baseline as B
import tools as T
import actions as A

MAX_CALLS = 5
MARK = '\n■ 근거 사용 원칙'


def system_prompt(R):
    has = bool(A.dam_id(R))
    return (C.prompt('actions').replace('{ACTIONS}', A.describe_actions(has)).replace('{SCOPE}', A.describe_scope(R))
            .replace('{MAX_CALLS}', str(MAX_CALLS)).replace('{NOW}', C.now_block()))


def action_stage(R, b, question, call, tr, rt_fetch=None):
    ctx = {'R': R, 'known': T.numbers(b) | T.numbers(question), 'rt_fetch': rt_fetch}; obs = []; seen = set(); retried = False
    # 의도에 따라 코드가 실행하는 행위(KG의 servesIntent). 현재 상태를 묻는 질문이면 실시간 값을 읽는다. LLM의 선택에 맡기지 않는다
    for aid in (A.auto_actions(R) if R.get('status') == 'ok' else []):
        ok, text = A.run(aid, {'var': A.all_vars(R)}, 0, ctx)
        tr['auto_actions'].append({'action': aid, 'ok': ok, 'observation': text})
        obs.append({'n': 0, 'action': aid, 'text': text if ok else '%s. 지금의 값은 근거에 없다.' % text, 'auto': True}); ctx['known'] |= T.numbers(text)
    msgs = [{'role': 'system', 'content': system_prompt(R)}, {'role': 'user', 'content': add_results(b, obs, False)}]
    while True:
        if tr['tool_calls'] >= MAX_CALLS:
            tr['tool_stage'] = 'limit'; break
        raw = call(msgs, max_tokens=700); j, _ = C.parse_json(raw); step = {'raw': raw, 'parsed': j}; tr['steps'].append(step)
        msgs.append({'role': 'assistant', 'content': raw})
        if j is None or not (j.get('finish') or j.get('action')):
            if retried:
                tr['tool_stage'] = 'bad_json'; break
            retried = True
            msgs.append({'role': 'user', 'content': 'JSON 객체 하나만 출력하세요. 행위 호출이면 {"action": ..., "args": {...}}, 끝이면 {"finish": true}'}); continue
        if j.get('finish'):
            tr['tool_stage'] = 'finished'; break
        aid, args = str(j.get('action')).strip().upper(), j.get('args') or {}
        tr['tool_calls'] += 1; n = tr['tool_calls']
        key = (aid, json.dumps(args, sort_keys=True, ensure_ascii=False))
        if key in seen:
            msgs.append({'role': 'user', 'content': '앞에서 이미 한 호출과 같습니다(결과도 같습니다). 다른 호출을 하거나 {"finish": true}로 끝내세요.'}); continue
        seen.add(key)
        ok, text = A.run(aid, args, n, ctx)
        step.update(action=aid, args=args, ok=ok, observation=text)
        if ok:
            obs.append({'n': n, 'action': aid, 'text': text}); ctx['known'] |= T.numbers(text)
        msgs.append({'role': 'user', 'content': '행위 결과 %d%s:\n%s' % (n, '' if ok else ' (실패)', text)})
    tr['realtime_log'] = ctx.get('rt_log', [])
    return obs


def add_results(b, obs, refused):
    """baseline 근거 묶음에 행위 결과 구역 하나를 끼운다. 결과가 없으면 그대로 돌려준다."""
    if not obs:
        return b
    name = lambda aid: A.kg().ent['ACT:' + aid]['props']['actionName']
    n = len(re.findall(r'^■ 근거 \d+\.', b, flags=re.M)) + 1
    sec = ['\n■ 근거 %d. 행위 결과. 코드가 저장소에서 읽거나 계산하거나 찾은 것이다. [CALC:...]가 붙은 값은 코드가 계산한 값이다.' % n]
    sec += [('(의도에 따라 코드가 실행, %s %s)\n%s' % (o['action'], name(o['action']), o['text'])) if o.get('auto') else ('(행위 호출 %d, %s %s)\n%s' % (o['n'], o['action'], name(o['action']), o['text'])) for o in obs]
    if refused:
        b = b.replace('■ 질의 불가: ', '■ 정해진 절차로는 조회되지 않음: ', 1) + MARK + '\n' + B.PRINCIPLES
    i = b.rfind(MARK)
    return b[:i] + '\n' + '\n'.join(sec) + '\n' + b[i:]


def run(question, llm=C.chat, cy=None, rt_fetch=None):
    """질문 하나를 처리한다. 반환: 기록(dict). status는 baseline과 같다: answered, refused"""
    t0 = time.time(); tr = {'question': question, 'structure': 'actionkg', 'llm_calls': 0, 'tool_calls': 0, 'steps': [], 'auto_actions': []}

    def call(msgs, **kw):
        tr['llm_calls'] += 1
        return llm(msgs, **kw)

    raw, j = B.intent_llm(question, call); tr['intent_raw'], tr['intent'] = raw, j
    if not j:
        R = {'status': 'refused', 'reason': '의도 JSON을 얻지 못함'}
    elif not j.get('intent'):
        R = {'status': 'refused', 'reason': j.get('reason', '의도 없음')}
    else:
        R = B.retrieve(j, cy)
    b0 = B.bundle(R, question); tr['bundle_baseline'] = b0
    obs = action_stage(R, b0, question, call, tr, rt_fetch)
    b = add_results(b0, obs, R['status'] != 'ok'); tr['bundle'] = b; tr['bundle_same_as_baseline'] = b == b0
    tr['answer'] = B.answer_llm(b, call)
    tr['status'] = 'answered' if (R['status'] == 'ok' or obs) else 'refused'; tr['reason'] = R.get('reason')
    tr['retrieval_status'] = R['status']
    tr['seconds'] = round(time.time() - t0, 1)
    return tr
