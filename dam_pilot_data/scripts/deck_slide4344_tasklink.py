"""최종본 43·44쪽에 본 용역의 과업 항목(1~4)과의 연결을 표시한다.

사용: /usr/bin/python3.13 -I deck_slide4344_tasklink.py <입력.pptx> <출력.pptx>
43쪽: 구성 상자의 왼쪽 위에 근거가 되는 과업 항목 번호를 붙인다.
44쪽: 단계 아래 칸에 근거 과업을 한 줄 더하고, 위 문장에 과업 3·4의 결과를 넣는다.
"""
import copy
import sys
from lxml import etree
from pptx import Presentation

NS = ('xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
      'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"')
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
FONT = '한컴산뜻돋움'
prs = Presentation(sys.argv[1])
n = [5000]


def label(anchor, x, y, w, h, t, fill=None, color='FFFFFF', sz=800, bold=True, algn='ctr'):
    n[0] += 1
    f = f'<a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>' if fill else '<a:noFill/>'
    anchor.addprevious(etree.fromstring(
        f'<p:sp {NS}><p:nvSpPr><p:cNvPr id="{n[0]}" name="Tag"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
        f'<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>{f}</p:spPr>'
        f'<p:txBody><a:bodyPr wrap="none" lIns="0" tIns="0" rIns="0" bIns="0" rtlCol="0" anchor="ctr">'
        f'<a:noAutofit/></a:bodyPr><a:lstStyle/>'
        + ''.join(
            f'<a:p><a:pPr algn="{algn}"><a:buNone/></a:pPr><a:r><a:rPr lang="ko-KR" altLang="en-US" sz="{sz}" b="{1 if bold else 0}" dirty="0">'
            f'<a:solidFill><a:srgbClr val="{color}"/></a:solidFill>'
            f'<a:latin typeface="{FONT}"/><a:ea typeface="{FONT}"/><a:cs typeface="{FONT}"/></a:rPr>'
            f'<a:t>{line}</a:t></a:r></a:p>' for line in t.split('|'))
        + '</p:txBody></p:sp>'))


# ── 43쪽: 과업 항목 번호 ─────────────────────────────
s43 = prs.slides[42]
by = {s.shape_id: s for s in s43.shapes}
note = by[1631]._element
TAGS = {3015: ('지식기반 구성', '2-1'), 3019: ('댐 운영 KG', '2-2'), 3031: ('도메인 특화 LLM', '3-3·4-2'),
        3033: ('검색·조회', '2-3·4-1'), 3059: ('근거 기반 응답', '2-3'), 3035: ('실행계획', '4-3'),
        3037: ('Agent Harness', '4-3'), 3039: ('계산·비교', '4-3'), 3043: ('확인 요청', '4-3')}
TH = 150000
for sid, (head, tag) in TAGS.items():
    b = by[sid]
    assert b.text_frame.text.startswith(head), (sid, b.text_frame.text)
    w = 330000 if len(tag) <= 3 else 560000
    label(note, b.left, b.top - TH // 2, w, TH, tag, fill='003B71')
# 번호 설명(응답 계층의 오른쪽 빈자리)
lx, ly = by[3043].left, by[3061].top + (by[3061].height - TH) // 2
label(note, lx, ly, 330000, TH, '4-3', fill='003B71')
label(note, lx + 380000, ly - 60000, 2200000, TH + 120000, '근거가 되는 본 용역의 과업 항목', color='003B71', sz=1000, algn='l')

# ── 44쪽 ────────────────────────────────────────
s44 = prs.slides[43]
by = {s.shape_id: s for s in s44.shapes}
r = by[1630].text_frame.paragraphs[0].runs
old = ''.join(x.text for x in r)
assert '통합 파이프라인(안)에서 출발하여' in old, old
r[0].text = old.replace('통합 파이프라인(안)에서 출발하여', '통합 파이프라인(안)과 sLLM 적용방안(안)에서 출발하여')
for x in r[1:]:
    x.text = ''

REF = {'통합': '1·2·3, 4-1', 'Context Engineering': '4-3', '재귀 학습': '4-2·4-3'}
for sid in (4003, 4006, 4009, 4011, 4014, 4017, 4019, 4022, 4025):
    tf = by[sid].text_frame
    first = tf.paragraphs[0]
    ref = REF[first.text]
    p = copy.deepcopy(first._p)
    tf._txBody.append(p)
    run = tf.paragraphs[-1].runs[0]
    run.text = ref
    rpr = run._r.find(A + 'rPr')
    rpr.set('sz', '800')
    rpr.set('b', '0')
# 줄 이름
c = by[4002]
label(by[1653]._element, by[1632].left, c.top, c.left - by[1632].left - 30000, c.height,
      '단계별 구조와|근거 과업', color='003B71', sz=900)

prs.core_properties.last_modified_by = ''
prs.core_properties.author = ''
prs.save(sys.argv[2])
