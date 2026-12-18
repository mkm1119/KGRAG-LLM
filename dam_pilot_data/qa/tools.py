#!/usr/bin/env python3
"""도구. tooluse.py(기존 구조 + 도구 호출)는 measure와 calc만 쓰고, freepath.py(참고용)는 전부 쓴다. LLM은 호출 요청(JSON)만 내고, 실행과 검증은 여기서 한다. stdlib만 사용.
원칙
 1) 자료로 가는 길은 KG 하나다. 측정자료는 KG의 HydrometeorologicalState 개체 id(그 안의 stationCode가 조회 키)로만 부를 수 있다.
 2) 호출은 실행 전에 온톨로지와 대조한다. 온톨로지에 없는 클래스·속성·관계·개체로는 실행하지 않고 이유를 돌려준다.
 3) 계산(묶기, 최대·최소·평균·합·범위, 조건, 세기, 사칙연산)은 코드가 한다. LLM은 결과를 받아 옮기기만 한다.
 4) 결과가 크면 잘라서 넘기지 않고, 묶어서 계산하거나 기간을 좁히라고 돌려준다.
 5) 결과의 모든 항목에 출처 번호를 붙인다. 측정 원값 [MEA:관측소코드:시각], KG 개체는 자기 id, 코드가 계산한 값은 [CALC:호출번호(:묶음)].
"""
import ast, operator, re
from datetime import timedelta

import common as C
import kg as kgs

M = C.M
RAW_CAP = 120          # 원값 행을 그대로 넘기는 상한. 넘으면 묶어서 계산하게 한다
GROUP_SHOW = 40        # 묶음 결과를 그대로 보여 주는 상한. 개수는 항상 전체를 센다
DOC_CAP = 3000
AGGS = ('min', 'max', 'mean', 'sum', 'range', 'first', 'last', 'count')
EVERY = ('raw', 'day', 'month', 'year', 'all')
CONST = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 24, 60, 100, 1000, 3600, 86400}
_kg = None


def kg():
    global _kg
    if _kg is None:
        _kg = kgs.KG()
    return _kg


class ToolError(Exception):
    pass


def num(x):
    return ('%.4f' % x).rstrip('0').rstrip('.') if isinstance(x, float) else str(x)


mea_tag = C.mea_tag


def ent_line(e, props=True):
    p = ', '.join('%s=%s' % kv for kv in e['props'].items()) if props else ''
    return '[%s] %s (%s)%s' % (e['id'], e['label'], e['class'], ' ' + p if p else '')


# ---------------------------------------------------------------- KG 도구
def t_resolve(a, n):
    name = a.get('name')
    if not name:
        raise ToolError('name이 필요함')
    hit = kg().resolve(name)
    if not hit:
        dams = ', '.join(e['label'] for e in kg().ent.values() if e['class'] == 'Dam')
        raise ToolError('KG에 %r에 해당하는 개체가 없음. KG에 있는 댐: %s' % (name, dams))
    o = []
    for e in hit[:8]:
        o.append(ent_line(e))
        if e['class'] == 'Dam':
            st = C.store()
            for _, _, h in kg().neighbors(e['id'], 'hasHydrometeorologicalState'):
                lo, hi = st.range(h['props']['stationCode'])
                o.append('  측정 변수 [%s] %s, 단위 %s, 시간 자료 %s ~ %s' % (h['id'], h['props']['variableType'], M.UNITS[h['props']['variableType']],
                                                                 '자료원에 있는 과거' if lo.year <= 1980 else lo.strftime('%Y-%m-%d %H:%M'), hi.strftime('%Y-%m-%d %H:%M')))
            for _, _, c in kg().neighbors(e['id'], 'appliesToDam'):
                o.append('  운영기준 ' + ent_line(c))
            if not any(True for _ in kg().neighbors(e['id'], 'appliesToDam')):
                o.append('  운영기준: KG에 이 댐의 운영기준 개체가 없음')
    return '\n'.join(o)


