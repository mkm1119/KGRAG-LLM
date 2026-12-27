#!/usr/bin/env python3
"""판정 결과를 모은다. 서로 모르는 판정자(LLM) 여럿이 낸 예/아니오를 틀마다 모아 일치한 정도를 센다. stdlib만 사용.

 - 판정자는 prompts/judge_relevance.md의 물음과 frames_<판>.csv의 틀만 받는다(자료의 값, 지난 결정은 받지 않는다). 틀의 순서는 판정자마다 다르게 섞는다.
 - 남기는 기준: "예"가 need개 이상. 기본은 과반(셋이면 둘). 몇이 "예"를 주었는지를 그대로 적어 두어 기준을 바꿔 볼 수 있게 한다.
   2026-12-27 연구자 결정: 판정자 셋이 모두 "예"를 준 틀만 남긴다(need=3). 의견이 갈린 40개는 버린다.
입력: judgments/<판>_judge<N>.json  (판정자가 낸 JSON 배열 [{"번호", "판정", "이유"}])
출력: frames_judged_<판>.csv
사용: python3 judge_merge.py [kgv5] [need=3]
"""
import collections, csv, glob, itertools, json, os, sys

H = os.path.dirname(os.path.abspath(__file__)); KG = next((a for a in sys.argv[1:] if a.startswith('kgv')), 'kgv5')


def main():
    frames = list(csv.DictReader(open(os.path.join(H, 'frames_%s.csv' % KG), encoding='utf-8-sig'))); ids = [f['번호'] for f in frames]
    files = sorted(glob.glob(os.path.join(H, 'judgments', '%s_judge*.json' % KG))); J = []
    for fn in files:
        d = {x['번호']: x for x in json.load(open(fn, encoding='utf-8'))}
        miss = [i for i in ids if i not in d]; extra = [i for i in d if i not in ids]; bad = [i for i in ids if i in d and d[i]['판정'] not in ('예', '아니오')]
        print('%s: %d개 | 빠진 것 %d, 없는 번호 %d, 예/아니오가 아닌 것 %d | 예 %d' % (os.path.basename(fn), len(d), len(miss), len(extra), len(bad), sum(d[i]['판정'] == '예' for i in ids if i in d)))
        J.append(d)
    n = len(J); out = []; need = int(next((x[5:] for x in sys.argv[1:] if x.startswith('need=')), n // 2 + 1))
    for f in frames:
        v = [j.get(f['번호'], {}).get('판정', '') for j in J]; yes = v.count('예')
        row = dict(f); row['예의 수'] = yes; row['판정자 수'] = n; row['결과'] = '남김' if yes >= need else '버림'
        for k, j in enumerate(J, 1):
            row['판정%d' % k] = v[k - 1]; row['이유%d' % k] = j.get(f['번호'], {}).get('이유', '')
        out.append(row)
    with open(os.path.join(H, 'frames_judged_%s.csv' % KG), 'w', encoding='utf-8-sig', newline='') as fo:
        w = csv.DictWriter(fo, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
    print('틀 %d개, 판정자 %d' % (len(out), n))
    print('예의 수별:', dict(sorted(collections.Counter(o['예의 수'] for o in out).items())))
    print('남김 %d, 버림 %d' % (sum(o['결과'] == '남김' for o in out), sum(o['결과'] == '버림' for o in out)))
    for a, b in itertools.combinations(range(n), 2):                    # 두 판정자 사이의 일치: 일치율과 코헨의 카파
        x = [J[a][i]['판정'] == '예' for i in ids]; y = [J[b][i]['판정'] == '예' for i in ids]; N = len(ids)
        po = sum(p == q for p, q in zip(x, y)) / N; pe = (sum(x) / N) * (sum(y) / N) + (1 - sum(x) / N) * (1 - sum(y) / N)
        print('판정자 %d와 %d: 일치율 %.1f %%, 카파 %.2f' % (a + 1, b + 1, po * 100, (po - pe) / (1 - pe) if pe < 1 else 1))
    for key in ('함수', '관계 수'):
        c = collections.defaultdict(lambda: [0, 0])
        for o in out:
            c[o[key]][0] += o['결과'] == '남김'; c[o[key]][1] += 1
        print('%s별 남김/전체:' % key, {k: '%d/%d' % tuple(v) for k, v in sorted(c.items())})


if __name__ == '__main__':
    main()
