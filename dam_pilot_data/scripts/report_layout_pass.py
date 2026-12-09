#!/usr/bin/env python3
"""최종보고서(hwpx)의 쪽 나눔 정리(1차).
사용: python3 report_layout_pass.py <입력.hwpx> <출력.hwpx>
 1) 한 쪽보다 작은 표는 쪽 경계에서 나누지 않게 한다(표 전체가 다음 쪽으로 넘어간다).
 2) 그림 목차에 섞여 들어간 그림 속 글자 줄을 지운다.
쪽 번호는 한글에서 쪽이 다시 나뉜 뒤에 정해지므로 여기서는 고치지 않는다."""
import sys, re, os, zipfile, xml.dom.minidom
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import final_report_lib as L

SRC, OUT = sys.argv[1:3]
LIMIT = 45000                       # 한 쪽(약 67,000)의 3분의 2. 이보다 큰 표는 나누어지게 둔다
z = zipfile.ZipFile(SRC)
sec = z.read('Contents/section0.xml').decode('utf8')
sp = L._top_paragraphs(sec)
head, tail = sec[:sp[0][0]], sec[sp[-1][1]:]
ps = [sec[a:b] for a, b in sp]
T = L.text_of
bs = [k for k, p in enumerate(ps) if 'styleIDRef="34"' in p and T(p).startswith('1.')][0]


def height(p):
    """표의 높이 어림: 칸마다 글자 수와 칸 너비로 줄 수를 세어 행 높이를 더한다. 한글이 적어 둔 높이가 더 크면 그 값을 쓴다."""
    tot = 0
    for tr in p.split('<hp:tr>')[1:]:
        rh = 1700
        for tc in tr.split('<hp:tc ')[1:]:
            w = int(re.search(r'<hp:cellSz width="(\d+)"', tc).group(1))
            span = int(re.search(r'rowSpan="(\d+)"', tc).group(1))
            em = max(2.0, (w - 1020) / 1000.0)
            n = 0
            for para in re.findall(r'<hp:p [^>]*>.*?</hp:p>', tc, re.S):
                t = re.sub(r'<hp:linesegarray>.*?</hp:linesegarray>', '', para, flags=re.S)
                n += max(1, -(-L._em(re.sub(r'<[^>]+>', '', t)) // em))
            if '<hp:pic' in tc:
                m = re.search(r'<hp:sz width="\d+"[^>]*height="(\d+)"', tc[tc.find('<hp:pic'):])
                n += (int(m.group(1)) if m else 10000) / 1300.0
            rh = max(rh, (n * 1300 + 282) / span)
        tot += rh
    m = re.search(r'<hp:sz width="\d+"[^>]*height="(\d+)"', p)
    return max(tot, int(m.group(1)) if m else 0)


kept = changed = 0
for k in range(bs, len(ps)):
    p = ps[k]
    i = p.find('<hp:tbl ')
    if i < 0:
        continue
    if height(p) < LIMIT:
        j = p.find('>', i)
        tag = re.sub(r'pageBreak="\w+"', 'pageBreak="NONE"', p[i:j + 1])
        ps[k] = p[:i] + tag + p[j + 1:]
        changed += 1
    else:
        kept += 1
print('나누지 않게 바꾼 표 %d개, 큰 표라서 그대로 둔 표 %d개' % (changed, kept))

# 그림 목차에 들어간 그림 속 글자 줄(제목이 아닌 줄)
drop = [k for k in range(bs) if re.search(r'paraPrIDRef="57"', ps[k][:120]) and T(ps[k])
        and not re.match(r'^(표|그림) \d+\.\d+', T(ps[k])) and not re.search(r'<hp:tab [^>]*/>\d+</hp:t>', ps[k])]
for k in drop:
    print('  지움:', T(ps[k])[:50])
ps = [p for k, p in enumerate(ps) if k not in set(drop)]

body = head + ''.join(ps) + tail
xml.dom.minidom.parseString(body.encode('utf8'))
with zipfile.ZipFile(OUT, 'w') as zo:
    zo.writestr(zipfile.ZipInfo('mimetype'), z.read('mimetype'), compress_type=zipfile.ZIP_STORED)
    for it in z.infolist():
        if it.filename == 'mimetype':
            continue
        zo.writestr(it, body.encode('utf8') if it.filename == 'Contents/section0.xml' else z.read(it.filename), compress_type=zipfile.ZIP_DEFLATED)
