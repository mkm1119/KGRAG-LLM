"""최종보고회 발표자료 43쪽(목표 시스템 구조)을 28쪽 통합 파이프라인(안)의 세 계층 위에 다시 그린다.

사용: /usr/bin/python3.13 -I deck_slide43_redraw.py <입력.pptx> <출력.pptx>
43쪽의 틀(제목, 머리 띠, 그림 제목, 아래 설명)은 그대로 두고 그림 도형만 바꾼다. 다른 쪽은 건드리지 않는다.
"""
import sys
from lxml import etree
from pptx import Presentation

SRC, DST = sys.argv[1], sys.argv[2]
NS = ('xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
      'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"')
FONT = '한컴산뜻돋움'
LINE = '5B6B82'
BASE, BASE_LN = 'E6ECF7', '5B6B82'      # 본 용역에서 제시한 구성
ADD, ADD_LN = 'FDF0CF', 'B9892B'        # 후속 연구개발에서 추가하는 구성
KEEP = {1593, 1594, 1595, 1596, 1597, 1598, 1599, 1600, 1601, 1602, 1603, 1604, 1605, 1631, 1632}

prs = Presentation(SRC)
slide = prs.slides[42]
tree = slide.shapes._spTree
for sh in list(slide.shapes):
    if sh.shape_id not in KEEP:
        tree.remove(sh._element)
note = [s for s in slide.shapes if s.shape_id == 1631][0]._element
_id = [3000]


def nid():
    _id[0] += 1
    return _id[0]


def put(xml):
    note.addprevious(etree.fromstring(xml))


def rect(x, y, w, h, fill, ln=LINE, lw=9525, dash=False):
    f = f'<a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>' if fill else '<a:noFill/>'
    d = '<a:prstDash val="dash"/>' if dash else ''
    put(f'<p:sp {NS}><p:nvSpPr><p:cNvPr id="{nid()}" name="Shape"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
        f'<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>{f}'
        f'<a:ln w="{lw}"><a:solidFill><a:srgbClr val="{ln}"/></a:solidFill>{d}</a:ln></p:spPr>'
        f'<p:txBody><a:bodyPr rtlCol="0" anchor="ctr"/><a:lstStyle/><a:p><a:endParaRPr lang="ko-KR"/></a:p></p:txBody></p:sp>')


def run(t, bold, color='2B2B2B', sz=1100):
    return (f'<a:r><a:rPr lang="ko-KR" altLang="en-US" sz="{sz}" b="{1 if bold else 0}" dirty="0">'
            f'<a:solidFill><a:srgbClr val="{color}"/></a:solidFill>'
            f'<a:latin typeface="{FONT}"/><a:ea typeface="{FONT}"/><a:cs typeface="{FONT}"/></a:rPr>'
            f'<a:t>{t}</a:t></a:r>')


def text(x, y, w, h, lines, algn='ctr', anchor='ctr', bold_first=True, color='2B2B2B', sz=1100):
    ps = ''
    for i, t in enumerate(lines):
        ps += (f'<a:p><a:pPr algn="{algn}"><a:lnSpc><a:spcPct val="125000"/></a:lnSpc><a:buNone/></a:pPr>'
               f'{run(t, bold_first and i == 0, color, sz)}</a:p>')
    put(f'<p:sp {NS}><p:nvSpPr><p:cNvPr id="{nid()}" name="Text"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
        f'<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
        f'<p:txBody><a:bodyPr wrap="square" lIns="18288" tIns="0" rIns="18288" bIns="0" rtlCol="0" anchor="{anchor}">'
        f'<a:noAutofit/></a:bodyPr><a:lstStyle/>{ps}</p:txBody></p:sp>')


def box(x, y, w, h, lines, kind='base', **kw):
    fill, ln, lw = {'base': (BASE, BASE_LN, 9525), 'add': (ADD, ADD_LN, 12700),
                    'plain': ('FFFFFF', LINE, 9525)}[kind]
    rect(x, y, w, h, fill, ln, lw)
    text(x, y, w, h, lines, **kw)


def line(x1, y1, x2, y2, head=True, tail=False, dash=False):
    x, y, w, h = min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1)
    flip = (' flipH="1"' if x2 < x1 else '') + (' flipV="1"' if y2 < y1 else '')
    he = '<a:headEnd type="triangle" w="med" len="med"/>' if tail else ''
    te = '<a:tailEnd type="triangle" w="med" len="med"/>' if head else ''
    d = '<a:prstDash val="dash"/>' if dash else ''
    put(f'<p:cxnSp {NS}><p:nvCxnSpPr><p:cNvPr id="{nid()}" name="Connector"/><p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr>'
        f'<p:spPr><a:xfrm{flip}><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></a:xfrm>'
        f'<a:prstGeom prst="line"><a:avLst/></a:prstGeom>'
        f'<a:ln w="15875"><a:solidFill><a:srgbClr val="{LINE}"/></a:solidFill>{d}{he}{te}</a:ln></p:spPr></p:cxnSp>')


