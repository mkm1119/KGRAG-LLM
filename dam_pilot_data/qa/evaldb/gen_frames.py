#!/usr/bin/env python3
"""판정에 올릴 틀을 고른다. gen_templates.py가 온톨로지에서 뽑은 틀(templates_<판>.csv) 가운데 형식 조건을 지키는 것만 남기고, 값이 없는 모양으로 적는다.

형식 조건(판단이 아니라 맞고 틀림이 분명한 것만)
 1. 범위: 틀에 댐이 값으로 들어 있어야 한다(연구의 범위가 특정한 댐에 대한 질의다).
 2. 값으로 줄 수 있는 개체는 댐뿐이다. 다른 개념(방류 승인, 운영행위, 운영기준, 측정 변수, 근거 출처)은 이름이 없어서 질문에 적어 줄 수 없고, 속성 값으로 가리켜야 한다.
 3. 군더더기가 없어야 한다(Su 외 2016의 non-redundancy): 더 짧은 틀과 같은 것, 묻는 값을 조건으로 이미 준 것, 조건이 아무것도 가르지 못하는 것, 답이 조건의 이름에 들어 있는 것.
그 밖의 것(물을 만한가)은 여기서 거르지 않고 판정 단계에 맡긴다.
출력: frames_<판>.csv (번호, 관계 수, 함수, 틀의 모양, 기계가 만든 문장, 원래 번호)
사용: python3 gen_frames.py [kgv5]      (먼저 python3 gen_templates.py 3 kgv5)
"""
import ast, collections, csv, os, re, sys

H = os.path.dirname(os.path.abspath(__file__)); N = os.path.join(H, '..', '..', '03_normalized')
KG = next((a for a in sys.argv[1:] if a.startswith('kgv')), 'kgv5')
KO = {r['name']: r['label_ko'] for r in csv.DictReader(open(os.path.join(N, 'kgv4_schema_notes.csv'), encoding='utf-8-sig'))}
REL = {'concernsDam': '대상 댐', 'performedOnDam': '수행 대상 댐', 'appliesToDam': '적용 댐', 'hasHydrometeorologicalState': '측정 변수를 가짐', 'authorizes': '허가함', 'supportedBy': '근거'}
SU = {'답이 조건의 이름에 들어 있음', '조건이 아무것도 가르지 못함', '더 짧은 틀과 같음', '묻는 값을 조건으로 이미 줌'}
# 관계를 따라 붙는 꾸밈말. (간선 종류, 관계) → 자식의 말 c를 받아 부모를 꾸미는 말
CLAUSE = {('o', 'concernsDam'): '{c}에 대한', ('o', 'performedOnDam'): '{c}에서 있었던', ('o', 'appliesToDam'): '{c}에 적용되는', ('i', 'hasHydrometeorologicalState'): '{c}의',
          ('o', 'hasHydrometeorologicalState'): '{c}{를} 가진', ('o', 'authorizes'): '{c}{를} 허가한', ('i', 'authorizes'): '{c}{로} 허가된', ('o', 'supportedBy'): '{c}{를} 근거로 하는',
          ('i', 'supportedBy'): '{c}의 근거인', ('i', 'concernsDam'): '{c}의 대상인', ('i', 'performedOnDam'): '{c}{가} 있었던', ('i', 'appliesToDam'): '{c}{가} 적용되는'}
TIME = {'date', 'datetime'}


def jong(w):
    ch = w.rstrip(']')[-1] if w.rstrip(']') else ' '
    return (ord(ch) - 0xAC00) % 28 if '가' <= ch <= '힣' else 0


def J(w, a, b):                                                         # 받침이 있으면 a, 없으면 b
    return w + (a if jong(w) else b)


def clause(kind, c):
    t = CLAUSE[kind]
    return t.format(c=c, 를='을' if jong(c) else '를', 가='이' if jong(c) else '가', 로='으로' if jong(c) and (ord(c.rstrip(']')[-1]) - 0xAC00) % 28 != 8 else '로')


def notation(t, fn, target, path=(), root=True):
    """화살표로 적은 틀의 모양. 값이 들어갈 자리는 [ ]."""
    typ, kids = t
    name = '값' if typ.startswith('LIT') else KO[typ]
    if not kids:
        return name + '[ ]' if not root else '?' + name
    parts = []
    for i, (e, c) in enumerate(kids):
        p = path + (i,)
        if e[0] == 'p':
            f = fn if p == target else ''
            parts.append('%s%s' % (KO[e[1]], {'': ' = [ ]', '가장 큰': '이 가장 큰 것', '가장 작은': '이 가장 작은 것', '이상': ' ≥ [ ]', '이하': ' ≤ [ ]'}[f]))
        elif e[0] == 'q':
            parts.append('%s의 주인: %s' % (KO[e[1]], notation(c, fn, target, p, False)))
        else:
            parts.append('%s%s%s %s' % ('─' if e[0] == 'o' else '←', REL[e[1]], '→' if e[0] == 'o' else '─', notation(c, fn, target, p, False)))
    return ('?' if root else '') + name + ' { ' + ' ; '.join(parts) + ' }'


