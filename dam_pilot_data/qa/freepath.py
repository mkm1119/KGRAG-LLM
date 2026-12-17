#!/usr/bin/env python3
"""참고용 구조: LLM이 길을 정하는 에이전트(질문 해석과 조회 경로까지 LLM이 정한다). 주 비교 대상은 tooluse.py이고 이것은 참고로 둔다. 기존 구조(baseline.py)와 같은 KG, 같은 저장소, 같은 답변 지시문을 쓰고 질문 해석과 근거 조회만 다르다. stdlib만 사용.

  과정 1. 용어 대조          (LLM) 질문의 댐 이름과 항목 이름을 뽑음 -> (코드) KG 용어집과 대조. 같은 이름이 없는 용어는 답 앞에 알린다
  과정 2. 도구 호출의 반복   (LLM) 도구 하나를 고름 -> (코드) 온톨로지와 대조해 검증하고 실행 -> 결과를 LLM에 돌려줌 (최대 MAX_STEPS번)
                             계산(묶기, 최대·최소·평균·합·변동폭, 조건, 세기, 사칙연산)은 도구가 한다
  과정 3. 답변               (LLM) 도구 결과를 근거 묶음으로 받아 기존 구조와 같은 지시문으로 답을 쓴다
  과정 4. 답변 검증          (코드) 답의 출처 번호와 숫자가 근거 묶음에 있는지, 문장에 붙인 출처 번호의 줄에 그 숫자와 시각이 있는지 본다
                             실패하면 한 번 다시 쓰게 하고, 또 실패하면 근거 묶음을 그대로 제시한다

근거 문헌: 자료 접근을 온톨로지로 제약하고 호출을 실행 전에 검증(Davletiyarov 외, 2026), 계산을 LLM 밖에서 하고 답의 숫자를 대조(Kong 외, 2026),
도구를 번갈아 부르는 방식(Yao 외, 2023).
도구 선택 지시문에는 도구 사용법과 출력 형식만 둔다. 질문이나 답변을 제약하는 규칙과 실제 질문과 겹치는 예시는 넣지 않는다.
"""
import json, re, time

import common as C
import tools as T

MAX_STEPS = 8


def system_prompt():
    return C.prompt('freepath').replace('{SCHEMA}', T.kg().schema_text()).replace('{MAX_STEPS}', str(MAX_STEPS)).replace('{NOW}', C.now_block())


def parse_step(txt):
    """LLM 출력에서 첫 JSON 객체 하나를 읽는다. 뒤에 다른 글이 붙어 있어도 첫 객체만 읽고, 닫는 괄호가 모자라면 채워 본다. 못 읽으면 None."""
    txt = txt or ''; i = txt.find('{')
    if i < 0:
        return None
    for tail in ('', '}', '}}'):
        try:
            j, _ = json.JSONDecoder(strict=False).raw_decode(txt[i:].rstrip() + tail)
        except Exception:
            continue
        return j if isinstance(j, dict) else None
    return None


# ---- 답변 검증: 출처 번호와 숫자를 관찰과 대조한다
_N = r'-?\d[\d,]*(?:\.\d+)?'
MEA_AGG = re.compile(r'(%s) \S+ \((?:\d\d-\d\d )?\d\d:\d\d \[(MEA:[^\]\s]+)\]\)' % _N)
MEA_RNG = re.compile(r'(?:최고|최저) (%s) (?:\d\d-\d\d )?\d\d:\d\d \[(MEA:[^\]\s]+)\]' % _N)
HM = re.compile(r'(?<!\d)(\d{1,2}):(\d{2})(?!\d)')


def pair_index(obs_text):
    """출처 번호마다 그 번호가 붙은 관찰 줄과, 그 줄에서 그 번호에 딸린 숫자를 모은다."""
    lines, vals = {}, {}
    f = lambda s: float(s.replace(',', ''))
    # 관찰 하나 안에서 출처 번호가 없는 줄(머리글, 기간, 묶음 수)은 그 관찰의 모든 번호에 딸린 맥락으로 본다
    ctx = {}
    for blk in re.split(r'(?m)^■ 관찰 ', obs_text):
        head = '\n'.join(l for l in blk.split('\n') if not T.TAG.findall(l))
        for t in set(T.TAG.findall(blk)):
            ctx[t] = ctx.get(t, '') + '\n' + head
    for ln in obs_text.split('\n'):
        tags = T.TAG.findall(ln)
        if not tags:
            continue
        for t in set(tags):
            lines.setdefault(t, []).append(ln)
        if ln.startswith('[MEA:'):                      # 시간별 원값 줄: 줄의 값이 모두 그 시각의 값
            vals.setdefault(tags[0], set()).update(abs(x) for x in T.numbers(T.TAG.sub(' ', ln)))
        agg = MEA_AGG.findall(ln) + MEA_RNG.findall(ln)
        for v, t in agg:                                # 묶음 줄: 괄호 앞의 값만 그 시각의 값
            vals.setdefault(t, set()).add(abs(f(v)))
        if agg:                                         # 같은 묶음 줄의 계산값(range, mean 등)은 그 줄의 어느 번호로 인용해도 된다
            mine = {abs(f(v)) for v, _ in agg}
            calc = {abs(x) for x in T.numbers(T.TAG.sub(' ', re.sub(r'\((?:최고|최저)[^)]*\)|\((?:\d\d-\d\d )?\d\d:\d\d \[[^\]]+\]\)', ' ', ln)))} - mine
            for _, t in agg:
                vals[t] |= {x for x in calc if x != int(x) or x > 31}
    for t in lines:
        lines[t].append(ctx.get(t, ''))
        if t in vals:
            vals[t] |= {abs(x) for x in T.numbers(ctx.get(t, '')) if x != int(x) or abs(x) > 31}
    return lines, vals