def t_kg_find(a, n):
    try:
        hit, total = kg().find(a.get('class'), a.get('where') or (), a.get('related') or (), int(a.get('limit') or 50))
    except ValueError as e:
        raise ToolError(str(e))
    o = ['%s 개체 %d개(코드가 센 값 [CALC:%d])%s' % (a.get('class'), total, n, '' if total == len(hit) else ', 앞의 %d개만 표시' % len(hit))]
    for e in hit:
        o.append(ent_line(e))
        for rel in kg().last_expand:                    # 함께 보기로 한 관계의 이어진 개체
            ns = kg().neighbors(e['id'], rel)
            o += ['    %s %s %s' % (d, p, ent_line(x)) for d, p, x in ns[:5]] or ['    %s: 이어진 개체 없음' % rel]
    return '\n'.join(o)


def t_kg_neighbors(a, n):
    try:
        ns = kg().neighbors(a.get('id'), a.get('relation'))
    except ValueError as e:
        raise ToolError(str(e))
    if not ns:
        return '이어진 개체 없음'
    return '\n'.join('%s %s %s' % (d, p, ent_line(e)) for d, p, e in ns[:60])


def t_document(a, n):
    e = kg().ent.get(a.get('id'))
    if not e or e['class'] != 'EvidenceSource':
        raise ToolError('id는 KG의 EvidenceSource 개체 id여야 함(kg_neighbors로 supportedBy를 따라가면 얻는다)')
    d = C.document(e['props'].get('sourceLocator'))
    if not d:
        return '[%s] %s: 저장된 원문 없음(출처 정보만 있음: %s)' % (e['id'], e['props'].get('sourceTitle'), e['props'].get('sourceLocator'))
    txt = d['text']
    return '[%s] %s\n%s%s' % (e['id'], d['doc_title'], txt[:DOC_CAP], '' if len(txt) <= DOC_CAP else '\n(원문 %d자 가운데 앞의 %d자)' % (len(txt), DOC_CAP))


# ---------------------------------------------------------------- 측정자료 도구
def _period(a):
    if a.get('at_id'):
        e = kg().ent.get(a['at_id'])
        tp = next((p for p in (e or {}).get('props', {}) if kg().dtype.get((e['class'], p)) == 'datetime'), None) if e else None
        if not tp:
            raise ToolError('at_id는 시각 속성(datetime)이 있는 KG 개체의 id여야 함(예: 운영행위 id)')
        a = dict(a, at=e['props'][tp])
    if not a.get('start') and not a.get('at'):
        raise ToolError('start와 end, 또는 at, 또는 at_id가 필요함')
    try:
        s, e = C.period({'at': a['at']} if a.get('at') else {'start': a['start'], 'end': a.get('end') or a['start']})
    except Exception as x:
        raise ToolError('시점 형식 오류: %s' % x)
    return s, e


def _gkey(t, every):
    return {'day': t.strftime('%Y-%m-%d'), 'month': t.strftime('%Y-%m'), 'year': t.strftime('%Y'), 'all': '전체'}[every]


