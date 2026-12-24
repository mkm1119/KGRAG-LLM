#!/usr/bin/env python3
"""평가 DB 1단계: 온톨로지에서 질의 틀을 규칙으로 만든다.
방법은 Su 외(2016, EMNLP) "On Generating Characteristic-rich Question Sets for QA Evaluation" 4절과 이를 쓴 GrailQA(Gu 외, WWW 2021)를 따른다.
  ① 온톨로지에서 한 노드를 '묻는 노드'로 고르고, 이웃한 관계·속성을 하나씩 붙여 가며 틀(그래프 질의)을 키운다.
  ② 묻는 노드가 아닌 끝 노드는 개체나 값으로 채운다(주제 개체). 가운데 노드는 채우지 않는다.
  ③ 함수는 틀마다 많아야 하나: 세기, 최상급(가장 큰·작은), 비교(이상·이하).
  ④ 지식그래프의 개체로 채워 실행하고, 답이 비지 않는 것만 남긴다. 서로 다른 노드에는 서로 다른 개체가 온다.
원 논문과 다른 점: 원 논문은 틀을 무작위로 뽑지만, 우리 온톨로지는 작아서 관계 수(MAXE)까지의 틀을 빠짐없이 만든다. 비교 함수는 이상·이하 둘만 둔다.
식별용 속성(SKIP)은 틀에 넣지 않는다. 시각별 측정값은 지식그래프 밖에 있어 이 단계에서는 다루지 않는다.
출력: templates.csv (틀, 채운 예, 실행한 답), templates_summary.csv
사용: python3 gen_templates.py [관계 수] [kgv4|kgv5]
사용: python3 qa/evaldb/gen_templates.py [관계 수의 상한, 기본 2]"""
import csv, os, random, sys, collections
H = os.path.dirname(os.path.abspath(__file__)); N = os.path.join(H, '..', '..', '03_normalized')
rd = lambda f: list(csv.DictReader(open(os.path.join(N, f), encoding='utf-8-sig')))
MAXE = int(next((a for a in sys.argv[1:] if a.isdigit()), 2))
KG = next((a for a in sys.argv[1:] if a.startswith('kgv')), 'kgv4')   # 읽을 지식그래프의 판. kgv5는 2026-12에 자료를 더해 다시 만든 것
TAG = '' if KG == 'kgv4' else '_' + KG                                 # kgv4가 아니면 출력 이름에 판을 붙인다(templates_kgv5.csv)
UNNAMED = {'Approval', 'Operation', 'EvidenceSource'}                # 사용자가 이름으로 부를 수 없는 개체의 클래스(예: '승인 3349'). 날짜나 댐으로 가리켜야 한다
SKIP = {'damName', 'stationCode', 'sourceLocator'}                      # 식별용 속성: 개체 자체를 가리키는 값이라 틀에 넣으면 같은 질문이 겹친다
ENT = {r['entity_id']: r for r in rd(KG + '_entities.csv')}; KO = {r['name']: r['label_ko'] for r in rd('kgv4_schema_notes.csv')}
PROP = collections.defaultdict(dict); DT = {}
for p in rd(KG + '_properties.csv'):
    PROP[p['entity_id']][p['property']] = p['value']; DT[(ENT[p['entity_id']]['class'], p['property'])] = p['datatype']
OUT = collections.defaultdict(list); INC = collections.defaultdict(list); OBJ = set()
for r in rd(KG + '_relations.csv'):
    OUT[(r['subject'], r['relation'])].append(r['object']); INC[(r['object'], r['relation'])].append(r['subject'])
    OBJ.add((ENT[r['subject']]['class'], r['relation'], ENT[r['object']]['class']))
BYCLS = collections.defaultdict(list)
for e, r in ENT.items():
    BYCLS[r['class']].append(e)
ORD = lambda dt: dt in ('date', 'datetime', 'decimal')                  # 크기를 견줄 수 있는 값

# ------------------------------------------------------------------ ① 틀 키우기. 틀 = (노드 종류, ((간선, 자식 틀), ...))  간선 = ('p', 속성) | ('o', 관계) | ('i', 관계)
def canon(t):
    return (t[0], tuple(sorted(((e, canon(c)) for e, c in t[1]), key=repr)))


def grow(t):
    """틀 t에 간선 하나를 붙인 틀들."""
    typ, kids = t
    if not typ.startswith('LIT'):
        have = {(e, c[0]) for e, c in kids}
        for (c, p), dt in DT.items():
            if c == typ and p not in SKIP and (('p', p), 'LIT:' + dt) not in have:
                yield (typ, kids + ((('p', p), ('LIT:' + dt, ())),))
        for s, r, o in OBJ:
            if s == typ and (('o', r), o) not in have:
                yield (typ, kids + ((('o', r), (o, ())),))
            if o == typ and (('i', r), s) not in have:
                yield (typ, kids + ((('i', r), (s, ())),))
    for i, (e, c) in enumerate(kids):
        for c2 in grow(c):
            yield (typ, kids[:i] + ((e, c2),) + kids[i + 1:])


