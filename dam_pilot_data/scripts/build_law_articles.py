#!/usr/bin/env python3
"""받아 둔 규정·법령 원문(01_raw/Law/*.xml)을 조문 단위로 나눠 문서 저장소에 넣는다. 본문은 원문 그대로이며 고치지 않는다.
출력: 03_normalized/kgv4_law_articles.csv (source_id, doc_title, article, article_title, text)
조회 키는 KG의 EvidenceSource 개체 id(EVI:LAW:<문서>)와 조(제N조)다.
사용: python3 scripts/build_law_articles.py
"""
import csv, glob, os, re

HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(HERE, '..', '01_raw', 'Law'); N = os.path.join(HERE, '..', '03_normalized')
DOCS = []
for f in sorted(glob.glob(os.path.join(RAW, 'admrul_*.xml')) + glob.glob(os.path.join(RAW, 'law_*.xml'))):
    b = os.path.basename(f)[:-4]; kind, num, name = b.split('_')[0], b.split('_')[1], '_'.join(b.split('_')[2:-1])
    DOCS.append({'key': name, 'title': name, 'type': '행정규칙' if kind == 'admrul' else '법령', 'file': os.path.basename(f), 'path': f, 'kind': kind})

clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s)).strip()
HEAD = re.compile(r'^(제\d+조(?:의\d+)?)\s*\(([^)]*)\)')


def _articles(d):
    x = re.sub(r'<!\[CDATA\[|\]\]>', '', open(d['path'], encoding='utf-8').read()); out = []
    if d['kind'] == 'admrul':
        blocks = [clean(m) for m in re.findall(r'<조문내용>(.*?)</조문내용>', x, flags=re.S)]
    else:                                             # 법령: 조문단위 안의 조문내용과 항·호·목을 이어 붙인다
        blocks = []
        for u in re.findall(r'<조문단위.*?</조문단위>', x, flags=re.S):
            if '<조문여부>조문</조문여부>' not in u:
                continue
            parts = re.findall(r'<(?:조문내용|항내용|호내용|목내용)>(.*?)</(?:조문내용|항내용|호내용|목내용)>', u, flags=re.S)
            blocks.append(clean(' '.join(parts)))
    for b in blocks:
        m = HEAD.match(b)
        if m:
            out.append((m.group(1), m.group(2), b))
    return out


_cache = {}


def articles(d):
    if d['key'] not in _cache:
        _cache[d['key']] = _articles(d)
    return _cache[d['key']]


SKIPPED = [d['title'] for d in DOCS if not articles(d)]      # 조문 형식이 아니어서 나눌 수 없는 문서(예: 계획 고시)
DOCS = [d for d in DOCS if articles(d)]


def main():
    n = 0
    with open(os.path.join(N, 'kgv4_law_articles.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['source_id', 'doc_title', 'article', 'article_title', 'text'])
        for d in DOCS:
            arts = articles(d); n += len(arts); print('  %s: 조문 %d개' % (d['title'], len(arts)))
            for a, t, body in arts:
                w.writerow(['EVI:LAW:' + d['key'], d['title'], a, t, body])
    print('문서 %d건, 조문 %d개. 조문 형식이 아니어서 뺀 문서: %s' % (len(DOCS), n, ', '.join(SKIPPED) or '없음'))


if __name__ == '__main__':
    main()
