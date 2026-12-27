#!/usr/bin/env python3
"""남긴 틀(frames_judged_<판>.csv에서 결과가 '남김'인 것)에 지식그래프의 값을 넣어 질문과 정답을 만든다. stdlib만 사용.

 - 넣는 값: 지식그래프에서 그 틀에 실제로 맞는 값의 묶음만(답이 없는 질문은 만들지 않는다).
 - 고르는 방법: 틀과 댐마다 PER개를 무작위로 고른다(씨앗 SEED 고정).
 - 정답: 틀을 지식그래프에서 실행해 구한다. (원자료에서 따로 계산한 정답과의 대조는 이 파일이 하지 않는다.)
 - 틀마다 값을 넣어 봐야 드러나는 성질을 함께 적는다(틀을 지우지는 않는다):
     넣을 값이 하나뿐      댐마다 넣을 수 있는 값의 묶음이 하나뿐이라, 조건이 있어도 대상을 좁히지 못한다
     고를 것이 없음        '가장 큰/작은 것'을 고르는데 후보가 늘 하나다
     질문에 정답이 있음    정답이 질문에 적어 준 값과 늘 같다
     정답이 늘 같은 틀    길은 다른데 이 지식그래프에서는 어떤 값을 넣어도 정답이 같은 다른 틀(뜻이 같아서일 수도, 자료가 우연히 그래서일 수도 있다)
출력: frames_filled_<판>.csv (질문과 정답), frames_check_<판>.csv (틀마다의 성질)
사용: python3 fill_frames.py [kgv5] [per=1]
"""
import ast, collections, csv, os, random, sys

H = os.path.dirname(os.path.abspath(__file__))
KG = next((a for a in sys.argv[1:] if a.startswith('kgv')), 'kgv5'); PER = int(next((a[4:] for a in sys.argv[1:] if a.startswith('per=')), 1)); SEED = 20261227
_argv = sys.argv; sys.argv = ['gen_templates.py', '3', KG]
import gen_templates as G                                               # 틀을 지식그래프에 맞춰 보는 부분(match)과 값 읽기를 그대로 쓴다
sys.argv = _argv
import gen_frames as F

P = G.PROP; ENTS = G.ENT


def show(e):
    """정답으로 적는 방법. 이름이 없는 개체는 알아볼 수 있는 속성으로 적는다."""
    if e not in ENTS:
        return str(e).replace('T', ' ') if len(str(e)) == 16 and str(e)[10:11] == 'T' else str(e)
    p, c = P[e], ENTS[e]['class']
    if c == 'Approval':
        return '%s 승인 (%s)' % (p['approvalTime'], p['approvalContent'])
    if c == 'Operation':
        return '%s %s' % (p['operationTime'].replace('T', ' '), p['operationType'])
    if c == 'Criterion':
        return ' '.join(x for x in (p['criterionType'], p.get('criterionValue', ''), p.get('unit', '')) if x)
    if c == 'HydrometeorologicalState':
        return p['variableType']
    if c == 'EvidenceSource':
        return '%s (%s)' % (p['sourceTitle'], p['sourceLocator'])
    return p.get('damName', e)


def leaves_of(t, path=()):
    """값이 들어가는 자리(끝 노드): 위치 → (종류, 자리 이름)."""
    for i, (e, c) in enumerate(t[1]):
        p = path + (i,)
        if not c[1]:
            yield p, (c[0], '댐' if c[0] == 'Dam' else F.KO[e[1]] if e[0] == 'p' else F.KO.get(c[0], c[0]))
        else:
            yield from leaves_of(c, p)


def run(t, fn, fp):
    """틀에 맞는 묶음들을 값의 묶음별로 나눠 정답을 구한다. {넣은 값(자리 위치 순): (정답들, 후보 수)}"""
    M = G.match(t); L = [p for p, _ in leaves_of(t)]; typ = dict(leaves_of(t)); out = {}
    fixed = [p for p in L if not (p == fp and fn in ('가장 큰', '가장 작은'))]
    key = lambda m, p: G.key(m[p], typ[p][0])
    for g in sorted({tuple(m[p] for p in fixed) for m in M}, key=str):
        ok = [m for m in M if all((m[p] == v) if not (p == fp and fn in ('이상', '이하')) else ((key(m, p) >= G.key(v, typ[p][0])) if fn == '이상' else (key(m, p) <= G.key(v, typ[p][0]))) for p, v in zip(fixed, g))]
        ncand = len({m[fp] for m in ok}) if fn in ('가장 큰', '가장 작은') else None
        if fn in ('가장 큰', '가장 작은'):
            best = (max if fn == '가장 큰' else min)(key(m, fp) for m in ok); ok = [m for m in ok if key(m, fp) == best]
        roots = sorted({m[()] for m in ok}, key=str)
        if fn == '세기':
            ans = ['%d' % len(roots)]
        elif fn in ('최댓값', '최솟값'):
            ncand = len(roots); ans = [show((max if fn == '최댓값' else min)(roots, key=lambda v: G.key(v, t[0])))]
        else:
            ans = sorted({show(r) for r in roots})
        out[g] = (ans, ncand)
    return fixed, typ, out


