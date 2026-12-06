"""최종보고회 발표자료 44쪽(7개년 로드맵)에 43쪽 목표 구조(그림 36)와의 대응을 넣는다.

사용: /usr/bin/python3.13 -I deck_slide44_link.py <입력.pptx> <출력.pptx>
단계·연차 내용은 그대로 두고, (1) 위 문장에 출발점을 넣고 (2) 단계 아래에 그 단계까지 갖추는 구조를
그림 36과 같은 색의 칸으로 그리고 (3) 2단계 머리 색을 그림 36의 확장 구성 색에 맞춘다.
"""
import sys
from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor

SRC, DST = sys.argv[1], sys.argv[2]
NS = ('xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
      'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"')
FONT = '한컴산뜻돋움'
UP = 130000

prs = Presentation(SRC)
slide = prs.slides[43]
by = {s.shape_id: s for s in slide.shapes}

# (1) 위 문장
r = by[1630].text_frame.paragraphs[0].runs
old = ''.join(x.text for x in r)
assert old.startswith('선행 단계의 성과를'), old
r[0].text = '본 용역의 통합 파이프라인(안)에서 출발하여, ' + old
for x in r[1:]:
    x.text = ''

# 단계·연차 묶음을 위로 올리고 연차 상자의 높이를 줄여 자리를 만든다
YH = 1250000
for s in slide.shapes:
    if 2900000 < s.top < 5200000:
        s.top = s.top - UP
for s in slide.shapes:
    if s.height == 1424436:
        s.height = YH
        ytop = s.top
for s in slide.shapes:
    if s.height == 0 and s.width == 114874:            # 연차 사이 화살표
        s.top = ytop + YH // 2
by[14].top = ytop + YH + 10000

# (3) 2단계 머리 색
by[1634].fill.solid()
by[1634].fill.fore_color.rgb = RGBColor(0xFD, 0xF0, 0xCF)
by[1634].line.color.rgb = RGBColor(0xB9, 0x89, 0x2B)

# (2) 단계별로 갖추는 구조: 그림 36과 같은 색의 칸을 단계마다 하나씩 채운다
cap = by[1653]._element
Y, H = by[14].top + by[14].height + 10000, 500000
CELLS = [(950000, ['통합', '파이프라인(안)'], 'E6ECF7', '5B6B82'),
         (1200000, ['Context Engineering', 'Agent Harness·Tool'], 'FDF0CF', 'B9892B'),
         (650000, ['재귀 학습'], 'E4E4E4', '5B6B82')]
GAP = 110000
TOTAL = sum(c[0] for c in CELLS) + GAP * 2
n = [4000]


def put(xml):
    cap.addprevious(etree.fromstring(xml))


def cell(x, w, lines, fill, ln, on):
    n[0] += 2
    f = f'<a:solidFill><a:srgbClr val="{fill if on else "FFFFFF"}"/></a:solidFill>'
    d = '' if on else '<a:prstDash val="dash"/>'
    col = '2B2B2B' if on else 'A0A0A0'
    put(f'<p:sp {NS}><p:nvSpPr><p:cNvPr id="{n[0]}" name="Shape"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
        f'<p:spPr><a:xfrm><a:off x="{x}" y="{Y}"/><a:ext cx="{w}" cy="{H}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>{f}'
        f'<a:ln w="{12700 if on else 9525}"><a:solidFill><a:srgbClr val="{ln if on else "B0B0B0"}"/></a:solidFill>{d}</a:ln></p:spPr>'
        f'<p:txBody><a:bodyPr rtlCol="0" anchor="ctr"/><a:lstStyle/><a:p><a:endParaRPr lang="ko-KR"/></a:p></p:txBody></p:sp>')
    ps = ''.join(
        f'<a:p><a:pPr algn="ctr"><a:buNone/></a:pPr><a:r><a:rPr lang="ko-KR" altLang="en-US" sz="900" b="{1 if on else 0}" dirty="0">'
        f'<a:solidFill><a:srgbClr val="{col}"/></a:solidFill>'
        f'<a:latin typeface="{FONT}"/><a:ea typeface="{FONT}"/><a:cs typeface="{FONT}"/></a:rPr>'
        f'<a:t>{t}</a:t></a:r></a:p>' for t in lines)
    put(f'<p:sp {NS}><p:nvSpPr><p:cNvPr id="{n[0] + 1}" name="Text"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
        f'<p:spPr><a:xfrm><a:off x="{x}" y="{Y}"/><a:ext cx="{w}" cy="{H}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
        f'<p:txBody><a:bodyPr wrap="square" lIns="9144" tIns="0" rIns="9144" bIns="0" rtlCol="0" anchor="ctr">'
        f'<a:noAutofit/></a:bodyPr><a:lstStyle/>{ps}</p:txBody></p:sp>')


def plus(x, on):
    n[0] += 1
    put(f'<p:sp {NS}><p:nvSpPr><p:cNvPr id="{n[0]}" name="Text"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
        f'<p:spPr><a:xfrm><a:off x="{x}" y="{Y}"/><a:ext cx="{GAP}" cy="{H}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
        f'<p:txBody><a:bodyPr wrap="none" lIns="0" tIns="0" rIns="0" bIns="0" rtlCol="0" anchor="ctr">'
        f'<a:noAutofit/></a:bodyPr><a:lstStyle/><a:p><a:pPr algn="ctr"><a:buNone/></a:pPr>'
        f'<a:r><a:rPr lang="en-US" sz="1100" b="1" dirty="0"><a:solidFill><a:srgbClr val="{"5B6B82" if on else "B0B0B0"}"/></a:solidFill></a:rPr>'
        f'<a:t>+</a:t></a:r></a:p></p:txBody></p:sp>')


for k, sid in enumerate((1632, 1634, 1636)):          # 1·2·3단계
    x = by[sid].left + (by[sid].width - TOTAL) // 2
    for j, (w, lines, fill, ln) in enumerate(CELLS):
        if j:
            plus(x, j <= k)
            x += GAP
        cell(x, w, lines, fill, ln, j <= k)
        x += w

prs.core_properties.last_modified_by = ''
prs.save(DST)
