#!/usr/bin/env python3
"""기존 구조(고정 절차). 랩미팅 자료(2026.10.16 3장, 2026.11.06 4장)에 적은 다섯 과정을 그대로 따른다. stdlib만 사용.

  과정 1. 의도·값 추출 (LLM)   지시문의 의도 목록(CQ1~CQ6)과 허용되는 댐 안에서 고르고 값을 JSON으로 적는다
  과정 2. 입력 확인 (코드)      의도가 CQ1~CQ6 안인지, 댐이 4개 댐 안인지, 기간을 읽을 수 있는지 확인한다
  과정 3. KG 검색과 외부 저장소 조회 (코드)   의도마다 정해 둔 Cypher 템플릿에 댐과 기간만 넣어 실행하고, KG의 키로 측정·문서 저장소를 읽는다
  과정 4. 근거 묶음 (코드)      의도별 구역, 항목마다 출처 번호, 저장소 원값 그대로(계산한 값은 넣지 않는다), 끝에 근거 사용 원칙 3문장
  과정 5. 답변 (LLM)            근거 묶음만 사실로 쓰고 출처 번호를 붙이며, 근거와 판단을 나눠 쓴다

지시문은 그 랩미팅에서 쓴 판(2026-10-14)에서 질문의 답을 미리 정해 두는 문장을 뺀 것이다(qa/README.md). 그 뒤에 82개 질문과 시연을 보며 덧붙인 것(출처 번호 재검사와 다시 쓰기,
"자료에 있는 항목" 목록, 금지 문장들, 의도 보정, 답변 다듬기)은 넣지 않았다.
랩미팅 자료에 없는데 넣은 것은 둘이다. (1) 지시문 끝의 기준 시각(common.now_block. 두 구조가 같이 쓴다)
(2) 기간의 정시 행이 MAX_ROWS를 넘으면 처음·마지막 행과 변수별 최대·최소 행만 싣는 것. 이것이 없으면 긴 기간의 질문은 모델 입력 한도를 넘어 실행되지 않는다.
KG는 Neo4j에 Cypher로 조회한다(환경변수 NEO4J_HOME).
"""
import csv, json, os, re, subprocess, time
from datetime import datetime

import common as C

INTENTS = ('CQ1', 'CQ2', 'CQ3', 'CQ4', 'CQ5', 'CQ6')
DAMS = {'충주': '충주댐', '충주댐': '충주댐', '소양강': '소양강댐', '소양강댐': '소양강댐', '횡성': '횡성댐', '횡성댐': '횡성댐', '광동': '광동댐', '광동댐': '광동댐'}
MAX_ROWS = 100


# ---- 과정 1. 의도·값 추출 (LLM)
def intent_llm(question, llm):
    sys_p = C.prompt('intent').rstrip() + '\n\n' + C.now_block()
    raw = llm([{'role': 'system', 'content': sys_p}, {'role': 'user', 'content': question}])
    j, dups = C.parse_json(raw)
    if j is None:
        raw2 = llm([{'role': 'system', 'content': sys_p}, {'role': 'user', 'content': question},
                    {'role': 'assistant', 'content': raw}, {'role': 'user', 'content': 'JSON 하나만 다시 출력하세요.'}])
        raw, (j, dups) = raw + '\n--- 재시도 ---\n' + raw2, C.parse_json(raw2)
    if dups:
        j = {'intent': [], 'reason': '질문에 같은 종류의 값(%s)이 둘 이상 있어 한 번에 처리하지 않음' % ', '.join(dups)}
    return raw, j


# ---- 과정 2. 입력 확인 (코드)
def check(req):
    its = req.get('intent')
    its = [its] if isinstance(its, str) else its
    if not its or any(i not in INTENTS for i in its):
        return None, '정해진 의도(CQ1~CQ6) 밖: %s' % its
    out = {'intent': [i for i in INTENTS if i in its]}
    t = req.get('target')
    if out['intent'] == ['CQ6'] and t:
        if not isinstance(t, dict) or t.get('type') not in ('approval', 'operation', 'criterion') or not t.get('id'):
            return None, 'CQ6 대상 오류'
        out['target'] = t
        return out, None
    d = req.get('dam')
    dam = DAMS.get(d) if isinstance(d, str) else None
    if dam is None:
        return None, '범위 밖의 댐: %s' % (d,)
    out['dam'] = dam
    try:
        s, e = C.period(req.get('period', '전체'))
    except Exception as x:
        return None, '시점 형식 오류: %s' % x
    out['start'], out['end'] = (s, e) if s else (datetime(1900, 1, 1), datetime(2999, 1, 1))
    out['period'] = req.get('period', '전체')
    return out, None


