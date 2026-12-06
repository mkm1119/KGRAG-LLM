"""최종본 43쪽의 두 곳만 고친다: (1) 계산·비교와 모의실행을 한 묶음으로 두고 Harness에서 묶음으로 화살표,
(2) 실행계획 후보 구성 상자에 도메인 특화 LLM을 함께 적는다.

사용: /usr/bin/python3.13 -I deck_slide43_fix2.py <입력.pptx> <출력.pptx>
"""
import sys
from lxml import etree
from pptx import Presentation

NS = ('xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
      'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"')
prs = Presentation(sys.argv[1])
slide = prs.slides[42]
by = {s.shape_id: s for s in slide.shapes}

# (1) Tool 묶음
calc, sim = by[3038], by[3040]
assert calc.text_frame is not None and by[3039].text_frame.text.startswith('계산·비교')
assert by[3041].text_frame.text.startswith('모의실행')
P = 45000
x, y = calc.left - P, calc.top - P
w, h = sim.left + sim.width - calc.left + 2 * P, calc.height + 2 * P
calc._element.addprevious(etree.fromstring(
    f'<p:sp {NS}><p:nvSpPr><p:cNvPr id="3101" name="Shape"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
    f'<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></a:xfrm>'
    f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill>'
    f'<a:ln w="9525"><a:solidFill><a:srgbClr val="B9892B"/></a:solidFill></a:ln></p:spPr>'
    f'<p:txBody><a:bodyPr rtlCol="0" anchor="ctr"/><a:lstStyle/><a:p><a:endParaRPr lang="ko-KR"/></a:p></p:txBody></p:sp>'))
link = by[3048]                                   # 계산·비교 — 모의실행 사이 선
assert link.height == 0 and link.left == calc.left + calc.width
link._element.getparent().remove(link._element)
arrow = by[3047]                                  # Harness → Tool 묶음
arrow.width = x - arrow.left
for sid in (3054, 3055):                          # 자료 — Tool 세로선은 묶음 위쪽까지
    by[sid].height = y - by[sid].top

# (2) 실행계획 후보 구성
ps = by[3035].text_frame.paragraphs
assert [p.text for p in ps] == ['실행계획', '후보 구성'], [p.text for p in ps]
ps[0].runs[0].text = '실행계획 후보 구성'
ps[0].runs[0].font.size = 127000  # 10pt, 한 줄에 들어가게
ps[1].runs[0].text = '(도메인 특화 LLM)'

prs.core_properties.last_modified_by = ''
prs.save(sys.argv[2])