def t_measure(a, n, st=None):
    ids = a.get('hms'); ids = [ids] if isinstance(ids, str) else (ids or [])
    if not ids:
        raise ToolError('hms가 필요함. resolve로 댐을 찾으면 나오는 측정 변수 id(예: HMS:1003110:수위)를 넣는다')
    hs = []
    for i in ids:
        e = kg().ent.get(i)
        if not e or e['class'] != 'HydrometeorologicalState':
            raise ToolError('%r는 KG의 측정 변수(HydrometeorologicalState) id가 아님. resolve로 댐을 찾아 나온 id를 그대로 쓴다' % (i,))
        hs.append(e)
    codes = {h['props']['stationCode'] for h in hs}
    if len(codes) != 1:
        raise ToolError('한 번의 호출에는 한 댐의 변수만 넣는다')
    code = codes.pop(); vs = [h['props']['variableType'] for h in hs]
    s, e = _period(a)
    every = a.get('every') or ('all' if a.get('agg') else 'raw')
    if a.get('at_id'):
        head0 = '[%s]의 시각 %s 기준. ' % (a['at_id'], s.strftime('%Y-%m-%d %H:%M'))
    else:
        head0 = ''
    if every not in EVERY:
        raise ToolError('every는 %s 가운데 하나' % ', '.join(EVERY))
    st = st or C.store(); lo, hi = st.range(code)      # st: 측정자료를 읽는 곳. 기본은 저장소, 행위 KG 구조는 API까지 읽는 것을 넘긴다
    head = head0 + '%s, 기간 %s ~ %s (끝 시각 제외), 자료 범위 %s ~ %s' % (', '.join(vs), s.strftime('%Y-%m-%d %H:%M'), e.strftime('%Y-%m-%d %H:%M'),
                                                         '자료원에 있는 과거' if lo.year <= 1980 else lo.strftime('%Y-%m-%d %H:%M'), hi.strftime('%Y-%m-%d %H:%M'))
    if (a.get('at') or a.get('at_id')) and C.parse_t(a['at'] if a.get('at') else kg().ent[a['at_id']]['props'][next(p for p in kg().ent[a['at_id']]['props'] if kg().dtype.get((kg().ent[a['at_id']]['class'], p)) == 'datetime')])[2] == 'time':
        rows = st.at(code, s)                           # 한 시각: 정각이면 그 행, 아니면 앞뒤 정시 두 행
    else:
        rows = st.span(code, max(s, lo), min(e, hi + timedelta(hours=1))) if s <= hi and e > lo else []
    if not rows:
        return head + '\n해당 기간의 측정값 없음(자료가 없는 기간이거나 결측)'
    fl = lambda v: float(v) if v not in ('', None) else None
    if every == 'raw':
        if len(rows) > RAW_CAP:
            raise ToolError('원값이 %d행이라 그대로 넘기지 않음(상한 %d행). every를 day·month·year·all로 주고 agg로 계산하거나 기간을 좁힌다' % (len(rows), RAW_CAP))
        o = [head, '시간별 원값 %d행:' % len(rows)]
        for t, v in rows:
            o.append('%s %s  %s' % (mea_tag(code, t), t.strftime('%Y-%m-%d %H:%M'),
                                    ', '.join('%s %s %s' % (x, v[x] if v[x] != '' else '없음', M.UNITS[x]) for x in vs)))
        return '\n'.join(o)
    aggs = a.get('agg') or []
    aggs = [aggs] if isinstance(aggs, str) else aggs
    if not aggs or any(g not in AGGS for g in aggs):
        raise ToolError('agg는 %s 가운데서 고른 목록' % ', '.join(AGGS))
    hv = a.get('having')
    if hv:
        hv = dict(hv); hv.setdefault('var', vs[0])
        if hv.get('var') not in vs or hv.get('agg') not in AGGS or hv.get('op') not in ('>=', '>', '<=', '<', '=', '!=') or not isinstance(hv.get('value'), (int, float)):
            raise ToolError('having 형식: {"var": 변수 이름, "agg": 계산 이름, "op": ">=", "value": 숫자}')
        if hv['agg'] not in aggs:
            aggs = aggs + [hv['agg']]
    groups = {}
    for t, v in rows:
        groups.setdefault(_gkey(t, every), []).append((t, v))
    res = []
    for k, rs in groups.items():
        g = {'key': k, 'n_rows': len(rs), 'v': {}}
        for x in vs:
            vals = [(fl(v[x]), t) for t, v in rs if fl(v[x]) is not None]
            d = {'n': len(vals)}
            if vals:
                mx, mn = max(vals, key=lambda p: p[0]), min(vals, key=lambda p: p[0])
                d.update(max=mx, min=mn, first=vals[0], last=vals[-1], range=round(mx[0] - mn[0], 4),
                         mean=round(sum(p[0] for p in vals) / len(vals), 4), sum=round(sum(p[0] for p in vals), 4), count=len(vals))
            g['v'][x] = d
        res.append(g)
    total_groups = len(res)
    if hv:
        f = {'>=': operator.ge, '>': operator.gt, '<=': operator.le, '<': operator.lt, '=': operator.eq, '!=': operator.ne}[hv['op']]

        def val(g):
            d = g['v'][hv['var']].get(hv['agg'])
            return d[0] if isinstance(d, tuple) else d
        res = [g for g in res if val(g) is not None and f(val(g), hv['value'])]
    od = a.get('order')
    if od:
        od = dict(od); od.setdefault('var', vs[0])
        if od.get('var') not in vs or od.get('agg') not in aggs:
            raise ToolError('order 형식: {"var": 변수 이름, "agg": agg에 넣은 계산 이름, "desc": true}')

        def oval(g):
            d = g['v'][od['var']].get(od['agg'])
            return (d[0] if isinstance(d, tuple) else d) if d is not None else float('-inf')
        res.sort(key=oval, reverse=bool(od.get('desc', True)))
    unit = {'day': '날', 'month': '달', 'year': '해', 'all': '기간'}[every]
    o = [head, '%s 단위로 묶음. 자료가 있는 %s %d개' % (unit, unit, total_groups)]
    if hv:
        o.append('조건(%s의 %s %s %s)에 맞는 %s: %d개 (코드가 센 값 [CALC:%d])' % (hv['var'], hv['agg'], hv['op'], num(float(hv['value'])), unit, len(res), n))
    show = res[:int(a.get('limit') or GROUP_SHOW)][:GROUP_SHOW]
    if len(show) < len(res):
        o.append('아래는 %d개 가운데 앞의 %d개. 나머지를 보려면 기간을 나누거나 order와 limit를 준다' % (len(res), len(show)))
    for g in show:
        parts = []
        for x in vs:
            d = g['v'][x]
            if not d.get('n'):
                parts.append('%s 값 없음' % x); continue
            for ag in aggs:
                w = d[ag]
                if isinstance(w, tuple):
                    parts.append('%s %s %s %s (%s %s)' % (x, ag, num(w[0]), M.UNITS[x], w[1].strftime('%m-%d %H:%M') if every != 'day' else w[1].strftime('%H:%M'), mea_tag(code, w[1])))
                elif ag == 'range':
                    tf = '%m-%d %H:%M' if every != 'day' else '%H:%M'
                    parts.append('%s range %s %s (최고 %s %s %s, 최저 %s %s %s)' % (x, num(w), M.UNITS[x], num(d['max'][0]), d['max'][1].strftime(tf), mea_tag(code, d['max'][1]),
                                                                           num(d['min'][0]), d['min'][1].strftime(tf), mea_tag(code, d['min'][1])))
                elif ag == 'count':
                    parts.append('%s count %d' % (x, w))
                else:
                    parts.append('%s %s %s %s' % (x, ag, num(w), M.UNITS[x]))
        o.append('[CALC:%d:%s] %s  %s  (원값 %d행)' % (n, g['key'], g['key'], '; '.join(parts), g['n_rows']))
    if not show:
        o.append('(해당하는 %s 없음)' % unit)
    if any(ag in ('mean', 'sum', 'range', 'count') for ag in aggs):
        o.append('mean, sum, range, count는 코드가 원값에서 계산한 값이다. 하루는 그 날짜 00:00~23:00의 정시 행이다.')
    return '\n'.join(o)