# ---- 과정 3. KG 검색(의도별 Cypher 템플릿)과 외부 저장소 조회 (코드)
Q_STATE = "MATCH (d:Dam {damName:$dam})-[:hasHydrometeorologicalState]->(h) RETURN h.id AS id, h.variableType AS var, h.stationCode AS code ORDER BY var"
Q_OPS = ("MATCH (o:Operation)-[:performedOnDam]->(d:Dam {damName:$dam}) WHERE o.operationTime >= datetime($s) AND o.operationTime < datetime($e) "
         "OPTIONAL MATCH (a:Approval)-[:authorizes]->(o) RETURN o.id AS op, o.operationType AS type, toString(o.operationTime) AS time, a.id AS approval ORDER BY time, op, approval")
Q_APPS = ("MATCH (a:Approval)-[:concernsDam]->(d:Dam {damName:$dam}) WHERE a.approvalTime >= date($s) AND a.approvalTime < date($e) "
          "RETURN a.id AS approval, toString(a.approvalTime) AS date, a.approvalContent AS content ORDER BY date, approval")
Q_CRI = "MATCH (c:Criterion)-[:appliesToDam]->(d:Dam {damName:$dam}) RETURN c.id AS id, c.criterionType AS type, c.criterionValue AS value, c.unit AS unit"
Q_EVI = "MATCH (x:Entity {id:$id})-[:supportedBy]->(e:EvidenceSource) RETURN e.id AS ev, e.sourceTitle AS title, e.sourceType AS type, e.sourceLocator AS locator ORDER BY ev"


def cypher(query, **params):
    cs = os.path.join(os.environ.get('NEO4J_HOME', ''), 'bin', 'cypher-shell')
    env = dict(os.environ, LC_ALL='C.UTF-8', LANG='C.UTF-8', JAVA_TOOL_OPTIONS='-Dfile.encoding=UTF-8 -Dstdout.encoding=UTF-8 -Dstderr.encoding=UTF-8 -Dsun.jnu.encoding=UTF-8')
    cmd = [cs, '-a', 'bolt://localhost:7687', '--format', 'plain']
    for k, v in params.items():
        cmd += ['--param', '%s => %s' % (k, json.dumps(v, ensure_ascii=False))]
    out = subprocess.run(cmd + [query], capture_output=True, text=True, env=env).stdout
    lines = [l for l in out.splitlines() if l and not l.startswith('Picked up')]
    if not lines:
        return []
    rd = list(csv.reader(lines, skipinitialspace=True, escapechar='\\')); head = rd[0]
    return [dict(zip(head, r)) for r in rd[1:]]