def pair_check(answer, obs_text, question):
    """문장(줄)에 붙인 출처 번호의 관찰 줄에 그 문장의 숫자와 시각이 있는지 본다. 반환: 짝이 확인되지 않은 것의 목록"""
    lines, vals = pair_index(obs_text); qn = {abs(x) for x in T.numbers(question)}; bad = []
    near = lambda x, S: any(abs(x - k) <= 5e-5 * max(1.0, abs(k)) for k in S)
    for ln in (answer or '').split('\n'):
        tags = [t for t in T.TAG.findall(ln) if t in lines]
        if not tags:
            continue
        pool, text = set(), ''
        for t in tags:
            src = '\n'.join(lines[t]); text += '\n' + src
            pool |= vals[t] if t in vals else {abs(x) for x in T.numbers(T.TAG.sub(' ', src))}
        body = re.sub(r'\[[^\]]*\]', ' ', ln)
        for x in sorted({abs(v) for v in T.numbers(body)}):
            if x == int(x) and x <= 31:
                continue
            if not near(x, pool) and not near(x, qn):
                bad.append('%s (문장: %s)' % (T.num(float(x)), ln.strip()[:60]))
        for h, m in set(HM.findall(body)):
            hm = '%02d:%s' % (int(h), m)
            if hm not in text and ('%d:%s' % (int(h), m)) not in text and hm not in question:
                bad.append('%s (문장: %s)' % (hm, ln.strip()[:60]))
    return bad


def verify(answer, obs_text, question):
    valid = set(T.TAG.findall(obs_text)); used = T.TAG.findall(answer or '')
    bad_tags = sorted({u for u in used if u not in valid})
    body = T.TAG.sub(' ', answer or '')
    body = re.sub(r'\[[^\]]*\]', ' ', body)
    known = {abs(x) for x in T.numbers(obs_text) | T.numbers(question)}
    bad_nums = sorted({x for x in (abs(v) for v in T.numbers(body)) if x not in known and not (x == int(x) and x <= 31)
                       and not any(abs(x - k) <= 5e-5 * max(1.0, abs(k)) for k in known)})
    return {'n_tags': len(used), 'bad_tags': bad_tags, 'bad_numbers': [T.num(float(b)) for b in bad_nums], 'no_tags': bool(valid) and not used,
            'bad_pairs': pair_check(answer, obs_text, question)}