def phrase(t, fn, target, path=()):
    """노드를 가리키는 말. 자식들이 꾸밈말이 된다."""
    typ, kids = t
    if not kids:
        return '[댐]' if typ == 'Dam' else '[' + KO.get(typ, '값') + ']'
    mods = []
    for i, (e, c) in enumerate(kids):
        p = path + (i,)
        if e[0] == 'p':
            lab = KO[e[1]]; f = fn if p == target else ''; late = c[0][4:] in TIME
            mods.append({'': '%s [%s]인' % (J(lab, '이', '가'), lab), '가장 큰': '%s 가장 %s' % (J(lab, '이', '가'), '늦은' if late else '큰'), '가장 작은': '%s 가장 %s' % (J(lab, '이', '가'), '이른' if late else '작은'),
                         '이상': '%s [%s] %s인' % (J(lab, '이', '가'), lab, '이후' if late else '이상'), '이하': '%s [%s] %s인' % (J(lab, '이', '가'), lab, '이전' if late else '이하')}[f])
        else:
            mods.append(clause((e[0], e[1]), phrase(c, fn, target, p)))
    return ', '.join(mods) + ' ' + KO[typ]


def sentence(t, fn, target):
    if t[0].startswith('LIT'):                                           # 값을 묻는 틀: 값의 주인을 먼저 말한다
        (e, owner), = t[1]; x = '%s의 %s' % (phrase(owner, fn, target, (0,)), KO[e[1]])
        late = t[0][4:] in TIME
        x = {'최댓값': '%s 가운데 가장 %s 값' % (x, '늦은' if late else '큰'), '최솟값': '%s 가운데 가장 %s 값' % (x, '이른' if late else '작은')}.get(fn, x)
    else:
        x = phrase(t, fn, target)
    return (J(x, '은', '는') + '?') if fn != '세기' else x + '의 수는?'


def leaves(t, path=()):
    for i, (e, c) in enumerate(t[1]):
        if e[0] == 'p':
            yield path + (i,)
        else:
            yield from leaves(c, path + (i,))


def main():
    rows = list(csv.DictReader(open(os.path.join(H, 'templates_%s.csv' % KG), encoding='utf-8-sig'))); col = list(rows[0].keys())[3]
    ENT = [KO[c] + '[' for c in ('Criterion', 'Approval', 'Operation', 'EvidenceSource', 'HydrometeorologicalState')]
    out, why = [], collections.Counter()
    for r in rows:
        txt = r[col]
        if '댐[' not in txt:
            why['1. 댐이 없음'] += 1; continue
        if any(e in txt for e in ENT):
            why['2. 이름 없는 개체를 값으로 줌'] += 1; continue
        if {x.strip() for x in r['자동 점검'].split(';')} & SU:
            why['3. 군더더기'] += 1; continue
        t = ast.literal_eval(r['틀의 구조']); fn = r['함수']; target = None
        if fn in ('가장 큰', '가장 작은', '이상', '이하'):                       # 함수가 붙은 조건을 찾는다: 글에서 n번째 '= 값[' ↔ n번째 속성 조건
            marks = re.findall(r'= 값\[([^\]]*)\]', txt); ls = list(leaves(t))
            target = next(p for p, m in zip(ls, marks) if m.startswith(fn))
        out.append({'번호': 'F%03d' % (len(out) + 1), '관계 수': r['관계 수'], '함수': fn, '틀의 모양': notation(t, fn, target), '기계가 만든 문장': sentence(t, fn, target), '원래 번호': r['번호']})
    with open(os.path.join(H, 'frames_%s.csv' % KG), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
    print('뽑힌 틀 %d개 → 판정에 올릴 틀 %d개' % (len(rows), len(out)))
    for k, v in sorted(why.items()):
        print('  걸러진 것 %s: %d' % (k, v))
    print('  관계 수별', dict(collections.Counter(o['관계 수'] for o in out)), '| 함수별', dict(collections.Counter(o['함수'] for o in out)))


if __name__ == '__main__':
    main()
