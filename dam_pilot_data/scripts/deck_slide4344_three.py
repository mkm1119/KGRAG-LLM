"""최종보고회 발표자료 43·44쪽을 세 묶음으로 나누어 그린다.

사용: /usr/bin/python3.13 -I deck_slide4344_three.py <입력.pptx> <출력.pptx>
세 묶음: 과업 1·2의 통합 파이프라인(안) / 과업 3·4의 sLLM 적용방안(안) / 후속 연구개발에서 추가하는 구성.
43쪽은 틀(제목, 머리 띠, 그림 제목, 아래 설명)을 두고 그림 도형만 바꾼다.
44쪽은 단계 아래 칸을 같은 세 묶음(과 재귀 학습)으로 다시 그린다.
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


# ── 43쪽 배치: 세 묶음(세로) × 세 계층(가로) ──
BX, BW = 603504, 10981944
HY, HH = 2112264, 260000
BY = [2422264, 3162264, 4792264]
BH = [700000, 1590000, 700000]
H = 580000
HT = 740000                                     # 검색 계층 윗줄(해석·계획·검증)
B1 = BY[0] + 60000
T2 = BY[1] + 70000
BUS = T2 + HT + 70000
U2 = T2 + HT + 140000                           # 검색 계층 아랫줄(Tool)
B3 = BY[2] + 60000

X_A, W_A = 1260000, 1120000
X_B, W_B = 2450000, 1230000
X_C, W_C = 3750000, 1120000
DIV1 = 4950000
X_D, W_D = 5030000, 1200000
X_E, W_E = 6300000, 1150000
DIV2 = 7530000
X_F, W_F = 7610000, 1150000
X_G, W_G = 8830000, 1060000
X_H, W_H = 9960000, 1550000
RIGHT = BX + BW

# 묶음 이름
for x0, x1, t, fill, ln in [(BX, DIV1 - 40000, '과업 1·2의 통합 파이프라인(안)', BASE, BASE_LN),
                            (DIV1 + 40000, DIV2 - 40000, '과업 3·4의 sLLM 적용방안(안)', AI, AI_LN),
                            (DIV2 + 40000, RIGHT, '후속 연구개발에서 추가하는 구성', ADD, ADD_LN)]:
    rect(x0, HY, x1 - x0, HH, fill, ln)
    text(x0, HY, x1 - x0, HH, [t], sz=1050)

for y, h, name in zip(BY, BH, ['지식기반 계층', '검색 계층', '응답 계층']):
    rect(BX, y, BW, h, 'F6F8FB')
    text(BX + 10000, y, 630000, h, name.split(), bold_all=True, color='003B71', sz=1000, sub=1000)
for d in (DIV1, DIV2):
    line(d, BY[0], d, BY[2] + BH[2], head=False, dash=True)

# 1) 지식기반 계층
box(X_A, B1, W_A, H, ['지식기반 구성', '원자료 수집', '전처리'])
box(X_B, B1, W_B, H, ['문서·관측', '예측자료'], bold_first=False)
box(X_C, B1, W_C, H, ['댐 운영 KG', '변수·요구정보', '근거 연결'])
box(X_E, B1, W_E, H, ['계산 함수', '운영기준'], kind='ai', bold_first=False)
box(X_F, B1, W_F, H, ['KG Action', '입력 의존관계'], kind='add', bold_first=False)
box(X_G, B1, W_G, H, ['WIOS 모형', '시나리오'], kind='add', bold_first=False)
line(X_A + W_A, B1 + H // 2, X_B, B1 + H // 2)

# 2) 검색 계층: 윗줄
M2 = T2 + HT // 2
box(X_A, T2, W_A, HT, ['운영자', '인터페이스', '질문·조건 입력'], kind='plain', nb=2)
box(X_D, T2, X_E + W_E - X_D, HT, ['도메인 특화 LLM', '질문 해석·필요 정보 식별'], kind='ai')
box(X_F, T2, W_F, HT, ['KG 기반', 'Context', 'Engineering', '실행계획 후보 구성'], kind='add', nb=3, sz=1000, sub=950)
box(X_H, T2, W_H, HT,
    ['Agent Harness', '자료·입력·권한·조건 검증', '→ 승인된 Action 실행', '출력 검증·호출한도', '실행 기록'], kind='add', sz=1050, sub=850)
line(X_A + W_A, M2, X_D, M2)
line(X_E + W_E, M2, X_F, M2)
line(X_F + W_F, M2, X_H, M2)
line(X_F + W_F // 2, B1 + H, X_F + W_F // 2, T2, head=False)   # KG Action — Context Engineering

# 2) 검색 계층: 아랫줄(Harness가 승인한 실행)
box(X_B, U2, W_B, H, ['검색·조회', '검색 Agent', '조회 Tool'])
box(X_D, U2, W_D, H, ['확인 요청', '또는 보류'], kind='ai')
box(X_E, U2, W_E, H, ['계산·비교', '계산 Tool', '비교 Agent'], kind='ai')
box(X_G, U2, W_G, H, ['모의실행', 'WIOS Adapter'], kind='add')
XS = X_H + 400000
line(XS, T2 + HT, XS, BUS, head=False)
line(X_B + W_B // 2, BUS, XS, BUS, head=False)
for x, w in ((X_B, W_B), (X_E, W_E), (X_G, W_G)):
    line(x + w // 2, BUS, x + w // 2, U2)
line(X_D + W_D // 2, BUS, X_D + W_D // 2, U2, dash=True)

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
r[0].text = '과업 1·2의 통합 파이프라인(안)과 과업 3·4의 sLLM 적용방안(안)을 결합하고, 후속 연구개발에서 확장하는 목표 구조'
for x in r[1:]:
    x.text = ''

# ── 44쪽: 위 문장과 단계 아래 칸 ──
s44 = prs.slides[43]
by = {s.shape_id: s for s in s44.shapes}
r = by[1630].text_frame.paragraphs[0].runs
old = ''.join(x.text for x in r)
if '통합 파이프라인(안)에서 출발하여' in old:
    r[0].text = old.replace('통합 파이프라인(안)에서 출발하여', '통합 파이프라인(안)과 sLLM 적용방안(안)에서 출발하여')
    for x in r[1:]:
        x.text = ''
ys = [s.top for s in s44.shapes if s.shape_id >= 4000]
Y, CH = (min(ys) if ys else by[14].top + by[14].height + 10000), 500000
for s in list(s44.shapes):
    if s.shape_id >= 4000:
        s._element.getparent().remove(s._element)
note = by[1653]._element                          # 이후 도형은 그림 제목 앞에 넣는다
_id[0] = 4100
CELLS = [(800000, ['과업 1·2', '파이프라인(안)'], BASE, BASE_LN),
         (760000, ['과업 3·4', 'sLLM', '적용방안(안)'], AI, AI_LN),
         (820000, ['Harness', 'KG Action', 'WIOS 연계'], ADD, ADD_LN),
         (420000, ['재귀', '학습'], 'E4E4E4', '5B6B82')]
GAP = 70000
TOTAL = sum(c[0] for c in CELLS) + GAP * (len(CELLS) - 1)
ON = {1632: 2, 1634: 3, 1636: 4}                  # 단계별로 채우는 칸 수
for sid, k in ON.items():
    x = by[sid].left + (by[sid].width - TOTAL) // 2
    for j, (w, lines, fill, ln) in enumerate(CELLS):
        on = j < k
        if j:
            text(x, Y, GAP, CH, ['+'], color='5B6B82' if on else 'B0B0B0', sz=900)
            x += GAP
        rect(x, Y, w, CH, fill if on else 'FFFFFF', ln if on else 'B0B0B0', 12700 if on else 9525, dash=not on)
        text(x, Y, w, CH, lines, bold_all=on, bold_first=False, color='2B2B2B' if on else 'A0A0A0', sz=850, sub=850)
        x += w

prs.core_properties.last_modified_by = ''
prs.core_properties.author = ''
prs.save(DST)
