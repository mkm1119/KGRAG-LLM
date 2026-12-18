#!/usr/bin/env python3
"""행위(Action) 실행기. LLM이 낸 행위 호출을 지식그래프의 행위 층과 대조한 뒤 실행한다. stdlib만 사용.
행위의 목록, 입력 형식, 읽을 수 있는 변수, 변수의 저장 기간과 허용 계산, 시각을 받을 수 있는 개체는 모두 KG(kgv4_action_*.csv)에서 읽는다.
이 파일에는 행위별 실행 방법(어느 도구를 어떻게 부르는지)만 있다. 정의는 qa/actions/ACTION_DEFINITION.md.

실행 전 대조 (통과하지 못하면 실행하지 않고 이유를 돌려준다)
  1. 행위가 KG에 있고 쓸 수 있는 상태인가(available)
  2. 댐이 필요한 행위인데 댐이 정해졌는가(과정 1~3에서 확정된 댐)
  3. 변수가 그 댐의 측정 변수이고, 이 행위가 읽을 수 있는 변수인가(readsVariable)
  4. 시각을 받는 개체가 이 행위에 허용된 클래스(timeEntityClass)이고 그 댐의 것인가
  5. 시각·기간이 읽을 수 있는 범위인가. 자료원에서 받는 변수(liveSource)는 지금보다 뒤의 시각만 막는다(과거는 자료원에 묻는다). 아니면 dataStart~dataEnd
  6. 계산 종류가 그 변수에 허용된 것인가(allowedAggregation)
  7. 실시간 행위는 질문이 지금의 값을 묻는 것인가(의도에 CQ1)
  8. 계산식의 숫자가 근거에 있는 값인가(tools.t_calc)
"""
import csv, json, math, os, re
from datetime import datetime, timedelta

import common as C
import kg as kgs
import tools as T

LAW_TOP = 3; LAW_CAP = 1200
_kg = None; _law = None; _live = None


def live():
    """측정자료를 읽는 곳(realtime.LiveStore). 기본은 전 기간을 자료원(API)에서 받는다."""
    global _live
    if _live is None:
        import realtime as RT
        _live = RT.LiveStore(C.store())
    return _live


def measure(a, n):
    import realtime as RT
    try:
        return T.t_measure(a, n, live())
    except RT.Unavailable as e:
        raise Refuse('자료원에서 받지 못함: %s' % e)


def kg():
    global _kg
    if _kg is None:
        _kg = kgs.KG(layers=('kgv4', 'kgv4_action'))
    return _kg


class Refuse(Exception):
    pass


def actions():
    return sorted((e for e in kg().ent.values() if e['class'] == 'Action'), key=lambda e: e['id'])


def describe_actions(has_dam):
    o = []
    for a in actions():
        p = a['props']
        if p['available'] != 'true' or (p['needsDam'] == 'true' and not has_dam):
            continue
        aid = a['id'].split(':')[1]
        o.append('- **%s %s** (%s): %s\n  조건: %s\n  `{"action": "%s", "args": %s}`' % (aid, p['actionName'], p['actionType'], p['output'], p['precondition'], aid, p['inputSchema']))
    return '\n'.join(o)


def dam_id(R):
    return 'DAM:' + R['station_code'] if R.get('station_code') else None


def describe_scope(R):
    d = dam_id(R)
    if not d:
        return '- 댐이 정해지지 않았다. 댐이 필요한 행위는 쓸 수 없다.'
    o = ['- 댐: %s (이 댐의 자료만 읽을 수 있음)' % R['dam'], '- 변수(단위, 읽을 수 있는 기간, 허용되는 계산):']
    for _, _, h in sorted(kg().neighbors(d, 'hasHydrometeorologicalState'), key=lambda x: x[2]['id']):
        p = h['props']; o.append('  - %s (%s, %s ~ %s, %s)' % (p['variableType'], p['unit'], '자료원에 있는 과거' if p.get('liveSource') else p['dataStart'].replace('T', ' '), '지금' if p.get('liveSource') else p['dataEnd'].replace('T', ' '), p['allowedAggregation']))
    return '\n'.join(o)