# ---------------------------------------------------------------- 계산 도구
_BIN = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}


def _ev(node, used):
    if isinstance(node, ast.Expression):
        return _ev(node.body, used)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        used.append(float(node.value)); return float(node.value)
    if isinstance(node, ast.BinOp) and type(node.op) in _BIN:
        return _BIN[type(node.op)](_ev(node.left, used), _ev(node.right, used))
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        v = _ev(node.operand, used); return -v if isinstance(node.op, ast.USub) else v
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in ('abs', 'max', 'min', 'round') and not node.keywords:
        return {'abs': abs, 'max': max, 'min': min, 'round': round}[node.func.id](*[_ev(x, used) for x in node.args])
    raise ToolError('expr에는 숫자, + - * /, 괄호, abs·max·min·round만 쓸 수 있음. 크고 작음은 차이(예: 174.99 - 178.2)를 계산해 부호로 본다')


def t_calc(a, n, known=()):
    expr = str(a.get('expr') or '')
    if not expr:
        raise ToolError('expr이 필요함. 예: "140.13 - 136.32"')
    try:
        used = []; v = _ev(ast.parse(expr, mode='eval'), used)
    except ToolError:
        raise
    except ZeroDivisionError:
        raise ToolError('0으로 나눌 수 없음')
    except Exception:
        raise ToolError('expr을 읽을 수 없음: %r' % expr)
    bad = [u for u in used if u not in CONST and not any(abs(u - k) <= 1e-9 * max(1.0, abs(k)) for k in known)]
    if bad:
        raise ToolError('expr의 숫자 %s는 앞선 도구 결과나 질문에 없는 값임. 결과에 나온 값을 그대로 넣는다' % ', '.join(num(b) for b in bad))
    return '[CALC:%d] %s = %s (코드가 계산한 값%s)' % (n, expr, num(round(v, 4)), ', ' + str(a['unit']) if a.get('unit') else '')


