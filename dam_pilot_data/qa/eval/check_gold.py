#!/usr/bin/env python3
"""평가 자료의 자체 점검. make_eval.py의 정답을 다른 계산 경로로 다시 구해 맞춰 보고, 답이 하나로 정해지지 않는 질문을 찾는다.
 1) 다시 계산: 측정자료 정답을 질의응답 쪽 도구(qa/tools.py의 measure)로 다시 구해 수치가 같은지 본다. 두 코드는 따로 쓴 것이다.
 2) 동률: 최댓값·최솟값이 여러 시각에 나오는지, 가장 큰(작은) 묶음이 둘 이상인지 본다.
 3) 경계: 세는 질문에서 기준값과 거의 같은 묶음이 있는지 본다(반올림에 따라 답이 달라질 수 있음).
 4) 자료: 기간 안에 빈 값이 있는지 본다.
사용: python3 qa/eval/check_gold.py
"""
import json, os, re, sys
from datetime import timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
import make_eval as G
import tools as T

items = json.load(open(os.path.join(HERE, 'gold.json'), encoding='utf-8'))
hms = lambda dam, var: 'HMS:%s:%s' % (G.CODE[dam], var)
NUM = re.compile(r'-?\d+(?:\.\d+)?')
issues = []; checked = 0


def note(x, kind, msg):
    issues.append('%s [%s] %s | %s' % (x['id'], kind, x['question'][:40], msg))


def tool_groups(dam, var, a, b, every, fn):
    """tools.measure로 묶음별 값을 다시 구한다. 반환: {묶음: 값}"""
    s, e = G.span(a, b); out = {}
    cur = s
    while cur < e:                                   # 표시 상한(40묶음)을 넘지 않게 나눠 부른다
        nxt = min(e, cur + {'day': timedelta(days=30), 'month': timedelta(days=366), 'year': timedelta(days=366 * 30), 'all': e - cur}[every])
        if every == 'day':
            nxt = min(e, cur + timedelta(days=30))
        txt = T.t_measure({'hms': hms(dam, var), 'start': cur.strftime('%Y-%m-%dT%H:%M'), 'end': nxt.strftime('%Y-%m-%dT%H:%M'), 'every': every, 'agg': [fn]}, 1)
        for ln in txt.splitlines():
            m = re.match(r'\[CALC:1:([^\]]+)\] \S+  %s %s (-?[\d.]+)' % (re.escape(var), fn), ln)
            if m:
                out[m.group(1)] = out.get(m.group(1), 0) + float(m.group(2)) if fn == 'sum' and m.group(1) in out else float(m.group(2))
        cur = nxt
    return out


