"""최종보고회 발표자료 43쪽(목표 시스템 구조)을 두 묶음으로 그린다.

사용: /usr/bin/python3.13 -I deck_slide43_pipeline_ext.py <입력.pptx> <출력.pptx>
왼쪽은 본 용역에서 제시한 통합 파이프라인(안)(과업 1~4의 제안을 모두 포함), 오른쪽은 후속 연구개발에서 확장하는 구성.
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
AI, AI_LN = 'E6F1E0', '6E9B5A'          # 과업 3·4에서 제시한 구성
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


def text(x, y, w, h, lines, algn='ctr', anchor='ctr', bold_first=True, color='2B2B2B', sz=1100, sub=1000, bold_all=False, nb=1):
    ps = ''
    for i, t in enumerate(lines):
        ps += (f'<a:p><a:pPr algn="{algn}"><a:lnSpc><a:spcPct val="110000"/></a:lnSpc><a:buNone/></a:pPr>'
               f'{run(t, bold_all or (bold_first and i < nb), color, sz if (i < nb and bold_first) else min(sz, sub))}</a:p>')
    put(f'<p:sp {NS}><p:nvSpPr><p:cNvPr id="{nid()}" name="Text"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
        f'<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
        f'<p:txBody><a:bodyPr wrap="square" lIns="18288" tIns="0" rIns="18288" bIns="0" rtlCol="0" anchor="{anchor}">'
        f'<a:noAutofit/></a:bodyPr><a:lstStyle/>{ps}</p:txBody></p:sp>')


def box(x, y, w, h, lines, kind='base', **kw):
    fill, ln, lw = {'base': (BASE, BASE_LN, 9525), 'add': (ADD, ADD_LN, 12700), 'ai': (AI, AI_LN, 9525),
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


# ── 배치: 왼쪽 = 통합 파이프라인(안), 오른쪽 = 후속 확장 / 가로는 세 계층 ──
BX, BW = 603504, 10981944
HY, HH = 2112264, 260000
BY = [2422264, 3162264, 4792264]
BH = [700000, 1590000, 700000]
H = 580000
HT = 740000                                     # 검색 계층 윗줄(해석 → 계획 → 검증)
B1 = BY[0] + 60000
T2 = BY[1] + 70000
BUS = T2 + HT + 70000
U2 = T2 + HT + 140000                           # 검색 계층 아랫줄(Harness가 승인한 실행)
B3 = BY[2] + 60000

X_A, W_A = 1260000, 1120000                     # 지식기반 구성 / 운영자 인터페이스
X_B, W_B = 2450000, 1230000                     # 문서·관측·예측자료 / 검색·조회
X_C, W_C = 3750000, 1120000                     # 댐 운영 KG / 근거 기반 응답
X_D, W_D = 5030000, 1200000                     # 계산 함수 / 도메인 특화 LLM / 계산·비교
X_E, W_E = 6300000, 1150000                     # 확인 요청 또는 보류
DIV = 7530000
X_F, W_F = 7610000, 1150000                     # KG Action / Context Engineering
X_G, W_G = 8830000, 1060000                     # WIOS 모형 / 모의실행
X_H, W_H = 9960000, 1550000                     # Agent Harness / 검증된 결과
RIGHT = BX + BW

rect(BX, HY, DIV - 40000 - BX, HH, BASE, BASE_LN)
text(BX, HY, DIV - 40000 - BX, HH, ['본 용역에서 제시한 통합 파이프라인(안)'])
rect(DIV + 40000, HY, RIGHT - DIV - 40000, HH, ADD, ADD_LN, 12700)
text(DIV + 40000, HY, RIGHT - DIV - 40000, HH, ['후속 연구개발에서 확장하는 구성'])

for y, h, name in zip(BY, BH, ['지식기반 계층', '검색 계층', '응답 계층']):
    rect(BX, y, BW, h, 'F6F8FB')
    text(BX + 10000, y, 630000, h, name.split(), bold_all=True, color='003B71', sz=1000, sub=1000)
line(DIV, BY[0], DIV, BY[2] + BH[2], head=False, dash=True)

# 1) 지식기반 계층
box(X_A, B1, W_A, H, ['지식기반 구성', '원자료 수집', '전처리'])
box(X_B, B1, W_B, H, ['문서·관측', '예측자료'], bold_first=False)
box(X_C, B1, W_C, H, ['댐 운영 KG', '변수·요구정보', '근거 연결'])
box(X_D, B1, W_D, H, ['계산 함수', '운영기준'], bold_first=False)
box(X_F, B1, W_F, H, ['KG Action', '입력 의존관계'], kind='add', bold_first=False)
box(X_G, B1, W_G, H, ['WIOS 모형', '시나리오'], kind='add', bold_first=False)
line(X_A + W_A, B1 + H // 2, X_B, B1 + H // 2)

# 2) 검색 계층: 윗줄
M2 = T2 + HT // 2
box(X_A, T2, W_A, HT, ['운영자', '인터페이스', '질문·조건 입력'], kind='plain', nb=2)
box(X_D, T2, X_E + W_E - X_D, HT, ['도메인 특화 LLM', '질문 해석·필요 정보 식별'])
box(X_F, T2, W_F, HT, ['KG 기반', 'Context', 'Engineering', '실행계획 후보 구성'], kind='add', nb=3, sz=1000, sub=950)
box(X_H, T2, W_H, HT,
    ['Agent Harness', '자료·입력·권한·조건 검증', '→ 승인된 Action 실행', '출력 검증·호출한도', '실행 기록'], kind='add', sz=1000, sub=850)
line(X_A + W_A, M2, X_D, M2)
line(X_E + W_E, M2, X_F, M2)
line(X_F + W_F, M2, X_H, M2)
line(X_F + W_F // 2, B1 + H, X_F + W_F // 2, T2, head=False)   # KG Action — Context Engineering

# 2) 검색 계층: 아랫줄
box(X_B, U2, W_B, H, ['검색·조회', '검색 Agent', '조회 Tool'])
box(X_D, U2, W_D, H, ['계산·비교', '계산 Tool', '비교 Agent'])
box(X_E, U2, W_E, H, ['확인 요청', '또는 보류'])
box(X_G, U2, W_G, H, ['모의실행', 'WIOS Adapter'], kind='add')
XS = X_H + 400000
line(XS, T2 + HT, XS, BUS, head=False)
line(X_B + W_B // 2, BUS, XS, BUS, head=False)
for x, w in ((X_B, W_B), (X_D, W_D), (X_G, W_G)):
    line(x + w // 2, BUS, x + w // 2, U2)
line(X_E + W_E // 2, BUS, X_E + W_E // 2, U2, dash=True)

# 3) 응답 계층
M3 = B3 + H // 2
box(X_A, B3, W_A, H, ['운영자', '인터페이스', '근거·결과 확인'], kind='plain', nb=2)
box(X_C, B3, W_C, H, ['근거 기반 응답', '출처 번호 포함'], sz=1050)
box(X_H, B3, W_H, H, ['검증된 결과', '근거·실행 기록'], kind='add')
XR = X_H + 1150000
line(XR, T2 + HT, XR, B3)
line(X_H, M3, X_C + W_C, M3)
line(X_C, M3, X_A + W_A, M3)

# 머리 띠 문장
head = [s for s in slide.shapes if s.shape_id == 1604][0]
r = head.text_frame.paragraphs[0].runs
r[0].text = '본 용역의 통합 파이프라인(안)을 KG 기반 Context Engineering, Agent Harness, 모의실행 Tool로 확장한 구조'
for x in r[1:]:
    x.text = ''

prs.core_properties.last_modified_by = ''
prs.core_properties.author = ''
prs.save(DST)