def ground_terms(dams, items):
    """질문에서 뽑은 댐 이름과 항목 이름을 KG 용어집과 대조한다. 반환: (관찰 글, 같은 이름이 없는 용어 목록)"""
    o, miss = ['질문의 용어를 KG와 대조한 결과(코드가 대조):'], []
    for d in dams or []:
        st, c = kg().ground(d); c = [x for x in c if x[1] == 'Dam']
        if st == 'exact' and c:
            o.append('- 댐 "%s" → [%s] %s' % (d, c[0][2], c[0][0]))
        else:
            miss.append(d); o.append('- 댐 "%s" → KG에 없음. KG에 있는 댐: %s' % (d, ', '.join(e['label'] for e in kg().ent.values() if e['class'] == 'Dam')))
    for t in items or []:
        st, c = kg().ground(t)
        if st == 'exact':
            o.append('- 항목 "%s" → %s' % (t, '; '.join(sorted({'%s(%s)' % (x[2], x[1]) for x in c}))))
        else:
            miss.append(t); c = [x for x in c if x[1] != 'class']
            o.append('- 항목 "%s" → KG에 같은 이름의 항목이 없음.%s' % (t, ' 이름이 일부 겹치는 다른 항목: ' + ', '.join(sorted({x[2] for x in c})) if c else ''))
    return '\n'.join(o), miss


TOOLS = {'resolve': t_resolve, 'kg_find': t_kg_find, 'kg_neighbors': t_kg_neighbors, 'document': t_document, 'measure': t_measure, 'calc': t_calc}
NUM = re.compile(r'(?<![\w.])-?\d[\d,]*(?:\.\d+)?')
TAG = re.compile(r'\[((?:MEA|CALC|APR|OPR|CRI|EVI|DAM|HMS):[^\]\s]+|CALC:\d+)\]')


def numbers(text):
    """글에서 숫자를 뽑는다(쉼표 제거). 답변의 숫자가 도구 결과에 있는지 대조하는 데 쓴다."""
    o = set()
    for m in NUM.findall(text or ''):
        try:
            o.add(float(m.replace(',', '')))
        except ValueError:
            pass
    return o


def run(name, args, n, known=()):
    """도구 하나를 실행한다. 반환: (성공 여부, 관찰 글)"""
    if name not in TOOLS:
        return False, '없는 도구 %r. 쓸 수 있는 도구: %s' % (name, ', '.join(TOOLS))
    if not isinstance(args, dict):
        return False, 'args는 JSON 객체여야 함'
    try:
        return True, (t_calc(args, n, known) if name == 'calc' else TOOLS[name](args, n))
    except ToolError as e:
        return False, '호출 거부: %s' % e