seeds = [(c, ()) for c in BYCLS] + [('LIT:' + dt, ((('q', p), (c, ())),)) for (c, p), dt in DT.items() if p not in SKIP]   # 묻는 노드가 값이면 그 값의 주인 클래스에 매달린다
level = {canon(s) for s in seeds}; trees = set(); nedge = lambda t: sum(1 + nedge(c) for _, c in t[1])
for _ in range(MAXE + 1):
    trees |= {t for t in level if 1 <= nedge(t) <= MAXE}
    level = {canon(g) for t in level for g in grow(t) if nedge(g) <= MAXE}

# ------------------------------------------------------------------ ④ 지식그래프에서 맞는 묶음 찾기
def flat(t, path=()):
    yield path, t[0]
    for i, (e, c) in enumerate(t[1]):
        yield from flat(c, path + (i,))


def match(t):
    """틀의 모든 노드에 개체나 값을 대응시킨 묶음들 {노드 위치: 값}."""
    def ext(node, path, val, b):
        b = dict(b); b[path] = val; out = [b]
        for i, (e, c) in enumerate(node[1]):
            nxt = []
            for bb in out:
                if e[0] in ('p', 'q') and e[0] == 'p':
                    v = PROP[val].get(e[1])
                    cands = [v] if v is not None else []
                elif e[0] == 'q':
                    cands = [x for x in BYCLS[c[0]] if PROP[x].get(e[1]) == val]
                else:
                    cands = [x for x in (OUT if e[0] == 'o' else INC)[(val, e[1])] if ENT[x]['class'] == c[0]]
                for x in cands:
                    if not c[0].startswith('LIT') and x in bb.values():
                        continue                                        # 서로 다른 노드에는 서로 다른 개체
                    nxt += ext(c, path + (i,), x, bb)
            out = nxt
        return out
    roots = BYCLS[t[0]] if not t[0].startswith('LIT') else sorted({PROP[x][t[1][0][0][1]] for x in BYCLS[t[1][0][1][0]] if t[1][0][0][1] in PROP[x]})
    return [b for r in roots for b in ext(t, (), r, {})]


