#!/usr/bin/env python3
"""'규정과 운영기준' 문항(spec이 cri, text, reg)의 정답을 받아 둔 원문과 대조한다(연구자 검토용). make_eval.py를 쓰지 않는다.
 - cri, text: 별표 3 원문(law_admrul_annex_000300_text.txt)에서 댐 이름이 있는 칸의 값을 직접 읽는다.
 - reg: 인용 문장이 원문 XML(01_raw/Law)에 있는지, 그리고 정답이 적은 조(제N조)의 본문 안에 있는지 본다. 조의 본문은 kgv4_law_articles.csv.
사용: python3 qa/eval/verify_reg.py e121 e140"""
import csv, glob, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(H, '..', '..'); N = os.path.join(B, '03_normalized')
sq = lambda s: re.sub(r'\s+', '', s)
annex = open(os.path.join(N, 'law_admrul_annex_000300_text.txt'), encoding='utf-8').read()
cell = {}
for m in re.finditer(r'│([^│┌┐└┘├┤┬┴┼─]*댐)\s*│\s*([\d.]+)', annex):
    cell[sq(m.group(1))] = float(m.group(2))
arts = {}
for r in csv.DictReader(open(os.path.join(N, 'kgv4_law_articles.csv'), encoding='utf-8-sig')):
    arts[(r['source_id'], r['article'])] = sq(r['text'])
xml = lambda key: sq(re.sub(r'<[^>]+>', ' ', re.sub(r'<!\[CDATA\[|\]\]>', '', open(glob.glob(os.path.join(B, '01_raw', 'Law', key + '*'))[0], encoding='utf-8').read())))
a, b = sys.argv[1], sys.argv[2]; bad = 0
for x in json.load(open(os.path.join(H, 'gold.json'), encoding='utf-8')):
    sp = x['spec']
    if not (a <= x['id'] <= b) or sp[0] not in ('cri', 'text', 'reg'):
        continue
    if sp[0] == 'cri':
        v = cell.get(sp[1]); ok = (v is None and '없음' in x['gold'] and not x['gold_numbers']) or (v is not None and x['gold_numbers'] == [v]); more = '별표 3의 칸: %s' % (v if v is not None else '이 댐 없음')
    elif sp[0] == 'text':
        got = {d: cell.get(d) for d in ('충주댐', '소양강댐', '횡성댐', '광동댐')}; vals = [v for v in got.values() if v is not None]; allow = vals + [round(abs(p - q), 4) for p in vals for q in vals]   # 칸의 값이거나 두 칸의 차이
        ok = all(any(abs(g - w) < 1e-9 for w in allow) for g in x['gold_numbers']); more = '별표 3의 칸: %s' % got
    else:
        where, quotes = sp[2], sp[3]; key = sp[4] if len(sp) > 4 else 'admrul_2100000282102'; body = xml(key)
        src = 'EVI:LAW:댐건설관리및주변지역지원등에관한법률시행령' if len(sp) > 4 else 'EVI:LAW:댐과보등의연계운영규정'
        art = re.search(r'제\d+조', where).group(0); cands = [t for (s, n), t in arts.items() if s == src and sq(n).startswith(art)]
        in_xml = [sq(q) in body for q in quotes]; in_art = [any(sq(q) in t for t in cands) for q in quotes]
        ok = all(in_xml) and all(in_art); more = '%s | 인용 %d개: 원문에 있음 %d, %s의 본문에 있음 %d' % (where, len(quotes), sum(in_xml), art, sum(in_art))
    bad += not ok
    print(x['id'], '일치' if ok else '불일치', '|', sp[0], '|', more)
print('불일치', bad)