def retrieve(req, cy=None):
    cy = cy or cypher
    q, err = check(req)
    if err:
        return {'status': 'refused', 'reason': err}
    its = q['intent']; R = {'status': 'ok', 'intent': its, 'dam': q.get('dam'), 'period': q.get('period')}
    evi = lambda nid: cy(Q_EVI, id=nid)
    if 'target' in q:
        t = q['target']; nid = ('APR:' if t['type'] == 'approval' else '') + str(t['id']).replace('APR:', '')
        R['evidence'] = {nid: evi(nid)}
        return R
    dam = q['dam']; hs = cy(Q_STATE, dam=dam); code = hs[0]['code']; R['station_code'] = code
    R['hms'] = hs                                       # 이 댐의 측정 변수 목록. 근거 묶음에는 쓰지 않는다(tooluse.py의 도구가 쓴다)
    st = C.store(); ev = {}
    if 'CQ1' in its:                                    # 현재 상태 = 저장된 가장 최근 시각
        R['state_now'] = st.at(code, st.latest(code))
        for h in hs:
            ev[h['id']] = evi(h['id'])
    if 'CQ5' in its:                                    # 운영기준과 그 근거 원문
        R['criteria'] = cy(Q_CRI, dam=dam)
        for c in R['criteria']:
            ev[c['id']] = evi(c['id'])
            c['document'] = [dict(C.document(e['locator']) or {}, ev=e['ev']) for e in ev[c['id']] if C.document(e['locator'])]
    ops = []
    if 'CQ3' in its or 'CQ2' in its:
        ops = cy(Q_OPS, dam=dam, s=q['start'].strftime('%Y-%m-%dT%H:%M:00'), e=q['end'].strftime('%Y-%m-%dT%H:%M:00'))
    if 'CQ3' in its:                                    # 운영행위와 허가한 승인
        R['operations'] = ops
        for o in ops:
            ev[o['op']] = evi(o['op'])
            if o.get('approval'):
                ev[o['approval']] = evi(o['approval'])
    if 'CQ2' in its:                                    # 상태. 운영행위와 함께면 각 운영 시각의 행, 아니면 기간 안의 행
        if 'CQ3' in its:
            seen, R['state_at_operations'] = set(), []
            for o in ops:
                if o['op'] not in seen:
                    seen.add(o['op'])
                    R['state_at_operations'].append({'op': o['op'], 'time': o['time'][:16].replace('T', ' '),
                                                     'rows': st.at(code, datetime.strptime(o['time'][:16], '%Y-%m-%dT%H:%M'))})
        else:
            rows = st.span(code, q['start'], q['end'])
            if len(rows) > MAX_ROWS:
                R['state_period_summary'] = summarize(rows)
            else:
                R['state_period'] = rows
    if 'CQ4' in its:                                    # 승인
        R['approvals'] = cy(Q_APPS, dam=dam, s=q['start'].strftime('%Y-%m-%d'), e=q['end'].strftime('%Y-%m-%d'))
        for a in R['approvals']:
            ev[a['approval']] = evi(a['approval'])
    if 'CQ6' in its:                                    # 조회한 항목의 근거 출처
        R['evidence'] = ev
    return R


def summarize(rows):
    """긴 기간의 정시 행을 줄인다. 처음·마지막 행과 변수별 최대·최소 행을 원값 그대로 고른다. 계산한 값은 만들지 않는다."""
    num = lambda v: float(v) if v not in ('', None) else None
    S = {'n_rows': len(rows), 'first': rows[:1], 'last': rows[-1:], 'vars': {}}
    for n in C.ORDER:
        vals = [(num(v[n]), t, v) for t, v in rows if num(v[n]) is not None]
        if vals:
            hi = max(vals, key=lambda x: x[0]); lo = min(vals, key=lambda x: x[0])
            S['vars'][n] = {'max': [(hi[1], hi[2])], 'min': [(lo[1], lo[2])]}
    return S


# ---- 과정 4. 근거 묶음 (코드)
PRINCIPLES = ('1. 위 근거에 있는 내용만 사실로 쓰고, 문장마다 출처 번호를 붙인다.\n'
              '2. 비교나 해석은 LLM의 판단임을 밝히고, 어느 근거에서 나온 판단인지 적는다.\n'
              '3. 근거에 없는 내용은 "자료에 없음"이라고 답한다.')


