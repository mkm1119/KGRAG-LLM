"""최종보고회 발표자료 44쪽(7개년 로드맵)에 43쪽 목표 구조(그림 36)와의 대응을 넣는다.

사용: /usr/bin/python3.13 -I deck_slide44_link.py <입력.pptx> <출력.pptx>
단계·연차 내용은 그대로 두고, (1) 위 문장에 출발점을 넣고 (2) 단계 아래에 그림 36과의 대응 줄을 더하고
(3) 2단계 머리 색을 그림 36의 '추가하는 구성' 색에 맞춘다.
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
r[0].text = '본 용역의 설계(안)과 시범 구성에서 출발하여, ' + old
for x in r[1:]:
    x.text = ''

# 단계·연차 묶음을 위로 올려 자리를 만든다
for s in slide.shapes:
    if 2900000 < s.top < 5200000:
        s.top = s.top - UP

# (3) 2단계 머리 색
by[1634].fill.solid()
by[1634].fill.fore_color.rgb = RGBColor(0xFD, 0xF0, 0xCF)
by[1634].line.color.rgb = RGBColor(0xB9, 0x89, 0x2B)

# (2) 그림 36과의 대응 줄
cap = by[1653]._element
Y, H = 5320000, 300000
rows = [(1632, 'E6ECF7', '5B6B82', "그림 36의 ‘본 용역에서 제시한 구성’을 통합시스템으로 구현"),
        (1634, 'FDF0CF', 'B9892B', "그림 36의 ‘추가하는 구성’을 개발·검증"),
        (1636, 'F5F5F5', '5B6B82', '그림 36의 실행 기록을 개선에 활용')]
n = 4000
for sid, fill, ln, t in rows:
    x, w = by[sid].left, by[sid].width
    n += 2
    cap.addprevious(etree.fromstring(
        f'<p:sp {NS}><p:nvSpPr><p:cNvPr id="{n}" name="Shape"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
        f'<p:spPr><a:xfrm><a:off x="{x}" y="{Y}"/><a:ext cx="{w}" cy="{H}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>'
        f'<a:ln w="9525"><a:solidFill><a:srgbClr val="{ln}"/></a:solidFill></a:ln></p:spPr>'
        f'<p:txBody><a:bodyPr rtlCol="0" anchor="ctr"/><a:lstStyle/><a:p><a:endParaRPr lang="ko-KR"/></a:p></p:txBody></p:sp>'))
    cap.addprevious(etree.fromstring(
        f'<p:sp {NS}><p:nvSpPr><p:cNvPr id="{n + 1}" name="Text"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
        f'<p:spPr><a:xfrm><a:off x="{x}" y="{Y}"/><a:ext cx="{w}" cy="{H}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
        f'<p:txBody><a:bodyPr wrap="square" lIns="18288" tIns="0" rIns="18288" bIns="0" rtlCol="0" anchor="ctr">'
        f'<a:noAutofit/></a:bodyPr><a:lstStyle/><a:p><a:pPr algn="ctr"><a:buNone/></a:pPr>'
        f'<a:r><a:rPr lang="ko-KR" altLang="en-US" sz="1050" b="0" dirty="0">'
        f'<a:solidFill><a:srgbClr val="2B2B2B"/></a:solidFill>'
        f'<a:latin typeface="{FONT}"/><a:ea typeface="{FONT}"/><a:cs typeface="{FONT}"/></a:rPr>'
        f'<a:t>{t}</a:t></a:r></a:p></p:txBody></p:sp>'))

prs.core_properties.last_modified_by = ''
prs.save(DST)