key = lambda v, dt: float(v) if dt == 'LIT:decimal' else v
lab = lambda v: ENT[v]['label'] if v in ENT else str(v)
kname = lambda typ: KO.get(typ, typ) if not typ.startswith('LIT') else '값'
rng = random.Random(20261224); rows = []
for t in sorted(trees, key=repr):
    M = match(t)
    if not M:
        continue
    nodes = dict(flat(t)); leaves = [p for p, typ in nodes.items() if p and not any(q[:len(p)] == p and len(q) > len(p) for q in nodes)]
    funcs = [('없음', None)] + ([('세기', None)] if True else [])
    funcs += [(f, p) for p in leaves if ORD(nodes[p][4:]) for f in ('가장 큰', '가장 작은', '이상', '이하')]
    if t[0].startswith('LIT') and ORD(t[0][4:]):
        funcs += [('최댓값', None), ('최솟값', None)]
    m0 = rng.choice(M)
    groups = collections.defaultdict(set)                             # 끝 노드를 채우는 경우마다 답의 개수
    for m in M:
        groups[tuple(m[p] for p in leaves)].add(m[()])
    maxans = max(len(v) for v in groups.values())
    # ---- 구조만 보고 정해지는 점검(함수와 무관). 채울 수 있는 모든 경우를 다 보고 판단한다
    sflags = []
    def inside(a, b):                                                   # 답 a가 조건 b의 이름 안에 들어 있는가
        return lab(a).replace('_', ' ') in lab(b).replace('_', ' ') or str(a) in lab(b)
    if all(all(any(inside(a, v) for v in g if v in ENT) for a in roots) for g, roots in groups.items()):
        sflags.append('답이 조건의 이름에 들어 있음')
    if not t[0].startswith('LIT') and all(len(roots) == len(BYCLS[t[0]]) for roots in groups.values()):
        sflags.append('조건이 아무것도 가르지 못함')
    for q, typ in nodes.items():                                        # 가운데 노드가 조건만으로 늘 하나로 정해지고 이름으로 부를 수 있으면, 그 개체를 바로 준 더 짧은 틀과 같다
        if q and q not in leaves and not typ.startswith('LIT') and typ not in UNNAMED:
            sub = [p for p in leaves if p[:len(q)] == q]; gg = collections.defaultdict(set)
            for m in M:
                gg[tuple(m[p] for p in sub)].add(m[q])
            if max(len(v) for v in gg.values()) == 1:
                sflags.append('더 짧은 틀과 같음'); break
    for f, fp in funcs:
        fixed = [p for p in leaves if not (p == fp and f in ('가장 큰', '가장 작은'))]
        ok = [m for m in M if all((m[p] == m0[p]) if not (p == fp and f in ('이상', '이하')) else ((key(m[p], nodes[p]) >= key(m0[p], nodes[p])) if f == '이상' else (key(m[p], nodes[p]) <= key(m0[p], nodes[p]))) for p in fixed)]
        if f in ('가장 큰', '가장 작은'):
            best = (max if f == '가장 큰' else min)(key(m[fp], nodes[fp]) for m in ok); ok = [m for m in ok if key(m[fp], nodes[fp]) == best]
        ans = sorted({m[()] for m in ok}, key=str)
        if f == '세기':
            answer = '%d개' % len(ans)
        elif f in ('최댓값', '최솟값'):
            answer = str((max if f == '최댓값' else min)(ans, key=lambda v: key(v, t[0])))
        else:
            answer = '; '.join(lab(a) for a in ans[:5]) + (' … 모두 %d개' % len(ans) if len(ans) > 5 else '')
        def show(node, path):                                           # 틀을 글로: ?는 묻는 노드, [ ]는 채운 값
            typ = node[0]; me = ('?' if path == () else '') + kname(typ)
            if path in leaves:
                me += ('[%s]' % f if path == fp and f in ('가장 큰', '가장 작은') else '[%s%s]' % ((f + ' ') if path == fp else '', lab(m0[path])[:40]))
            parts = []
            for i, (e, c) in enumerate(node[1]):
                arrow = {'p': ' .%s = ' % KO.get(e[1], e[1]), 'q': ' ← %s의 주인: ' % KO.get(e[1], e[1]), 'o': ' -%s→ ' % e[1], 'i': ' ←%s- ' % e[1]}[e[0]]
                parts.append(arrow + show(c, path + (i,)))
            return me + (' {' + ' ;'.join(parts) + ' }' if parts else '')
        flags = list(sflags)                                             # 자동 점검: 연구자가 거를 때 참고할 표시(지우지는 않음)
        if any(nodes[p] in UNNAMED for p in fixed):
            flags.append('이름 없는 개체로 채움')
        if any(nodes[p] == 'LIT:string' and len(str(m0[p])) > 30 for p in fixed):
            flags.append('긴 글로 채움')
        if t[0].startswith('LIT') and any(e == ('p', t[1][0][0][1]) for e, c in t[1][0][1][1]):
            flags.append('묻는 값을 조건으로 이미 줌')              # Su 외 5.1절의 군더더기(redundancy)에 해당
        if f in ('세기', '최댓값', '최솟값') and maxans == 1:
            flags.append('답이 늘 하나')
        rows.append([nedge(t), f, show(t, ()), answer, len(ans), len(groups), maxans, '; '.join(flags), repr(t)])
rows.sort(key=lambda r: (r[0], r[2], r[1]))
clean = collections.Counter(r[0] for r in rows if not r[7]); flagged = collections.Counter(fl for r in rows for fl in r[7].split('; ') if fl)
with open(os.path.join(H, 'templates%s.csv' % TAG), 'w', encoding='utf-8-sig', newline='') as fo:
    w = csv.writer(fo); w.writerow(['번호', '관계 수', '함수', '틀(?는 묻는 노드, [ ]는 채운 예)', '실행한 답', '답의 개수', '채울 수 있는 경우의 수', '답 개수의 최대', '자동 점검', '물을 만한가(연구자)', '표준 질문(연구자)', '틀의 구조'])
    for i, r in enumerate(rows, 1):
        w.writerow(['G%04d' % i] + r[:8] + ['', ''] + r[8:])
cnt = collections.Counter((r[0], r[1]) for r in rows); fs = ['없음', '세기', '가장 큰', '가장 작은', '이상', '이하', '최댓값', '최솟값']
with open(os.path.join(H, 'templates_summary%s.csv' % TAG), 'w', encoding='utf-8-sig', newline='') as fo:
    w = csv.writer(fo); w.writerow(['관계 수'] + fs + ['합계'])
    for k in range(1, MAXE + 1):
        w.writerow([k] + [cnt[(k, f)] for f in fs] + [sum(cnt[(k, f)] for f in fs)])
print('구조(함수 빼고)', len({r[8] for r in rows}), '| 틀(함수 포함)', len(rows), '| 자동 점검에 걸리지 않은 틀', dict(clean), '| 걸린 이유', dict(flagged))
for k in range(1, MAXE + 1):
    print('관계 %d개:' % k, {f: cnt[(k, f)] for f in fs if cnt[(k, f)]}, '합', sum(cnt[(k, f)] for f in fs))