# ---------------------------------------------------------------- 대조
def _vars(aid, args, R):
    vs = args.get('var'); vs = [vs] if isinstance(vs, str) else (vs or [])
    mine = {h['props']['variableType']: h for _, _, h in kg().neighbors(dam_id(R), 'hasHydrometeorologicalState')}
    ok = {o for p, o in kg().out.get('ACT:' + aid, []) if p == 'readsVariable'}
    bad = [v for v in vs if v not in mine or mine[v]['id'] not in ok]
    if not vs or bad:
        raise Refuse('var에는 이 댐의 변수 이름을 넣는다(%s)%s' % (', '.join(sorted(mine)), '. 없는 이름: %s' % ', '.join(map(str, bad)) if bad else ''))
    return [mine[v] for v in vs]


def _entity_time(aid, eid, R):
    """시각을 KG 개체에서 받는다. 승인은 방류 시작 시각(releaseStartTime), 운영행위는 operationTime."""
    e = kg().ent.get(str(eid).strip('[]')); allowed = [c for c in kg().ent['ACT:' + aid]['props']['timeEntityClass'].split(',') if c]
    if not e or e['class'] not in allowed:
        raise Refuse('%r는 이 행위가 시각을 받을 수 있는 개체(%s)가 아님. 근거 묶음의 출처 번호(예: APR:..., OPR:...)를 넣는다' % (eid, ', '.join(allowed)))
    rel = 'concernsDam' if e['class'] == 'Approval' else 'performedOnDam'
    if dam_id(R) not in [x['id'] for _, _, x in kg().neighbors(e['id'], rel)]:
        raise Refuse('[%s]는 %s의 %s이 아님' % (e['id'], R['dam'], '승인' if e['class'] == 'Approval' else '운영행위'))
    t = e['props']['releaseStartTime' if e['class'] == 'Approval' else 'operationTime']
    return e, datetime.strptime(t[:16], '%Y-%m-%dT%H:%M')


def _in_range(hs, s, e):
    """기간이 읽을 수 있는 범위인가. 자료원에서 받는 변수(liveSource)는 과거를 막지 않고(자료원에 묻는다) 지금보다 뒤만 막는다."""
    import realtime as RT
    for h in hs:
        lo = datetime.strptime(h['props']['dataStart'], '%Y-%m-%dT%H:%M'); hi = datetime.strptime(h['props']['dataEnd'], '%Y-%m-%dT%H:%M')
        if h['props'].get('liveSource'):
            if s > RT.now_kst():
                raise Refuse('%s: 지금(%s)보다 뒤의 시각은 읽을 수 없음' % (h['props']['variableType'], RT.now_kst().strftime('%Y-%m-%d %H:%M')))
            continue
        if e <= lo or s > hi:
            raise Refuse('%s의 제공 기간(%s ~ %s) 밖의 시각임' % (h['props']['variableType'], lo.strftime('%Y-%m-%d %H:%M'), hi.strftime('%Y-%m-%d %H:%M')))


def _aggs(hs, args, extra=()):
    ag = args.get('agg') or []; ag = [ag] if isinstance(ag, str) else list(ag)
    for g in list(extra):
        if g and g not in ag:
            ag.append(g)
    if not ag:
        raise Refuse('agg가 필요함')
    for h in hs:
        ok = h['props']['allowedAggregation'].split(',')
        bad = [g for g in ag if g not in ok]
        if bad:
            raise Refuse('%s에는 %s 계산을 쓸 수 없음(허용: %s)' % (h['props']['variableType'], ', '.join(bad), ', '.join(ok)))
    return ag


def _span(args):
    try:
        s, e = C.period({'start': args['start'], 'end': args.get('end') or args['start']})
    except Exception as x:
        raise Refuse('기간 형식 오류: %s' % x)
    return s, e


iso = lambda t: t.strftime('%Y-%m-%dT%H:%M')


# ---------------------------------------------------------------- 행위별 실행
def a1(args, n, ctx):
    hs = _vars('A1', args, ctx['R']); ids = [h['id'] for h in hs]; out = []
    if args.get('at_entity'):
        e, t = _entity_time('A1', args['at_entity'], ctx['R']); _in_range(hs, t, t + timedelta(hours=1))
        return '[%s]의 시각 %s 기준\n' % (e['id'], t.strftime('%Y-%m-%d %H:%M')) + measure({'hms': ids, 'at': iso(t)}, n)
    if args.get('at'):
        ats = [args['at']] if isinstance(args['at'], str) else list(args['at'])
        for a in ats:
            try:
                s, e = C.period({'at': a})
            except Exception as x:
                raise Refuse('시각 형식 오류: %s' % x)
            _in_range(hs, s, e); out.append(measure({'hms': ids, 'at': a}, n))
        return '\n'.join(out)
    if not args.get('start'):
        raise Refuse('at, at_entity, start 가운데 하나가 필요함')
    s, e = _span(args); _in_range(hs, s, e)
    return measure({'hms': ids, 'start': args['start'], 'end': args.get('end') or args['start'], 'every': 'raw'}, n)


