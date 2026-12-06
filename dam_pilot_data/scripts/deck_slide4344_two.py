"""최종보고회 발표자료 43·44쪽을 두 묶음(과업 1·2, 과업 3·4)과 제시/확장 구분으로 그린다.

사용: /usr/bin/python3.13 -I deck_slide4344_two.py <입력.pptx> <출력.pptx>
색은 어느 과업에서 나왔는지(파란색 = 과업 1·2, 초록색 = 과업 3·4),
테두리는 본 용역에서 (안)으로 제시했는지(실선) 후속 연구개발에서 확장하는지(점선)를 나타낸다.
43쪽은 틀을 두고 그림 도형만 바꾸고, 44쪽은 단계 아래 칸을 같은 구분으로 다시 그린다.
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


BASE_X, AI_X = 'F4F7FC', 'F5FAF2'            # 확장 구성의 옅은 채움
BASE_XL, AI_XL = '2F5597', '548235'


def xbox(x, y, w, h, lines, kind, **kw):
    """후속 연구개발에서 확장하는 구성: 옅은 채움과 점선 테두리."""
    fill, ln = {'base': (BASE_X, BASE_XL), 'ai': (AI_X, AI_XL)}[kind]
    rect(x, y, w, h, fill, ln, 15875, dash=True)
    text(x, y, w, h, lines, **kw)


# ── 43쪽 배치: 두 묶음(세로) × 세 계층(가로) ──
BX, BW = 603504, 10981944
HY, HH = 2112264, 260000
BY = [2422264, 3162264, 4792264]
BH = [700000, 1590000, 700000]
H = 580000
HT = 740000
B1 = BY[0] + 60000
T2 = BY[1] + 70000
BUS = T2 + HT + 70000
U2 = T2 + HT + 140000
B3 = BY[2] + 60000

X_A, W_A = 1260000, 1120000                     # 지식기반 구성 / 운영자 인터페이스
X_B, W_B = 2450000, 1230000                     # 문서·관측·예측자료 / 검색·조회
X_C, W_C = 3750000, 1120000                     # 댐 운영 KG / 근거 기반 응답
X_D, W_D = 4940000, 1150000                     # KG Action
X_E, W_E = 6160000, 1060000                     # WIOS 모형 / 모의실행
DIV = 7300000
X_F, W_F = 7380000, 1200000                     # 계산 함수 / 도메인 특화 LLM / 계산·비교
X_G, W_G = 8650000, 1150000                     # Context Engineering / 확인 요청 또는 보류
X_H, W_H = 9870000, 1550000                     # Agent Harness / 검증된 결과
RIGHT = BX + BW

rect(BX, HY, DIV - 40000 - BX, HH, BASE, BASE_LN)
text(BX, HY, DIV - 40000 - BX, HH, ['과업 1·2의 통합 파이프라인(안)'])
rect(DIV + 40000, HY, RIGHT - DIV - 40000, HH, AI, AI_LN)
text(DIV + 40000, HY, RIGHT - DIV - 40000, HH, ['과업 3·4의 sLLM 적용방안(안)'])

for y, h, name in zip(BY, BH, ['지식기반 계층', '검색 계층', '응답 계층']):
    rect(BX, y, BW, h, 'F6F8FB')
    text(BX + 10000, y, 630000, h, name.split(), bold_all=True, color='003B71', sz=1000, sub=1000)
line(DIV, BY[0], DIV, BY[2] + BH[2], head=False, dash=True)

# 1) 지식기반 계층
M1 = B1 + H // 2
box(X_A, B1, W_A, H, ['지식기반 구성', '원자료 수집', '전처리'])
box(X_B, B1, W_B, H, ['문서·관측', '예측자료'], bold_first=False)
box(X_C, B1, W_C, H, ['댐 운영 KG', '변수·요구정보', '근거 연결'])
xbox(X_D, B1, W_D, H, ['KG Action', '입력 의존관계'], 'base')
xbox(X_E, B1, W_E, H, ['WIOS 모형', '시나리오'], 'base', bold_first=False)
box(X_F, B1, W_F, H, ['계산 함수', '운영기준'], kind='ai', bold_first=False)
line(X_A + W_A, M1, X_B, M1)
line(X_C + W_C, M1, X_D, M1, head=False)
# 범례(오른쪽 위 빈자리)
LX, LW, LH = X_G, 300000, 190000
rect(LX, B1 + 60000, LW, LH, 'E9E9E9', '5B6B82')
text(LX + LW + 50000, B1 + 60000, 2400000, LH, ['본 용역에서 (안)으로 제시'], algn='l', bold_first=False)
rect(LX, B1 + H - 60000 - LH, LW, LH, 'FAFAFA', '5B6B82', 15875, dash=True)
text(LX + LW + 50000, B1 + H - 60000 - LH, 2400000, LH, ['후속 연구개발에서 확장'], algn='l', bold_first=False)

# 2) 검색 계층: 윗줄(해석 → 계획 → 검증)
M2 = T2 + HT // 2
box(X_A, T2, W_A, HT, ['운영자', '인터페이스', '질문·조건 입력'], kind='plain', nb=2)
box(X_F, T2, W_F, HT, ['도메인 특화 LLM', '질문 해석', '필요 정보 식별'], kind='ai', sz=1050)
xbox(X_G, T2, W_G, HT, ['KG 기반', 'Context', 'Engineering', '실행계획 후보 구성'], 'ai', nb=3, sz=1000, sub=950)
xbox(X_H, T2, W_H, HT,
     ['Agent Harness', '자료·입력·권한·조건 검증', '→ 승인된 Action 실행', '출력 검증·호출한도', '실행 기록'], 'ai', sz=1000, sub=800)
line(X_A + W_A, M2, X_F, M2)
line(X_F + W_F, M2, X_G, M2)
line(X_G + W_G, M2, X_H, M2)

# 2) 검색 계층: 아랫줄(Harness가 승인한 실행)
box(X_B, U2, W_B, H, ['검색·조회', '검색 Agent', '조회 Tool'])
xbox(X_E, U2, W_E, H, ['모의실행', 'WIOS Adapter'], 'base')
box(X_F, U2, W_F, H, ['계산·비교', '계산 Tool', '비교 Agent'], kind='ai')
box(X_G, U2, W_G, H, ['확인 요청', '또는 보류'], kind='ai')
XS = X_H + 400000
line(XS, T2 + HT, XS, BUS, head=False)
line(X_B + W_B // 2, BUS, XS, BUS, head=False)
for x, w in ((X_B, W_B), (X_E, W_E), (X_F, W_F)):
    line(x + w // 2, BUS, x + w // 2, U2)
line(X_G + W_G // 2, BUS, X_G + W_G // 2, U2, dash=True)

# 3) 응답 계층
M3 = B3 + H // 2
box(X_A, B3, W_A, H, ['운영자', '인터페이스', '근거·결과 확인'], kind='plain', nb=2)
box(X_C, B3, W_C, H, ['근거 기반 응답', '출처 번호 포함'], sz=1050)
xbox(X_H, B3, W_H, H, ['검증된 결과', '근거·실행 기록'], 'ai')
XR = X_H + 1150000
line(XR, T2 + HT, XR, B3)
line(X_H, M3, X_C + W_C, M3)
line(X_C, M3, X_A + W_A, M3)

# 머리 띠 문장
head = [s for s in slide.shapes if s.shape_id == 1604][0]
r = head.text_frame.paragraphs[0].runs
r[0].text = '과업 1·2의 통합 파이프라인(안)과 과업 3·4의 sLLM 적용방안(안)을 결합하고, 후속 연구개발에서 확장하는 목표 구조'
for x in r[1:]:
    x.text = ''

# ── 44쪽 ──
from pptx.dml.color import RGBColor
s44 = prs.slides[43]
by = {s.shape_id: s for s in s44.shapes}
r = by[1630].text_frame.paragraphs[0].runs
old = ''.join(x.text for x in r)
if '통합 파이프라인(안)에서 출발하여' in old:
    r[0].text = old.replace('통합 파이프라인(안)에서 출발하여', '통합 파이프라인(안)과 sLLM 적용방안(안)에서 출발하여')
    for x in r[1:]:
        x.text = ''
by[1634].fill.solid()                               # 2단계 머리 색을 처음 색으로
by[1634].fill.fore_color.rgb = RGBColor(0xEA, 0xF3, 0xE6)
by[1634].line.color.rgb = RGBColor(0x5B, 0x6B, 0x82)
ys = [s.top for s in s44.shapes if s.shape_id >= 4000]
Y, CH = (min(ys) if ys else by[14].top + by[14].height + 10000), 500000
for s in list(s44.shapes):
    if s.shape_id >= 4000:
        s._element.getparent().remove(s._element)
note = by[1653]._element
_id[0] = 4100
# (너비, 글, 채움, 테두리, 점선 여부, 채우기 시작 단계)
CELLS = [(800000, ['과업 1·2', '파이프라인(안)'], BASE, BASE_LN, False, 1),
         (600000, ['과업 3·4', 'sLLM (안)'], AI, AI_LN, False, 1),
         (540000, ['KG Action', 'WIOS'], BASE_X, BASE_XL, True, 2),
         (540000, ['Harness', '실행계획'], AI_X, AI_XL, True, 2),
         (330000, ['재귀', '학습'], AI_X, AI_XL, True, 3)]
GAP = 55000
TOTAL = sum(c[0] for c in CELLS) + GAP * (len(CELLS) - 1)
for stage, sid in enumerate((1632, 1634, 1636), start=1):
    x = by[sid].left + (by[sid].width - TOTAL) // 2
    for j, (w, lines, fill, ln, dashed, start) in enumerate(CELLS):
        on = stage >= start
        if j:
            text(x, Y, GAP, CH, ['+'], color='5B6B82' if on else 'C8C8C8', sz=800)
            x += GAP
        if on:
            rect(x, Y, w, CH, fill, ln, 15875 if dashed else 12700, dash=dashed)
        else:
            rect(x, Y, w, CH, 'FFFFFF', 'D0D0D0', 6350)
        text(x, Y, w, CH, lines, bold_all=on, bold_first=False, color='2B2B2B' if on else 'B8B8B8', sz=800, sub=800)
        x += w

prs.core_properties.last_modified_by = ''
prs.core_properties.author = ''
prs.save(DST)