for x in items:
    sp = x['spec']; k = sp[0]
    if k in ('agg', 'aggdiff'):
        dam = sp[1]; vars_ = [sp[2]] if k == 'agg' else [sp[2], sp[3]]; a, b, fn = (sp[3], sp[4], sp[5]) if k == 'agg' else (sp[4], sp[5], sp[6])
        s, e = G.span(a, b); vals = []
        for v in vars_:
            xs = G.series(dam, v, s, e); n_all = int((e - s).total_seconds() // 3600)
            if len(xs) != n_all:
                note(x, '자료', '%s: 기간의 정시 %d개 가운데 값이 있는 것 %d개' % (v, n_all, len(xs)))
            txt = T.t_measure({'hms': hms(dam, v), 'start': s.strftime('%Y-%m-%dT%H:%M'), 'end': e.strftime('%Y-%m-%dT%H:%M'), 'every': 'all', 'agg': [fn]}, 1)
            m = re.search(r'%s %s (-?[\d.]+)' % (re.escape(v), fn), txt); tv = float(m.group(1)); gv = G.agg(xs, fn)[1]; vals.append(tv); checked += 1
            if abs(tv - gv) > 1e-3:
                note(x, '다시 계산', '%s %s: 정답 %s, 도구 %s' % (v, fn, gv, tv))
            if fn in ('max', 'min'):
                ties = [t for t, w in xs if w == gv]
                if len(ties) > 1:
                    note(x, '동률', '%s이 %d개 시각에 나옴: %s%s' % (G.FN[fn], len(ties), ', '.join(G.F(t) for t in ties[:4]), ' ...' if len(ties) > 4 else ''))
    elif k in ('count', 'best'):
        dam, var, a, b, every, fn = sp[1:7]; g = G.groups(dam, var, a, b, every, fn); tg = tool_groups(dam, var, a, b, every, fn); checked += 1
        if set(g) != set(tg) or any(abs(g[key] - tg[key]) > 1e-3 for key in g):
            bad = [key for key in g if key not in tg or abs(g[key] - tg[key]) > 1e-3]
            note(x, '다시 계산', '묶음 %d개 가운데 다른 것 %d개(%s)' % (len(g), len(bad), ', '.join(bad[:3])))
        if k == 'count':
            thr = sp[8]; near = [key for key, v in g.items() if abs(v - thr) < 0.05 and v != thr]
            if near:
                note(x, '경계', '기준값 %s에 가까운 묶음: %s' % (thr, ', '.join('%s=%s' % (key, g[key]) for key in near[:4])))
        else:
            vs = sorted(g.values(), reverse=(sp[7] == 'max'))
            if len(vs) > 1 and vs[0] == vs[1]:
                note(x, '동률', '가장 %s 묶음이 둘 이상' % ('큰' if sp[7] == 'max' else '작은'))
            elif len(vs) > 1 and abs(vs[0] - vs[1]) < 0.01:
                note(x, '경계', '1위와 2위의 차이가 %s' % round(abs(vs[0] - vs[1]), 4))
    elif k in ('at', 'diff'):
        dam = sp[1]
        for v, t in ([(v, sp[3]) for v in sp[2]] if k == 'at' else [(sp[2], sp[3]), (sp[2], sp[4])]):
            tt = G.T(t); txt = T.t_measure({'hms': hms(dam, v), 'at': tt.strftime('%Y-%m-%dT%H:%M')}, 1); checked += 1
            got = [float(m) for m in re.findall(r'%s (-?[\d.]+) ' % re.escape(v), txt)]
            ts = [tt] if tt.minute == 0 else [tt.replace(minute=0), tt.replace(minute=0) + timedelta(hours=1)]
            want = [G.val(dam, v, z) for z in ts]
            if got != want:
                note(x, '다시 계산', '%s %s: 정답 %s, 도구 %s' % (v, t, want, got))
    elif k == 'apr_state':
        dam = sp[1]
        for r in G.aprs(dam, seq=sp[2]):
            e = T.kg().ent.get('APR:%s' % r['순차번호']); checked += 1
            if not e:
                note(x, 'KG', '승인 %s가 KG에 없음' % r['순차번호'])
    elif k in ('apr_count', 'apr_list', 'apr_pick'):
        dam = sp[1]; rs = G.aprs(dam, sp[2], sp[3]); checked += 1
        kg_n = sum(1 for e in T.kg().ent.values() if e['class'] == 'Approval' and sp[2] <= e['props']['approvalTime'][:10] <= sp[3]
                   and any(n[2]['id'] == 'DAM:' + G.CODE[dam] for n in T.kg().neighbors(e['id'], 'concernsDam')))
        if kg_n != len(rs):
            note(x, '다시 계산', '승인 기록 %d건, KG %d건' % (len(rs), kg_n))
        if k == 'apr_pick' and sp[4] in ('first', 'last'):
            d = (rs[0] if sp[4] == 'first' else rs[-1])['승인년월일시분']; same = [r for r in rs if r['승인년월일시분'] == d]
            if len(same) > 1:
                note(x, '동률', '승인일 %s인 기록이 %d건' % (d, len(same)))

print('다른 경로로 다시 계산한 항목 %d개, 확인할 것 %d건' % (checked, len(issues)))
print('\n'.join(issues))