def a2(args, n, ctx, fetch=None):
    """실시간 측정값. 질문이 지금의 값을 물을 때만(과정 1의 의도에 CQ1) 자료원을 부른다."""
    import realtime as RT
    hs = _vars('A2', args, ctx['R'])
    if 'CQ1' not in (ctx['R'].get('intent') or []):
        raise Refuse('실시간 값은 질문이 지금의 값을 물을 때만 읽는다. 과거의 값은 A1로 읽는다')
    code = ctx['R']['station_code']; fmap = json.loads(kg().ent['ACT:A2']['props']['fieldMap'])
    try:
        src, obs, vals, asked = RT.latest(code, fmap, fetch or ctx.get('rt_fetch'))
    except RT.Unavailable as e:
        raise Refuse('실시간 값을 받지 못함: %s' % e)
    tag = '[RT:%s:%s]' % (code, obs.strftime('%Y%m%d%H'))
    parts = ', '.join('%s %s %s' % (h['props']['variableType'], T.num(vals[h['props']['variableType']]) if vals.get(h['props']['variableType']) is not None else '없음', h['props']['unit']) for h in hs)
    ctx.setdefault('rt_log', []).append({'source': src, 'code': code, 'observed': obs.strftime('%Y-%m-%d %H:%M'), 'asked_kst': asked.strftime('%Y-%m-%d %H:%M'), 'values': vals})
    return '실시간 조회. 자료원: %s. 조회한 시각 %s(한국 시각)\n%s 관측 시각 %s  %s\n이 값은 지금 자료원에서 받아 온 가장 최근 관측값이다.' % (src, asked.strftime('%Y-%m-%d %H:%M'), tag, obs.strftime('%Y-%m-%d %H:%M'), parts)


def a3(args, n, ctx):
    hs = _vars('A3', args, ctx['R'])
    if len(hs) != 1:
        raise Refuse('var는 하나만 넣는다')
    ag = _aggs(hs, args); head = ''
    if args.get('start_entity'):
        e, t = _entity_time('A3', args['start_entity'], ctx['R'])
        try:
            hours = int(args.get('hours'))
        except Exception:
            raise Refuse('start_entity를 쓰면 hours(시간 수)가 필요함')
        if not 1 <= hours <= 24 * 366:
            raise Refuse('hours는 1 이상이어야 함')
        s, e2 = t, t + timedelta(hours=hours); head = '[%s]의 시각 %s부터 %d시간\n' % (e['id'], t.strftime('%Y-%m-%d %H:%M'), hours)
        _in_range(hs, s, e2)
        return head + measure({'hms': hs[0]['id'], 'start': iso(s), 'end': iso(e2), 'every': 'all', 'agg': ag}, n)
    if not args.get('start'):
        raise Refuse('start와 end, 또는 start_entity와 hours가 필요함')
    s, e = _span(args); _in_range(hs, s, e)
    return measure({'hms': hs[0]['id'], 'start': args['start'], 'end': args.get('end') or args['start'], 'every': 'all', 'agg': ag}, n)


def a4(args, n, ctx):
    hs = _vars('A4', args, ctx['R'])
    if len(hs) != 1:
        raise Refuse('var는 하나만 넣는다')
    if args.get('every') not in ('day', 'month', 'year'):
        raise Refuse('every는 day, month, year 가운데 하나')
    hv, od = args.get('having') or {}, args.get('order') or {}
    ag = _aggs(hs, args, extra=(hv.get('agg') if isinstance(hv, dict) else None, od.get('agg') if isinstance(od, dict) else None))
    if not args.get('start'):
        raise Refuse('start와 end가 필요함')
    s, e = _span(args); _in_range(hs, s, e)
    a = {'hms': hs[0]['id'], 'start': args['start'], 'end': args.get('end') or args['start'], 'every': args['every'], 'agg': ag}
    for k in ('having', 'order', 'limit'):
        if args.get(k):
            a[k] = args[k]
    return measure(a, n)


def a5(args, n, ctx):
    return T.t_calc(args, n, ctx['known'])