def bundle(R, question):
    if R.get('status') != 'ok':
        return '■ 질문: %s\n■ 질의 불가: %s' % (question, R.get('reason', ''))
    dam, code = R.get('dam'), R.get('station_code')
    rows = lambda rs: [C.mea_line(code, t, v) for t, v in rs] or ['(해당 시각의 측정값 없음)']
    p = R.get('period')
    o = ['■ 질문: ' + question, '■ 대상: %s, 기간 %s' % (dam or '(지정 항목)', p if isinstance(p, str) else json.dumps(p, ensure_ascii=False))]
    n = 0
    if 'state_now' in R:
        n += 1; o.append('\n■ 근거 %d. 현재 상태 (CQ1) 저장된 가장 최근 시각이며 실시간이 아님' % n); o += rows(R['state_now'])
    if 'criteria' in R:
        n += 1; o.append('\n■ 근거 %d. 운영기준 (CQ5)' % n)
        if not R['criteria']:
            o.append('이 댐에 적용되는 홍수기 제한수위 자료 없음 (연계운영규정 별표3에 수록되지 않음)')
        for c in R['criteria']:
            o.append('[%s] %s %s: %s %s' % (c['id'], dam, c['type'], c['value'], c['unit']))
            for d in c.get('document', []):
                o.append('[%s] %s 원문:\n%s' % (d['ev'], d['doc_title'], re.sub(r'\n\s*\n+', '\n', d['text'])))
    if 'operations' in R:
        n += 1; o.append('\n■ 근거 %d. 운영행위와 허가한 승인 (CQ3) 운영행위의 시각은 비고에 적힌 시각, 없으면 승인된 방류 시작 시각이다.' % n)
        g = {}
        for x in R['operations']:
            g.setdefault(x['op'], {'type': x['type'], 'time': x['time'][:16].replace('T', ' '), 'aps': []})
            if x.get('approval'):
                g[x['op']]['aps'].append(x['approval'])
        for oid, v in g.items():
            o.append('[%s] %s, 시각 %s' % (oid, v['type'], v['time']) + (' ← 승인 ' + ', '.join('[%s]' % a for a in v['aps']) if v['aps'] else ''))
        if not g:
            o.append('(해당 기간의 운영행위 없음)')
    if 'state_at_operations' in R:
        n += 1; o.append('\n■ 근거 %d. 운영 시각의 상태 (CQ2) 정각이 아닌 시각은 앞뒤 정시 행을 모두 준다.' % n)
        for s in R['state_at_operations']:
            o.append('[%s] %s' % (s['op'], s['time'])); o += ['  ' + l for l in rows(s['rows'])]
    if 'state_period' in R:
        n += 1; o.append('\n■ 근거 %d. 기간의 상태 (CQ2)' % n); o += rows(R['state_period'])
    if 'state_period_summary' in R:
        S = R['state_period_summary']
        n += 1; o.append('\n■ 근거 %d. 기간의 상태 (CQ2) 정시 행이 %d개여서 전부 싣지 않고 아래 행만 싣는다.' % (n, S['n_rows']))
        o.append('처음 행: ' + rows(S['first'])[0]); o.append('마지막 행: ' + rows(S['last'])[0])
        for v in C.ORDER:
            if v in S['vars']:
                o.append('%s 최대 행: %s' % (v, rows(S['vars'][v]['max'])[0])); o.append('%s 최소 행: %s' % (v, rows(S['vars'][v]['min'])[0]))
    if 'approvals' in R:
        n += 1; o.append('\n■ 근거 %d. 방류 승인 (CQ4)' % n)
        for a in R['approvals']:
            o.append('[%s] 승인일 %s: %s' % (a['approval'], a['date'], a['content']))
        if not R['approvals']:
            o.append('(해당 기간의 승인 없음)')
    if 'evidence' in R:
        n += 1; o.append('\n■ 근거 %d. 출처 (CQ6)' % n)
        for k, evs in R['evidence'].items():
            for e in evs:
                o.append('[%s] ← [%s] %s, 위치: %s' % (k, e['ev'], e['title'], e['locator']))
    o.append('\n■ 근거 사용 원칙\n' + PRINCIPLES)
    return '\n'.join(o)


# ---- 과정 5. 답변 (LLM)
def answer_llm(text, llm):
    return llm([{'role': 'system', 'content': C.prompt('answer')}, {'role': 'user', 'content': text}], max_tokens=2500)


def run(question, llm=C.chat, cy=None):
    """질문 하나를 처리한다. 반환: 기록(dict). status: answered(답변을 씀), refused(질의 불가 사유를 답변 과정이 전함)"""
    t0 = time.time(); tr = {'question': question, 'structure': 'baseline', 'llm_calls': 0}

    def call(msgs, **kw):
        tr['llm_calls'] += 1
        return llm(msgs, **kw)

    raw, j = intent_llm(question, call); tr['intent_raw'], tr['intent'] = raw, j
    if not j:
        R = {'status': 'refused', 'reason': '의도 JSON을 얻지 못함'}
    elif not j.get('intent'):
        R = {'status': 'refused', 'reason': j.get('reason', '의도 없음')}
    else:
        R = retrieve(j, cy)
    b = bundle(R, question); tr['bundle'] = b
    tr['answer'] = answer_llm(b, call)
    tr['status'] = 'answered' if R['status'] == 'ok' else 'refused'; tr['reason'] = R.get('reason')
    tr['seconds'] = round(time.time() - t0, 1)
    return tr
