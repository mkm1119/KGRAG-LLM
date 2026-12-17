#!/usr/bin/env python3
"""KG 저장소(메모리): kgv4_entities/properties/relations CSV를 읽어 개체, 속성, 관계를 올린다. stdlib만 사용.
Neo4j에 올린 것과 같은 CSV이며, 참고용 구조(freepath.py)가 KG를 읽는 유일한 통로다. 기존 구조(baseline.py)는 같은 CSV를 올린 Neo4j를 조회한다.
온톨로지(클래스, 속성, 관계의 목록)는 CSV에 실제로 있는 것에서 뽑는다. 여기에 없는 이름으로는 조회할 수 없다.
"""
import csv, os, re
from datetime import datetime

N = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '03_normalized')
OPS = ('=', '!=', '>=', '>', '<=', '<', 'contains')


def _rows(name):
    return list(csv.DictReader(open(os.path.join(N, name), encoding='utf-8-sig')))


class KG:
    def __init__(self, layers=('kgv4',)):
        """layers: 읽을 층의 파일 머리. 기본은 기존 KG만. 행위 층까지 읽으려면 ('kgv4', 'kgv4_action')."""
        self.ent, self.dtype, self.out, self.inn, self.rel_types = {}, {}, {}, {}, set()
        for L in layers:
            for r in _rows(L + '_entities.csv'):
                self.ent[r['entity_id']] = {'id': r['entity_id'], 'class': r['class'], 'label': r['label'], 'props': {}}
        for L in layers:
            for r in _rows(L + '_properties.csv'):
                e = self.ent[r['entity_id']]; e['props'][r['property']] = r['value']
                self.dtype[(e['class'], r['property'])] = r['datatype']
            for r in _rows(L + '_relations.csv'):
                s, p, o = r['subject'], r['relation'], r['object']
                self.out.setdefault(s, []).append((p, o)); self.inn.setdefault(o, []).append((p, s))
                self.rel_types.add((self.ent[s]['class'], p, self.ent[o]['class']))
        self.classes = sorted({e['class'] for e in self.ent.values()})
        self.props = {c: sorted(p for (k, p) in self.dtype if k == c) for c in self.classes}
        # 온톨로지 주석(한글 이름, 다른 이름, 설명). 질문과 무관하게 KG와 함께 관리한다
        self.notes = {}
        f = os.path.join(N, 'kgv4_schema_notes.csv')
        if os.path.exists(f):
            for r in csv.DictReader(open(f, encoding='utf-8-sig')):
                self.notes[(r['kind'], r['name'])] = {'label': r['label_ko'], 'aliases': [a for a in r['aliases'].split(';') if a], 'note': r['note']}
        # 값의 종류가 적은 글 속성은 실제 값을 나열한다(용어 대조에 쓴다)
        self.values = {}
        for (c, p), dt in self.dtype.items():
            if dt == 'string':
                vs = {e['props'][p] for e in self.ent.values() if e['class'] == c and p in e['props']}
                if len(vs) <= 10 and all(len(v) <= 20 for v in vs):
                    self.values[(c, p)] = sorted(vs)

    def vocab(self):
        """KG의 용어집: (용어, 종류, 대상). 댐 이름, 속성값(변수 종류, 기준 종류 등), 클래스의 한글 이름과 다른 이름."""
        v = []
        for e in self.ent.values():
            if e['class'] == 'Dam':
                v.append((e['label'], 'Dam', e['id']))
        for (c, p), vals in self.values.items():
            if c in ('Dam', 'EvidenceSource'):
                continue
            for x in vals:
                v.append((x, '%s.%s' % (c, p), x))
                for a in self.notes.get(('value', x), {}).get('aliases', []):
                    v.append((a, '%s.%s' % (c, p), x))
        for c in self.classes:
            n = self.notes.get(('class', c))
            if n:
                for a in [n['label']] + n['aliases']:
                    v.append((a, 'class', c))
        return v

    def ground(self, term):
        """질문의 용어를 KG 용어집과 대조한다. 반환: (상태, 후보 목록). 상태: exact(같은 이름이 있음), similar(포함 관계만 있음), none."""
        q = re.sub(r'\s+', '', str(term)); V = self.vocab()
        ex = [x for x in V if re.sub(r'\s+', '', x[0]) == q or (x[1] == 'Dam' and q + '댐' == x[0])]
        if ex:
            return 'exact', ex
        toks = [t for t in re.split(r'\s+', str(term).strip()) if t]
        if len(toks) > 1:
            tx = [x for x in V if any(re.sub(r'\s+', '', x[0]) == t for t in toks)]
            if tx:
                return 'exact', tx
        sim = [x for x in V if q and (q in re.sub(r'\s+', '', x[0]) or re.sub(r'\s+', '', x[0]) in q)]
        return ('similar', sim) if sim else ('none', [])

    # ---- 온톨로지 설명(LLM에 보여 주는 지도)
    def schema_text(self):
        o = ['클래스와 속성:']
        for c in self.classes:
            n = sum(1 for e in self.ent.values() if e['class'] == c); nt = self.notes.get(('class', c), {})
            o.append('- %s%s (%d개)%s' % (c, ' = ' + nt['label'] if nt.get('label') else '', n, ': ' + nt['note'] if nt.get('note') else ''))
            for p in self.props[c]:
                pn = self.notes.get(('property', p), {})
                vals = ' 있는 값: ' + ', '.join(self.values[(c, p)]) + '.' if (c, p) in self.values and c not in ('Dam', 'EvidenceSource') else ''
                o.append('    %s (%s)%s%s%s' % (p, self.dtype[(c, p)], ' ' + pn['label'] + '.' if pn.get('label') else '', ' ' + pn['note'] + '.' if pn.get('note') else '', vals))
        o.append('관계(주어 클래스 -관계-> 목적어 클래스):')
        for s, p, t in sorted(self.rel_types):
            o.append('- %s -%s-> %s' % (s, p, t))
        return '\n'.join(o)

    # ---- 값 비교
    def _cmp(self, cls, prop, op, have, want):
        if have is None:
            return False
        if op == 'contains':
            return str(want) in have
        dt = self.dtype.get((cls, prop), 'string')
        try:
            if dt in ('date', 'datetime', 'dateTime'):
                a, b = _t(have), _t(str(want))
            elif dt in ('decimal', 'float', 'double', 'integer', 'int'):
                a, b = float(have), float(want)
            else:
                a, b = have, str(want)
        except Exception:
            raise ValueError('%s.%s 값을 %r와 비교할 수 없음(자료형 %s)' % (cls, prop, want, dt))
        return {'=': a == b, '!=': a != b, '>=': a >= b, '>': a > b, '<=': a <= b, '<': a < b}[op]

    def check_class(self, cls):
        if cls not in self.classes:
            raise ValueError('온톨로지에 없는 클래스 %r. 있는 클래스: %s' % (cls, ', '.join(self.classes)))

    def check_prop(self, cls, prop):
        if prop not in self.props[cls]:
            hint = ' %r는 관계이므로 where가 아니라 related에 [관계, 상대 개체 id]로 넣는다.' % prop if prop in {p for _, p, _ in self.rel_types} else ''
            raise ValueError('%s에 없는 속성 %r. 있는 속성: %s.%s' % (cls, prop, ', '.join(self.props[cls]), hint))

    def find(self, cls, where=(), related=(), limit=50):
        """클래스의 개체를 조건으로 찾는다. where: [[속성, 연산, 값]], related: [[관계, 상대 개체 id]] (방향은 온톨로지에서 정한다)."""
        self.check_class(cls)
        conds = []; related = list(related or ()); rels = {p for _, p, _ in self.rel_types}; self.last_expand = []
        for w in list(where or ()):                     # 관계 이름을 where에 넣은 호출은 related로 옮겨 받아 준다
            if isinstance(w, (list, tuple)) and len(w) == 3 and w[0] in rels and w[0] not in self.props[cls] and w[1] == '=':
                related.append([w[0], w[2]])
        where = [w for w in (where or ()) if not (isinstance(w, (list, tuple)) and len(w) == 3 and w[0] in rels and w[0] not in self.props[cls] and w[1] == '=')]
        for w in where or ():
            if not (isinstance(w, (list, tuple)) and len(w) == 3):
                raise ValueError('where 항목은 [속성, 연산, 값] 세 칸이어야 함: %r' % (w,))
            p, op, v = w
            self.check_prop(cls, p)
            if op not in OPS:
                raise ValueError('연산 %r는 쓸 수 없음. 쓸 수 있는 연산: %s' % (op, ' '.join(OPS)))
            conds.append((p, op, v))
        links = []
        for r in related or ():
            if not (isinstance(r, (list, tuple)) and len(r) == 2):
                raise ValueError('related 항목은 [관계, 상대 개체 id] 두 칸이어야 함: %r' % (r,))
            rel, oid = r
            if isinstance(oid, str) and oid not in self.ent:
                m = re.search(r'[A-Z]{2,5}:[^\s\]\[]+', oid)          # "[DAM:1003110] 충주댐"처럼 적은 것은 id만 꺼낸다
                if m and m.group(0) in self.ent:
                    oid = m.group(0)
            if oid in (None, '') or oid in self.classes:    # 상대를 정하지 않았거나 클래스 이름이면 거르지 않고, 이어진 개체를 함께 보여 준다
                if not any(rel == p and cls in (s, t) and (oid in (None, '') or oid in (s, t)) for s, p, t in self.rel_types):
                    ok = sorted('%s -%s-> %s' % x for x in self.rel_types if cls in (x[0], x[2]))
                    raise ValueError('온톨로지에 %s의 관계 %r가 없음. %s의 관계: %s' % (cls, rel, cls, '; '.join(ok)))
                self.last_expand.append(rel); continue
            if oid not in self.ent:
                raise ValueError('KG에 없는 개체 id %r. related의 둘째 칸에는 개체 id를 넣거나, 이어진 개체를 함께 보려면 클래스 이름을 넣는다' % (oid,))
            oc = self.ent[oid]['class']
            if (cls, rel, oc) in self.rel_types:
                links.append(('out', rel, oid))
            elif (oc, rel, cls) in self.rel_types:
                links.append(('in', rel, oid))
            else:
                ok = sorted('%s -%s-> %s' % x for x in self.rel_types if cls in (x[0], x[2]))
                raise ValueError('온톨로지에 %s와 %s 사이의 관계 %r가 없음. %s의 관계: %s' % (cls, oc, rel, cls, '; '.join(ok)))
        hit = []
        for e in self.ent.values():
            if e['class'] != cls:
                continue
            if not all(self._cmp(cls, p, op, e['props'].get(p), v) for p, op, v in conds):
                continue
            if not all(((rel, oid) in self.out.get(e['id'], ())) if d == 'out' else ((rel, oid) in self.inn.get(e['id'], ())) for d, rel, oid in links):
                continue
            hit.append(e)
        key = next((p for p in ('approvalTime', 'operationTime') if p in self.props[cls]), None)
        hit.sort(key=lambda e: (e['props'].get(key, '') if key else '', e['id']))
        return hit[:limit], len(hit)

    def neighbors(self, eid, relation=None):
        """개체에서 관계로 이어진 개체들. 반환: [(방향, 관계, 개체)]"""
        if eid not in self.ent:
            raise ValueError('KG에 없는 개체 id %r' % (eid,))
        if relation is not None and relation not in {p for _, p, _ in self.rel_types}:
            raise ValueError('온톨로지에 없는 관계 %r. 있는 관계: %s' % (relation, ', '.join(sorted({p for _, p, _ in self.rel_types}))))
        o = [('->', p, self.ent[x]) for p, x in self.out.get(eid, ()) if relation in (None, p)]
        o += [('<-', p, self.ent[x]) for p, x in self.inn.get(eid, ()) if relation in (None, p)]
        return o

    def resolve(self, name):
        """질문 속 이름을 KG 개체로 바꾼다. id가 정확히 같거나, 라벨·이름 속성이 같거나, 한쪽이 다른 쪽을 포함하면 후보다."""
        q = re.sub(r'\s+', '', str(name))
        if name in self.ent:
            return [self.ent[name]]
        exact, part = [], []
        for e in self.ent.values():
            if e['class'] in ('EvidenceSource', 'HydrometeorologicalState'):
                continue
            names = {re.sub(r'\s+', '', e['label'])} | {re.sub(r'\s+', '', v) for p, v in e['props'].items() if p.endswith('Name')}
            if q in names:
                exact.append(e)
            elif e['class'] == 'Dam' and any(q and (q in n or n in q or q + '댐' == n) for n in names):
                part.append(e)
        return exact or part


def _t(v):
    v = str(v).strip().rstrip('Z')
    for f in ('%Y-%m-%dT%H:%M:%S', '%Y-%m-%dT%H:%M', '%Y-%m-%d %H:%M', '%Y-%m-%d', '%Y-%m', '%Y'):
        try:
            return datetime.strptime(v[:len(datetime(2000, 1, 1).strftime(f))], f)
        except ValueError:
            pass
    raise ValueError('시각으로 읽을 수 없는 값 %r' % v)
