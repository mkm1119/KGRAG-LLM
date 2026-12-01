#!/usr/bin/env python3
"""최종보고서 6장의 그림 4개(이미지)를 한글 도형 그림으로 바꾼다. 다른 내용은 건드리지 않는다.
사용: python3 replace_ch6_figures.py <입력.hwpx> <출력.hwpx> [--solid]   (--solid: 점선을 실선으로)"""
import sys, re, os, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import final_report_lib as L
from final_report_drawings6 import DRAWN6
from xml.sax.saxutils import escape
SRC, OUT = sys.argv[1:3]; SOLID = '--solid' in sys.argv
L._id[0] = 1970000000                                # 보고서에 이미 있는 개체 번호와 겹치지 않게 한다
CAPS = [('그림 6.1 ', 's6_target'), ('그림 6.2 ', 's6_action'), ('그림 6.3 ', 's6_roadmap'), ('그림 6.4 ', 's6_arch')]
LS = ('<hp:lineShape color="%s" width="%d" style="%s" endCap="FLAT" headStyle="NORMAL" tailStyle="%s" headfill="1" tailfill="1" headSz="MEDIUM_MEDIUM" tailSz="MEDIUM_MEDIUM" outlineStyle="NORMAL" alpha="0"/>'
      '<hp:shadow type="NONE" color="#B2B2B2" offsetX="0" offsetY="0" alpha="0"/>')


def ltext(x, y, w, h, lines):
    """왼쪽 정렬, 위 맞춤의 글 상자(테두리와 채움 없음)."""
    paras = ''.join('<hp:p id="0" paraPrIDRef="45" styleIDRef="47" pageBreak="0" columnBreak="0" merged="0"><hp:run charPrIDRef="20"><hp:t>%s</hp:t></hp:run></hp:p>' % escape(t) for t in lines)
    return (L._shape_head('rect', x, y, w, h, True, ' ratio="0"') + LS % ('#404040', 0, 'NONE', 'NORMAL')
            + '<hp:drawText lastWidth="%d" name="" editable="0"><hp:subList id="" textDirection="HORIZONTAL" lineWrap="BREAK" vertAlign="TOP" linkListIDRef="0" linkListNextIDRef="0" textWidth="0" textHeight="0" hasTextRef="0" hasNumRef="0">%s</hp:subList>'
              '<hp:textMargin left="283" right="283" top="283" bottom="283"/></hp:drawText>' % (w, paras)
            + '<hc:pt0 x="0" y="0"/><hc:pt1 x="%d" y="0"/><hc:pt2 x="%d" y="%d"/><hc:pt3 x="0" y="%d"/>' % (w, w, h, h) + L._shape_tail('rect', x, y, w, h, True))


def line(x1, y1, x2, y2, arrow, style='SOLID', color='#404040'):
    x, y, w, h = min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1)
    if SOLID and style == 'DASH': style = 'SOLID'
    return (L._shape_head('line', x, y, max(w, 1), max(h, 1), True, ' isReverseHV="0"') + LS % (color, 85 if color == '#404040' else 28, style, 'ARROW' if arrow else 'NORMAL')
            + '<hc:startPt x="%d" y="%d"/><hc:endPt x="%d" y="%d"/>' % (x1 - x, y1 - y, x2 - x, y2 - y) + L._shape_tail('line', x, y, max(w, 1), max(h, 1), True))


def drawing(key):
    shapes, W, H = DRAWN6[key]; xs = []
    for s in shapes:
        if s[0] == 'box': xs.append(L._rect(s[1], s[2], s[3], s[4], s[5], s[6], True, True))
        elif s[0] == 'text': xs.append(L._rect(s[1], s[2], s[3], s[4], s[5], None, False, True))
        elif s[0] == 'ltext': xs.append(ltext(*s[1:6]))
        else: xs.append(line(s[1], s[2], s[3], s[4], s[0] == 'arrow', *s[5:]))
    return ('<hp:container id="%d" zOrder="0" numberingType="PICTURE" textWrap="TOP_AND_BOTTOM" textFlow="BOTH_SIDES" lock="0" dropcapstyle="None" href="" groupLevel="0" instid="%d">'
            '<hp:offset x="0" y="0"/><hp:orgSz width="%d" height="%d"/><hp:curSz width="%d" height="%d"/><hp:flip horizontal="0" vertical="0"/>'
            '<hp:rotationInfo angle="0" centerX="%d" centerY="%d" rotateimage="1"/><hp:renderingInfo><hc:transMatrix e1="1" e2="0" e3="0" e4="0" e5="1" e6="0"/>%s</hp:renderingInfo>%s'
            '<hp:sz width="%d" widthRelTo="ABSOLUTE" height="%d" heightRelTo="ABSOLUTE" protect="0"/>'
            '<hp:pos treatAsChar="1" affectLSpacing="0" flowWithText="1" allowOverlap="0" holdAnchorAndSO="0" vertRelTo="PARA" horzRelTo="PARA" vertAlign="TOP" horzAlign="LEFT" vertOffset="0" horzOffset="0"/>'
            '<hp:outMargin left="0" right="0" top="0" bottom="0"/></hp:container>') % (L.nid(), L.nid(), W, H, W, H, W // 2, H // 2, L._IDM, ''.join(xs), W, H)


z = zipfile.ZipFile(SRC); x = z.read('Contents/section0.xml').decode('utf8'); drop = []
for cap, key in CAPS:
    i = [m.start() for m in re.finditer(re.escape(cap), x)][-1]                 # 본문의 그림 제목(목차의 줄보다 뒤에 있다)
    a = x.rfind('<hp:pic ', 0, i); b = x.index('</hp:pic>', a) + len('</hp:pic>'); assert b < i and i - b < 3000, cap
    drop.append(re.search(r'binaryItemIDRef="([^"]+)"', x[a:b]).group(1))
    pe = x.index('</hp:p>', b); tail = re.sub(r'<hp:linesegarray>.*?</hp:linesegarray>', '', x[b:pe], flags=re.S)
    x = x[:a] + drawing(key) + tail + x[pe:]
    print(cap, key, len(DRAWN6[key][0]), '도형')
import xml.dom.minidom; xml.dom.minidom.parseString(x.encode('utf8'))
with zipfile.ZipFile(OUT, 'w') as zo:
    for it in z.infolist():
        if any(it.filename.startswith('BinData/%s.' % d) for d in drop) or it.filename == 'Preview/PrvImage.png': continue
        d = z.read(it.filename)
        if it.filename == 'Contents/section0.xml': d = x.encode('utf8')
        if it.filename == 'Contents/content.hpf':
            d = d.decode('utf8')
            for k in drop: d = re.sub(r'<opf:item id="%s" [^>]*/>' % k, '', d)
            d = d.encode('utf8')
        ni = zipfile.ZipInfo(it.filename, it.date_time); ni.compress_type = it.compress_type; ni.create_system = it.create_system; ni.external_attr = it.external_attr
        zo.writestr(ni, d)
print('저장', OUT, '뺀 그림 파일', drop)