# ── 배치 ──────────────────────────────────────────────
BX, BW, BH, GAP = 603504, 10981944, 1080000, 70000
BY = [2112264 + i * (BH + GAP) for i in range(3)]
H = 740000
RY = [y + 250000 for y in BY]                 # 각 계층 안의 상자 위쪽
MID = [y + H // 2 for y in RY]

X_OP, W_OP = 740778, 1350000
X_LLM, W_LLM = 2290778, 1600000
X_PLAN, W_PLAN = 4090778, 1450000
X_HAR, W_HAR = 5690778, 1750000
W_T, G_T = 1230000, 50000
X_T = [7590778 + i * (W_T + G_T) for i in range(3)]
T_END = X_T[2] + W_T

# 세 계층
for y, name in zip(BY, ['지식기반 계층', '검색 계층', '응답 계층']):
    rect(BX, y, BW, BH, 'F6F8FB')
    text(BX + 45758, y + 20000, 1500000, 205911, [name], algn='l', color='003B71')

# KG 기반 Context Engineering 묶음(지식기반 계층의 KG와 검색 계층의 LLM)
CX, CW = X_LLM - 70000, (X_PLAN + W_PLAN) - X_LLM + 140000
rect(CX, BY[0] + 15000, CW, RY[1] + H + 60000 - (BY[0] + 15000), None, ADD_LN, 15875, dash=True)
text(X_LLM, BY[0] + 20000, CW - 140000, 205911, ['KG 기반 Context Engineering'], color='7A5A12')

# 1) 지식기반 계층
box(X_OP, RY[0], W_OP, H, ['지식기반 구성', '원자료 수집', '전처리'])
box(X_LLM, RY[0], W_LLM, H, ['댐 운영 KG', '변수·요구정보', '근거 연결'])
box(X_LLM + W_LLM, RY[0], X_PLAN + W_PLAN - X_LLM - W_LLM, H, ['Action', '입력 의존관계'], kind='add', bold_first=False)
box(X_T[0], RY[0], W_T, H, ['문서·관측', '예측자료'], bold_first=False)
box(X_T[1], RY[0], W_T, H, ['계산 함수', '운영기준'], kind='add', bold_first=False)
box(X_T[2], RY[0], W_T, H, ['WIOS 모형', '시나리오'], kind='add', bold_first=False)
line(X_OP + W_OP, MID[0], X_LLM, MID[0])

# 2) 검색 계층
OP_H = RY[2] + H - RY[1]
box(X_OP, RY[1], W_OP, H, ['운영자 인터페이스', '질문·조건 입력'], kind='plain')
box(X_LLM, RY[1], W_LLM, H, ['도메인 특화 LLM', '질문 해석', '필요 정보 식별'])
box(X_PLAN, RY[1], W_PLAN, H, ['실행계획', '후보 구성'], kind='add')
box(X_HAR, RY[1], W_HAR, OP_H,
    ['Agent Harness', '자료·입력·권한·조건 검증', '→ 승인된 Action 실행', '출력 검증·호출한도', '실행 기록'], kind='add', sz=1000)
rect(X_T[0] - 45000, RY[1] - 45000, T_END - X_T[0] + 90000, H + 90000, 'FFFFFF')
box(X_T[0], RY[1], W_T, H, ['검색·조회', '검색 Agent', '조회 Tool'])
box(X_T[1], RY[1], W_T, H, ['계산·비교', '계산 Tool', '비교 Agent'], kind='add')
box(X_T[2], RY[1], W_T, H, ['모의실행', 'WIOS Adapter'], kind='add')
line(X_OP + W_OP, MID[1], X_LLM, MID[1])
line(X_LLM + W_LLM, MID[1], X_PLAN, MID[1])
line(X_PLAN + W_PLAN, MID[1], X_HAR, MID[1])
line(X_HAR + W_HAR, MID[1], X_T[0] - 45000, MID[1])
for x in (X_LLM + W_LLM // 2, X_PLAN + W_PLAN // 2):        # KG ↔ LLM
    line(x, RY[0] + H, x, RY[1], head=False)
for x in X_T:                                               # Tool ↔ 자료
    line(x + W_T // 2, RY[0] + H, x + W_T // 2, RY[1] - 45000, head=False)

# 3) 응답 계층
box(X_OP, RY[2], W_OP, H, ['운영자 인터페이스', '근거·결과 확인'], kind='plain')
box(X_PLAN, RY[2], W_PLAN, H, ['검증된 결과', '근거·실행 기록'], kind='add')
box(X_LLM, RY[2], W_LLM, H, ['근거 기반 응답', '출처 번호 포함'])
box(X_T[0], RY[2], W_T, H, ['확인 요청', '또는 보류'], kind='add')
line(X_HAR, MID[2], X_PLAN + W_PLAN, MID[2])
line(X_PLAN, MID[2], X_LLM + W_LLM, MID[2])
line(X_LLM, MID[2], X_OP + W_OP, MID[2])
line(X_HAR + W_HAR, MID[2], X_T[0], MID[2])

# 범례
LX, LW, LH = X_T[1], T_END - X_T[1], 300000
rect(LX, RY[2], LW, LH, BASE, BASE_LN)
text(LX, RY[2], LW, LH, ['본 용역에서 제시한 구성'], bold_first=False)
rect(LX, RY[2] + H - LH, LW, LH, ADD, ADD_LN, 12700)
text(LX, RY[2] + H - LH, LW, LH, ['후속 연구개발에서 추가하는 구성'], bold_first=False)

# 머리 띠 문장
head = [s for s in slide.shapes if s.shape_id == 1604][0]
r = head.text_frame.paragraphs[0].runs
r[0].text = '본 용역의 통합 파이프라인(안) 위에 KG 기반 Context Engineering과 Agent Harness, 계산·모의실행 Tool을 더한 구조'
for x in r[1:]:
    x.text = ''

prs.core_properties.last_modified_by = ''
prs.core_properties.author = ''
prs.save(DST)
