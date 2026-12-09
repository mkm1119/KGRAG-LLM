#!/usr/bin/env python3
"""최종보고서(hwpx) 목차의 쪽 번호를 PDF의 실제 쪽에 맞춘다(2차).
사용: python3 report_toc_pages.py <입력.hwpx> <한글에서 저장한 PDF의 pdftotext -layout 결과.txt> <출력.hwpx>
목차·표 목차·그림 목차의 각 줄 제목을 PDF 본문에서 찾아, 그 쪽 아래의 "- N -" 번호를 넣는다.
목차의 줄 수는 바꾸지 않으므로 본문 쪽은 다시 밀리지 않는다."""
import sys, re, os, zipfile, difflib, xml.dom.minidom
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import final_report_lib as L

SRC, TXT, OUT = sys.argv[1:4]
N = lambda s: re.sub(r'\s+', '', s)
pages = open(TXT, encoding='utf-8').read().split('\f')
lab, lines = [], []
for p in pages:
    ls = [N(l) for l in p.split('\n') if l.strip()]
    m = re.fullmatch(r'-(\w+)-', ls[-1]) if ls else None
    lab.append(m.group(1) if m else '')
    lines.append(ls[:-1] if m else ls)
b0 = lab.index('1')                                   # 본문 첫 쪽


def find_cap(title):
    """표·그림 제목: 번호로 시작하는 줄 가운데 제목 글자가 가장 비슷한 줄. PDF 글자가 일부 빠져 있어 번호와 닮은 정도로 찾는다."""
    num, rest = re.match(r'((?:표|그림)\d+\.\d+)(.*)', N(title)).groups()
    best = (0, None)
    for i in range(b0, len(pages)):
        for l in lines[i]:
            j = l.find(num)
            if j < 0 or l[j + len(num):j + len(num) + 1].isdigit():
                continue
            r = difflib.SequenceMatcher(None, l[j + len(num):j + len(num) + len(rest)], rest).ratio()
            if r > best[0]:
                best = (r, i)
    if best[0] >= 0.6:
        return best[1]
    for i in range(b0, len(pages)):                    # 제목 글자가 거의 안 읽힌 경우: 번호로 시작하는 줄
        if any(re.match(re.escape(num) + r'(?!\d)', l) for l in lines[i]):
            return i
    return None


def find(title, start, n):
    key = N(title)[:n]
    for i in range(start, len(pages)):
        if any(l.startswith(key) for l in lines[i]):
            return i
    return None


z = zipfile.ZipFile(SRC)
sec = z.read('Contents/section0.xml').decode('utf8')
sp = L._top_paragraphs(sec)
head, tail = sec[:sp[0][0]], sec[sp[-1][1]:]
ps = [sec[a:b] for a, b in sp]
bs = [k for k, p in enumerate(ps) if 'styleIDRef="34"' in p and L.text_of(p).startswith('1.')][0]
ent = [(k, pat_m) for k in range(bs) for pat_m in [re.search(r'<hp:t>([^<]*)(<hp:tab [^>]*/>)(\d*)</hp:t>', ps[k])] if pat_m]
pat = re.compile(r'<hp:t>([^<]*)(<hp:tab [^>]*/>)(\d*)</hp:t>')
cur, same, chg, miss = b0, 0, 0, []
for k in range(bs):
    m = pat.search(ps[k])
    if not m or 'paraPrIDRef="5' not in ps[k][:80]:
        continue
    title = m.group(1).strip()
    nt = N(title)
    if nt in ('목차', '표목차', '그림목차'):            # 앞부분 안내 줄: 로마 숫자 쪽
        i = next((i for i in range(b0) if lines[i] and lines[i][0] == nt), None)
    elif re.match(r'(표|그림)\d+\.\d+', nt):
        i = find_cap(title)
    else:                                              # 장·절 제목: 앞 제목보다 뒤에서 찾는다
        i = find(title, cur, 40)
        if i is None and re.match(r'\d\.', nt):       # 장 제목 글자가 PDF에서 안 읽히면 그 장의 첫 절(가.) 쪽
            nx = [e[1].group(1) for e in ent if e[0] > k][:1]
            if nx and N(nx[0]).startswith('가.'):
                i = find(nx[0], cur, 40)
        if i is not None:
            cur = i
    if i is None or not lab[i]:
        miss.append(title)
        continue
    if m.group(3) == lab[i]:
        same += 1
    else:
        chg += 1
        print('  %-40s %s -> %s' % (title[:40], m.group(3) or '(없음)', lab[i]))
    ps[k] = ps[k][:m.start()] + '<hp:t>' + m.group(1) + m.group(2) + lab[i] + '</hp:t>' + ps[k][m.end():]
print('그대로 %d줄, 바꾼 줄 %d줄, 못 찾은 줄 %d줄' % (same, chg, len(miss)))
for t in miss:
    print('  못 찾음:', t)

body = head + ''.join(ps) + tail
xml.dom.minidom.parseString(body.encode('utf8'))
with zipfile.ZipFile(OUT, 'w') as zo:
    zo.writestr(zipfile.ZipInfo('mimetype'), z.read('mimetype'), compress_type=zipfile.ZIP_STORED)
    for it in z.infolist():
        if it.filename == 'mimetype':
            continue
        zo.writestr(it, body.encode('utf8') if it.filename == 'Contents/section0.xml' else z.read(it.filename), compress_type=zipfile.ZIP_DEFLATED)
