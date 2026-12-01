#!/usr/bin/env python3
"""정산내역서(hwpx)의 영수증 붙임 상자에 그림을 넣는다. 다른 내용은 건드리지 않는다.
사용: python3 insert_receipts.py <입력.hwpx> <출력.hwpx> <라벨=그림.png:높이> ..."""
import sys, re, os, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import final_report_lib as L
SRC, OUT = sys.argv[1:3]
z = zipfile.ZipFile(SRC); x = z.read('Contents/section0.xml').decode('utf8')
for arg in sys.argv[3:]:
    label, rest = arg.split('=', 1); path, mh = rest.rsplit(':', 1)
    i = x.index(label); a = x.index('<hp:tbl ', i); b = x.index('</hp:tbl>', a) + len('</hp:tbl>')
    assert 'rowCnt="1" colCnt="1"' in x[a:b] and '<hp:pic' not in x[a:b], label
    tbl = x[a:b]
    pic = re.search(r'<hp:pic .*</hp:pic>', L.PIC(path, max_w=44000, max_h=int(mh)), flags=re.S).group(0)
    ph = int(re.search(r'<hp:sz width="\d+" widthRelTo="ABSOLUTE" height="(\d+)"', pic).group(1)); H = ph + 1400
    s0 = tbl.index('<hp:subList'); s1 = tbl.index('>', s0) + 1; s2 = tbl.index('</hp:subList>')
    first = re.match(r'<hp:p [^>]*>', tbl[s1:]).group(0); char = re.search(r'charPrIDRef="(\d+)"', tbl[s1:]).group(1)
    new = tbl[:s1] + '%s<hp:run charPrIDRef="%s">%s<hp:t/></hp:run></hp:p>' % (first, char, pic) + tbl[s2:]
    new = re.sub(r'(<hp:sz width="48190" widthRelTo="ABSOLUTE" height=")\d+', lambda m: m.group(1) + str(H), new, count=1)
    new = re.sub(r'(<hp:cellSz width="\d+" height=")\d+', lambda m: m.group(1) + str(H), new)
    x = x[:a] + new + x[b:]
    c = x.index('</hp:p>', a + len(new)); seg = x[a + len(new):c]              # 표를 담은 문단의 줄 배치는 한글이 다시 계산하게 지운다
    x = x[:a + len(new)] + re.sub(r'<hp:linesegarray>.*?</hp:linesegarray>', '', seg, flags=re.S) + x[c:]
    print(label, os.path.basename(path), H)
import xml.dom.minidom; xml.dom.minidom.parseString(x.encode('utf8'))
with zipfile.ZipFile(OUT, 'w') as zo:
    for it in z.infolist():
        d = z.read(it.filename)
        if it.filename == 'Contents/section0.xml': d = x.encode('utf8')
        if it.filename == 'Contents/content.hpf':
            d = d.decode('utf8').replace('</opf:manifest>', ''.join('<opf:item id="%s" href="BinData/%s.png" media-type="image/png" isEmbeded="1"/>' % (b_, b_) for b_, _ in L.PICS) + '</opf:manifest>').encode('utf8')
        if it.filename == 'Preview/PrvImage.png': continue
        ni = zipfile.ZipInfo(it.filename, it.date_time); ni.compress_type = it.compress_type; ni.create_system = it.create_system; ni.external_attr = it.external_attr
        zo.writestr(ni, d)
    for b_, p_ in L.PICS: zo.write(p_, 'BinData/%s.png' % b_, compress_type=zipfile.ZIP_DEFLATED)