def main():
    judged = [r for r in csv.DictReader(open(os.path.join(H, 'frames_judged_%s.csv' % KG), encoding='utf-8-sig')) if r['결과'] == '남김']
    src = {r['번호']: r for r in csv.DictReader(open(os.path.join(H, 'templates_%s.csv' % KG), encoding='utf-8-sig'))}; col = list(next(iter(src.values())).keys())[3]
    import re
    rows, checks, sig = [], [], {}
    for fr in judged:
        s = src[fr['원래 번호']]; t = ast.literal_eval(s['틀의 구조']); fn = fr['함수']; fp = None
        if fn in ('가장 큰', '가장 작은', '이상', '이하'):
            marks = re.findall(r'= 값\[([^\]]*)\]', s[col]); fp = next(p for p, m in zip(list(F.leaves(t)), marks) if m.startswith(fn))
        fixed, typ, res = run(t, fn, fp)
        names = [typ[p][1] for p in fixed]; di = names.index('댐')
        text = lambda v: show(v) if v in ENTS else (str(v).replace('T', ' ') if 'T' in str(v) and len(str(v)) == 16 else str(v))
        by = collections.defaultdict(list)
        for g in res:
            by[text(g[di])].append(g)
        sent = F.sentence(t, fn, fp)
        for dam in sorted(by):
            R = random.Random('%d|%s|%s' % (SEED, fr['번호'], dam)); pick = R.sample(by[dam], min(PER, len(by[dam])))
            for k, g in enumerate(pick, 1):
                q = sent
                for nm, v in zip(names, g):
                    q = q.replace('[%s]' % nm, text(v), 1)
                ans, _ = res[g]
                rows.append({'번호': '%s-%s-%d' % (fr['번호'], dam, k), '틀': fr['번호'], '함수': fn, '댐': dam, '넣은 값': '; '.join('%s=%s' % (nm, text(v)) for nm, v in zip(names, g) if nm != '댐'),
                             '질문(기계가 만든 문장)': q, '정답': ' | '.join(ans), '정답 개수': len(ans)})
        # ---- 값을 넣어 봐야 드러나는 성질
        notes = []; nvals = [len(v) for v in by.values()]; has_cond = len(fixed) > 1 or fn in ('가장 큰', '가장 작은')
        if len(fixed) > 1 and max(nvals) == 1:
            notes.append('넣을 값이 하나뿐')
        if fn in ('가장 큰', '가장 작은', '최댓값', '최솟값') and all(n == 1 for _, n in res.values()):
            notes.append('고를 것이 없음')
        given = lambda g: {text(v) for nm, v in zip(names, g) if nm != '댐'}
        if len(fixed) > 1 and fn in ('없음',) and all(set(a) <= given(g) for g, (a, _) in res.items()):
            notes.append('질문에 정답이 있음')
        key = (fn, tuple(sorted(names)), frozenset((tuple(sorted(zip(names, map(text, g)))), tuple(a)) for g, (a, _) in res.items()))
        sig.setdefault(key, []).append(fr['번호'])
        checks.append({'틀': fr['번호'], '함수': fn, '틀의 모양': fr['틀의 모양'], '기계가 만든 문장': fr['기계가 만든 문장'], '댐 수': len(by), '댐마다 넣을 수 있는 값의 수': '%d~%d' % (min(nvals), max(nvals)),
                       '모든 값의 수': len(res), '성질': '; '.join(notes), '정답이 늘 같은 틀': ''})
    same = {i: [j for j in grp if j != i] for grp in sig.values() if len(grp) > 1 for i in grp}
    for c in checks:
        c['정답이 늘 같은 틀'] = ', '.join(same.get(c['틀'], []))
    for name, data in (('frames_filled_%s.csv' % KG, rows), ('frames_check_%s.csv' % KG, checks)):
        with open(os.path.join(H, name), 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(data[0].keys())); w.writeheader(); w.writerows(data)
    print('틀 %d개 → 질문 %d개 (틀과 댐마다 %d개씩)' % (len(checks), len(rows), PER))
    print('댐별:', dict(collections.Counter(r['댐'] for r in rows)))
    c = collections.Counter(n for x in checks for n in x['성질'].split('; ') if n); print('성질:', dict(c), '| 정답이 늘 같은 틀이 있는 것:', sum(1 for x in checks if x['정답이 늘 같은 틀']))
    print('성질이 없고 정답이 늘 같은 틀도 없는 것:', sum(1 for x in checks if not x['성질'] and not x['정답이 늘 같은 틀']))


if __name__ == '__main__':
    main()