def answer_step(question, observations, llm):
    obs_text = '\n\n'.join('■ 관찰 %d (%s)\n%s' % (k + 1, o['tool'], o['text']) for k, o in enumerate(observations))
    # 답변 지시문은 기존 구조와 같은 것(prompts/answer.md)을 쓴다. 도구 결과가 근거 묶음이다. 계산값 표시에 대한 한 줄만 덧붙인다
    msgs = [{'role': 'system', 'content': C.prompt('answer').rstrip() + '\n- `[CALC:...]`가 붙은 값은 코드가 계산한 값이다. 그대로 옮기고 다시 계산하지 않는다.\n'},
            {'role': 'user', 'content': '■ 질문: %s\n\n■ 근거 묶음 (도구가 돌려준 결과)\n%s' % (question, obs_text)}]
    ans = llm(msgs, max_tokens=2000); chk = verify(ans, obs_text, question); out = {'first': chk, 'retry': False, 'fallback': False}
    hard = lambda c: c['bad_tags'] or c['bad_numbers'] or c['no_tags']
    if hard(chk) or chk['bad_pairs']:
        why = []
        if chk['bad_tags']:
            why.append('관찰에 없는 출처 번호: %s' % ', '.join('[%s]' % b for b in chk['bad_tags']))
        if chk['bad_numbers']:
            why.append('관찰에 없는 숫자: %s (다시 계산하지 말고 관찰의 값을 그대로 옮긴다)' % ', '.join(chk['bad_numbers']))
        if chk['no_tags']:
            why.append('사실 문장에 출처 번호가 없음')
        if chk['bad_pairs']:
            why.append('붙인 출처 번호의 관찰 줄에 없는 값이나 시각: %s' % '; '.join(chk['bad_pairs'][:6]))
        msgs += [{'role': 'assistant', 'content': ans}, {'role': 'user', 'content': '검증에서 걸렸습니다. ' + '; '.join(why) + '. 같은 형식으로 답변 전체를 다시 쓰세요.'}]
        ans2 = llm(msgs, max_tokens=2000); chk2 = verify(ans2, obs_text, question); out.update(retry=True, final=chk2)
        if hard(chk2):
            out['fallback'] = True
            ans = '답변이 검증(출처 번호와 숫자 대조)을 통과하지 못해, 도구가 돌려준 결과를 그대로 제시합니다.\n\n' + obs_text
        else:
            ans = ans2
            if chk2['bad_pairs']:      # 값은 관찰에 있으나 출처와의 짝이 확인되지 않음: 답은 두되 알린다
                ans += '\n\n※ 코드 검증: 다음 값은 문장에 붙은 출처 번호의 관찰에서 확인되지 않았습니다. ' + '; '.join(chk2['bad_pairs'][:6])
    return ans, out


def run(question, llm=C.chat):
    """질문 하나를 처리한다. 반환: 기록(dict). status: answered, fallback, declined, asked, failed"""
    t0 = time.time()
    tr = {'question': question, 'structure': 'freepath', 'steps': [], 'llm_calls': 0, 'tool_calls': 0}

    def call(msgs, **kw):
        tr['llm_calls'] += 1
        return llm(msgs, **kw)

    msgs = [{'role': 'system', 'content': system_prompt()}, {'role': 'user', 'content': '질문: ' + question}]
    known = set(T.numbers(question)); obs = []; bad_json = 0; seen_calls = set()
    # 앞 단계: 질문의 용어를 뽑아(LLM) KG 용어집과 대조한다(코드)
    miss = []
    try:
        raw = call([{'role': 'system', 'content': C.prompt('freepath_terms')},
                    {'role': 'user', 'content': question}], max_tokens=200)
        tj = parse_step(raw) or {}
        text, miss = T.ground_terms([x for x in tj.get('dams') or [] if isinstance(x, str)], [x for x in tj.get('items') or [] if isinstance(x, str)])
        tr['terms'] = {'raw': raw, 'parsed': tj, 'missing': miss, 'observation': text}
        if tj.get('dams') or tj.get('items'):
            obs.append({'tool': '용어 대조', 'text': text}); msgs.append({'role': 'user', 'content': '관찰 0 (용어 대조):\n' + text})
    except Exception as e:
        tr['terms'] = {'error': '%s: %s' % (type(e).__name__, e)}
    note = ('※ 코드 검증: 질문의 용어 가운데 KG에 같은 이름이 없는 것: %s\n\n' % ', '.join(miss)) if miss else ''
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
            tr.update(status='declined', answer=note + '■ 답할 수 없음: %s' % j['decline']); break
        if j.get('ask'):
            tr.update(status='asked', answer='■ 확인이 필요함: %s' % j['ask']); break
        if j.get('finish') or over:
            if not [o for o in obs if o['tool'] != '용어 대조']:
                tr.update(status='failed', reason='근거 없이 끝내려 함'); break
            ans, chk = answer_step(question, obs, call)
            tr.update(status='fallback' if chk['fallback'] else 'answered', answer=note + ans, verify=chk); break
        name, args = j.get('tool'), j.get('args') or {}
        key = (name, json.dumps(args, sort_keys=True, ensure_ascii=False))
        if key in seen_calls:
            msgs.append({'role': 'user', 'content': '앞에서 이미 한 호출과 같습니다(결과도 같습니다). 다른 호출을 하거나 finish, decline, ask 가운데 하나로 끝내세요.'}); tr['tool_calls'] += 1; continue
        seen_calls.add(key)
        tr['tool_calls'] += 1; n = tr['tool_calls']
        ok, text = T.run(name, args, n, known)
        step.update(tool=name, args=args, ok=ok, observation=text)
        if ok:
            obs.append({'tool': name, 'text': text}); known |= T.numbers(text)
        msgs.append({'role': 'user', 'content': '관찰 %d%s:\n%s' % (n, '' if ok else ' (실패)', text)})
    tr['seconds'] = round(time.time() - t0, 1)
    return tr