def law():
    """문서 저장소(조문 단위)와 검색용 색인. 조회 키는 KG의 출처 개체 id와 조."""
    global _law
    if _law is None:
        src = {o for p, o in kg().out.get('ACT:A6', []) if p == 'searchesSource'}
        arts = [r for r in csv.DictReader(open(os.path.join(kgs.N, 'kgv4_law_articles.csv'), encoding='utf-8-sig')) if r['source_id'] in src]
        d3 = C.document('별표 3')
        if d3 and 'EVI:LAW:별표3' in src:
            arts.append({'source_id': 'EVI:LAW:별표3', 'doc_title': d3['doc_title'], 'article': '별표3', 'article_title': '댐의 홍수기 제한수위', 'text': re.sub(r'\s+', ' ', d3['text'])})
        for a in arts:
            a['grams'] = grams(a['article_title'] + ' ' + a['text'])
        df = {}
        for a in arts:
            for g in a['grams']:
                df[g] = df.get(g, 0) + 1
        _law = (arts, {g: math.log(1 + len(arts) / c) for g, c in df.items()})
    return _law


def grams(s):
    s = re.sub(r'[^0-9A-Za-z가-힣]', '', s)
    return {s[i:i + 2] for i in range(len(s) - 1)}


def a6(args, n, ctx):
    q = str(args.get('query') or '').strip()
    if len(grams(q)) < 1:
        raise Refuse('query가 필요함')
    arts, idf = law(); qg = grams(q)
    sc = sorted(((sum(idf.get(g, 0) for g in qg if g in a['grams']) / (1 + 0.15 * math.log(1 + len(a['text']))), a) for a in arts), key=lambda x: -x[0])
    top = [(s, a) for s, a in sc[:LAW_TOP] if s > 0]
    if not top:
        return '검색어 %r에 맞는 조문이 문서 저장소에 없음' % q
    o = ['검색어 "%s"에 가까운 조문 %d개 (문서 저장소의 조문 %d개 가운데. 글자 겹침으로 고른 것이며 질문에 맞는 조문인지는 읽고 판단한다)' % (q, len(top), len(arts))]
    for s, a in top:
        tag = '[LAW:%s:%s]' % (a['source_id'].split(':')[-1], a['article'])
        o.append('%s %s %s\n%s%s' % (tag, a['doc_title'], a['article'], a['text'][:LAW_CAP], '' if len(a['text']) <= LAW_CAP else ' (뒤 생략)'))
    return '\n'.join(o)


def auto_actions(R):
    """과정 1의 의도에 따라 코드가 실행할 행위. KG에서 행위의 servesIntent가 의도 목록에 있는 것을 고른다(지금은 A2: 현재 상태 → 실시간 값)."""
    its = R.get('intent') or []
    return [a['id'].split(':')[1] for a in actions() if a['props'].get('servesIntent') in its and a['props']['available'] == 'true' and dam_id(R)]


def all_vars(R):
    return sorted(h['props']['variableType'] for _, _, h in kg().neighbors(dam_id(R), 'hasHydrometeorologicalState'))


RUN = {'A1': a1, 'A2': a2, 'A3': a3, 'A4': a4, 'A5': a5, 'A6': a6}


def run(aid, args, n, ctx):
    """행위 하나를 KG와 대조한 뒤 실행한다. ctx: {'R': 과정 3의 조회 결과, 'known': 근거에 있는 숫자}. 반환: (성공 여부, 글)"""
    a = kg().ent.get('ACT:%s' % aid)
    if not a or a['class'] != 'Action':
        return False, '호출 거부: 지식그래프에 없는 행위 %r. 있는 행위: %s' % (aid, ', '.join(x['id'].split(':')[1] for x in actions()))
    if a['props']['available'] != 'true':
        return False, '호출 거부: %s %s는 지금 쓸 수 없음(%s)' % (aid, a['props']['actionName'], a['props']['precondition'])
    if not isinstance(args, dict):
        return False, '호출 거부: args는 JSON 객체여야 함'
    if a['props']['needsDam'] == 'true' and not dam_id(ctx['R']):
        return False, '호출 거부: 댐이 정해지지 않아 %s를 쓸 수 없음' % aid
    try:
        return True, RUN[aid](args, n, ctx)
    except Refuse as e:
        return False, '호출 거부: %s' % e
    except T.ToolError as e:
        return False, '호출 거부: %s' % e
