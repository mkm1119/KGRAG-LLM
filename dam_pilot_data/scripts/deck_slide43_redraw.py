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


def text(x, y, w, h, lines, algn='ctr', anchor='ctr', bold_first=True, color='2B2B2B', sz=1100, sub=1000, bold_all=False):
    ps = ''
    for i, t in enumerate(lines):
        ps += (f'<a:p><a:pPr algn="{algn}"><a:lnSpc><a:spcPct val="110000"/></a:lnSpc><a:buNone/></a:pPr>'
               f'{run(t, bold_all or (bold_first and i == 0), color, sz if (i == 0 and bold_first) else min(sz, sub))}</a:p>')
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


# ── 배치: 왼쪽 = 본 용역에서 제시한 구성, 오른쪽 = 후속 연구개발에서 추가하는 구성 ──
BX, BW = 603504, 10981944
DIV = 5540000                                   # 좌우 경계
HY, HH = 2112264, 260000                        # 위쪽 구분 띠
BH = [890000, 1380000, 720000]
BY = [2422264, 2422264 + 890000 + 40000, 2422264 + 890000 + 1380000 + 80000]
H1 = H2 = H3 = 580000
B1 = BY[0] + 250000                             # 지식기반 계층 상자(위에 묶음 이름 자리)
T2 = BY[1] + 70000                              # 검색 계층 윗줄
U2 = T2 + H2 + 80000                            # 검색 계층 아랫줄
B3 = BY[2] + 70000                              # 응답 계층 상자

X_A, W_A = 1440000, 1290000                     # 지식기반 구성 / 운영자 인터페이스
X_B, W_B = 2790000, 1300000                     # 문서·관측·예측자료 / 검색·조회
X_C, W_C = 4200000, 1250000                     # 댐 운영 KG / 도메인 특화 LLM
X_D, W_D = 5640000, 1250000                     # Action / 실행계획
X_E, W_E = 7020000, 1700000                     # Agent Harness
X_F, W_F = 8850000, 1280000                     # 계산·비교
X_G, W_G = 10230000, 1230000                    # 모의실행

# 위쪽 구분 띠
rect(BX, HY, DIV - 40000 - BX, HH, BASE, BASE_LN)
text(BX, HY, DIV - 40000 - BX, HH, ['본 용역에서 제시한 통합 파이프라인(안)'])
rect(DIV + 40000, HY, BX + BW - DIV - 40000, HH, ADD, ADD_LN, 12700)
text(DIV + 40000, HY, BX + BW - DIV - 40000, HH, ['후속 연구개발에서 확장하는 구성'])

# 세 계층
for y, h, name in zip(BY, BH, ['지식기반 계층', '검색 계층', '응답 계층']):
    rect(BX, y, BW, h, 'F6F8FB')
    text(BX + 30000, y, 820000, h, name.split(), bold_all=True, color='003B71', sub=1100)
line(DIV, BY[0], DIV, BY[2] + BH[2], head=False, dash=True)

# KG 기반 Context Engineering 묶음
CX, CY = X_C - 60000, BY[0] + 15000
rect(CX, CY, X_D + W_D + 60000 - CX, T2 + H2 + 25000 - CY, None, ADD_LN, 15875, dash=True)
text(X_C, BY[0] + 30000, X_D + W_D - X_C, 205911, ['KG 기반 Context Engineering'], color='7A5A12')

# 1) 지식기반 계층
box(X_A, B1, W_A, H1, ['지식기반 구성', '원자료 수집', '전처리'])
box(X_B, B1, W_B, H1, ['문서·관측·예측자료'], bold_first=False)
box(X_C, B1, W_C, H1, ['댐 운영 KG', '변수·요구정보', '근거 연결'])
box(X_D, B1, W_D, H1, ['Action', '입력 의존관계'], kind='add', bold_first=False)
box(X_F, B1, W_F, H1, ['계산 함수', '운영기준'], kind='add', bold_first=False)
box(X_G, B1, W_G, H1, ['WIOS 모형', '시나리오'], kind='add', bold_first=False)
line(X_A + W_A, B1 + H1 // 2, X_B, B1 + H1 // 2)
line(X_C + W_C, B1 + H1 // 2, X_D, B1 + H1 // 2, head=False)

# 2) 검색 계층
M2, N2 = T2 + H2 // 2, U2 + H2 // 2
box(X_A, T2, W_A, H2, ['운영자 인터페이스', '질문·조건 입력'], kind='plain')
box(X_C, T2, W_C, H2, ['도메인 특화 LLM', '질문 해석', '필요 정보 식별'])
box(X_B, U2, W_B, H2, ['검색·조회', '검색 Agent', '조회 Tool'])
box(X_D, T2, W_D, H2, ['실행계획', '후보 구성'], kind='add')
box(X_E, T2, W_E, U2 + H2 - T2,
    ['Agent Harness', '자료·입력·권한·조건 검증', '→ 승인된 Action 실행', '출력 검증·호출한도', '실행 기록'], kind='add')
box(X_F, T2, W_F, H2, ['계산·비교', '계산 Tool', '비교 Agent'], kind='add')
box(X_G, T2, W_G, H2, ['모의실행', 'WIOS Adapter'], kind='add')
box(X_F, U2, W_F, H2, ['확인 요청', '또는 보류'], kind='add')
line(X_A + W_A, M2, X_C, M2)
line(X_C + W_C, M2, X_D, M2)
line(X_D + W_D, M2, X_E, M2)
line(X_E + W_E, M2, X_F, M2)
line(X_F + W_F, M2, X_G, M2, head=False)
line(X_E, N2, X_B + W_B, N2)                                # Harness → 검색·조회
line(X_E + W_E, N2, X_F, N2)                                # Harness → 확인 요청
line(X_B + W_B // 2, B1 + H1, X_B + W_B // 2, U2, head=False)
for x in (X_C + W_C // 2, X_D + W_D // 2, X_F + W_F // 2, X_G + W_G // 2):
    line(x, B1 + H1, x, T2, head=False)

# 3) 응답 계층
M3 = B3 + H3 // 2
box(X_A, B3, W_A, H3, ['운영자 인터페이스', '근거·결과 확인'], kind='plain')
box(X_C, B3, W_C, H3, ['근거 기반 응답', '출처 번호 포함'])
box(X_E, B3, W_E, H3, ['검증된 결과', '근거·실행 기록'], kind='add')
line(X_E + W_E // 2, U2 + H2, X_E + W_E // 2, B3)
line(X_E, M3, X_C + W_C, M3)
line(X_C, M3, X_A + W_A, M3)

# 머리 띠 문장
head = [s for s in slide.shapes if s.shape_id == 1604][0]
r = head.text_frame.paragraphs[0].runs
r[0].text = '본 용역의 통합 파이프라인(안)을 KG 기반 Context Engineering, Agent Harness, 계산·모의실행 Tool로 확장한 구조'
for x in r[1:]:
    x.text = ''

prs.core_properties.last_modified_by = ''
prs.core_properties.author = ''
prs.save(DST)
