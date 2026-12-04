#!/usr/bin/env python3
"""랩미팅 9판 그림: 문헌 세 편과 본 연구의 검증 방식을 그림으로 그린다(m1 Kong 외, m2 Zhai 외, m3 Han 외, m4 본 연구).
사용: python3 build_sysval_figs_v9.py <출력 폴더>  →  <폴더>/sysval_v9.html"""
import os, sys, html
OUT = sys.argv[1]; E = html.escape
INK, NAVY, GRN, RED = '#222', '#1f3a5f', '#2e7d32', '#c62828'
o = []
def rect(x, y, w, h, fill='#fff', st='#44546a', rx=8, sw=1.8, dash=None):
    o.append('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s" stroke="%s" stroke-width="%s"%s/>' % (x, y, w, h, rx, fill, st, sw, ' stroke-dasharray="%s"' % dash if dash else ''))
def text(x, y, t, sz=14, fill=INK, anchor='middle', bold=False):
    o.append('<text x="%s" y="%s" font-size="%s" fill="%s" text-anchor="%s"%s>%s</text>' % (x, y, sz, fill, anchor, ' font-weight="bold"' if bold else '', E(t)))
def arrow(x1, y1, x2, y2, col='#44546a', sw=2, dash=None):
    o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s" marker-end="url(#%s)"%s/>' % (x1, y1, x2, y2, col, sw, 'ag' if col == GRN else 'ar', ' stroke-dasharray="%s"' % dash if dash else ''))
def cyl(x, y, w, h, fill, t1, t2=None):
    o.append('<path d="M%s,%s v%s a%s,10 0 0 0 %s,0 v-%s" fill="%s" stroke="#44546a" stroke-width="1.8"/>' % (x, y + 10, h - 20, w / 2, w, h - 20, fill))
    o.append('<ellipse cx="%s" cy="%s" rx="%s" ry="10" fill="%s" stroke="#44546a" stroke-width="1.8"/>' % (x + w / 2, y + 10, w / 2, fill))
    text(x + w / 2, y + h / 2 + (2 if t2 else 8), t1, 14, NAVY, bold=True)
    if t2: text(x + w / 2, y + h / 2 + 22, t2, 12)
def card(x, y, w, h, fill, t1, t2=None, st='#44546a'):
    rect(x, y, w, h, fill, st)
    text(x + w / 2, y + (h / 2 + 5 if not t2 else h / 2 - 3), t1, 14, NAVY, bold=True)
    if t2: text(x + w / 2, y + h / 2 + 16, t2, 12)
def person(x, y, t):
    o.append('<circle cx="%s" cy="%s" r="9" fill="#f6e9ef" stroke="#44546a" stroke-width="1.6"/><path d="M%s,%s q16,-22 32,0 z" fill="#f6e9ef" stroke="#44546a" stroke-width="1.6"/>' % (x, y, x - 16, y + 30))
    text(x, y + 46, t, 12)


DIVS = []
def flush(fid, W, H):
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d"><defs>'
           '<marker id="ar" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#44546a"/></marker>'
           '<marker id="ag" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#2e7d32"/></marker></defs>'
           '<rect width="%d" height="%d" fill="#fff"/>%s</svg>') % (W, H, W, H, W, H, ''.join(o))
    DIVS.append("<div id='%s' style='width:%dpx'>%s</div>" % (fid, W, svg)); del o[:]
def doc(x, y, w=34, h=42, fill='#fff'):
    o.append('<path d="M%s,%s h%s l10,10 v%s h-%s z" fill="%s" stroke="#44546a" stroke-width="1.6"/>' % (x, y, w - 10, h - 10, w, fill))
    for k in range(3): o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#9aa3b2" stroke-width="1.5"/>' % (x + 6, y + 16 + k * 8, x + w - 6, y + 16 + k * 8))
def chip(x, y, w, h, t, fill='#fff', sz=12.5, st='#44546a', col=INK, bold=False):
    rect(x, y, w, h, fill, st, 6); text(x + w / 2, y + h / 2 + sz * .36, t, sz, col, bold=bold)
def mo(x, y, r=9): o.append('<circle cx="%s" cy="%s" r="%s" fill="none" stroke="%s" stroke-width="2.6"/>' % (x, y, r, GRN))
def mx(x, y, r=8): o.append('<path d="M%s,%s l%s,%s M%s,%s l%s,-%s" stroke="%s" stroke-width="3" fill="none"/>' % (x - r, y - r, 2 * r, 2 * r, x - r, y + r, 2 * r, 2 * r, RED))
def bars(x, y, items, sc, step=24, lw=170):
    for k, (t, v, hi) in enumerate(items):
        yy = y + k * step
        text(x + lw - 8, yy + 13, t, 12, INK, 'end', bool(hi)); o.append('<rect x="%s" y="%s" width="%.1f" height="16" rx="3" fill="%s"/>' % (x + lw, yy, v * sc, GRN if hi else '#8a94a6')); text(x + lw + 6 + v * sc, yy + 13, '%.1f' % v, 12, INK, 'start', bool(hi))
def stage(x, y, w, t, c='#eef2f8', sub=None, subc='#44546a'):
    rect(x, y, w, 34, c, rx=6); text(x + w / 2, y + 22, t, 12.5)
    if sub: text(x + w / 2, y + 50, sub, 10.5, subc)
PUR = '#7a4b8a'
W, H = 900, 846
def badge(n, y, t, sub=None):
    o.append('<circle cx="32" cy="%s" r="13" fill="%s"/>' % (y, NAVY)); text(32, y + 5, str(n), 14, '#fff', bold=True)
    text(54, y + 5, t, 15.5, NAVY, 'start', True)
    if sub: text(880, y + 5, sub, 12, '#555', 'end')
def band(y, h): rect(12, y, 876, h, '#fbfbfc', '#c9ced8', 12, 1.2)

# ================= 1. 질문 만들기
band(8, 232); badge(1, 32, '시험에 쓸 질문 500개를 만든다')
rect(28, 58, 164, 54, '#fdf5e2'); text(110, 78, '질문 틀 52개', 13, NAVY, bold=True)
o.append('<rect x="42" y="88" width="44" height="14" rx="3" fill="#fff" stroke="#b08a2e" stroke-dasharray="3 2"/><rect x="104" y="88" width="44" height="14" rx="3" fill="#fff" stroke="#b08a2e" stroke-dasharray="3 2"/>')
text(95, 100, '의', 12); text(164, 100, '는?', 12)
for t, x in [('현장', 34), ('센서', 88), ('기간', 142)]:
    rect(x, 128, 44, 22, '#e9f3e6', rx=11); text(x + 22, 143, t, 12)
arrow(64, 126, 64, 106, GRN, 1.6); arrow(126, 126, 126, 106, GRN, 1.6)
text(110, 170, '빈칸에 자료에 있는', 12); text(110, 186, '현장, 센서 이름을 채움', 12)
arrow(194, 120, 218, 120)
text(552, 66, '질문은 묻는 내용에 따라 다섯 유형이고, 유형마다 100개씩이다', 12.5)
TY = [('기본', '개수, 평균 같은 통계', None), ('공간', '센서의 위치, 거리', '"가장 가까운 둘은?"'), ('시간', '기간, 일별·월별 통계', '"측정 기간은?"'),
      ('이상 여부', '기준값 초과 판정', None), ('이어 묻기', '앞 질문에 이어 물음', '"Delos는?"')]
for k, (a_, b_, c_) in enumerate(TY):
    x = 222 + k * 132; rect(x, 78, 124, 98, '#fff')
    rect(x, 78, 124, 26, '#eef2f8'); text(x + 62, 96, a_, 13.5, NAVY, bold=True)
    text(x + 62, 124, b_, 11.5)
    if c_: text(x + 62, 144, c_, 11, '#7a4b8a')
    text(x + 62, 167, '100개', 12, '#555', bold=True)
rect(222, 188, 652, 36, '#f6e9ef', dash='5 3')
text(548, 211, '500개 가운데 7개는 자료에 답이 없는 질문이다. 이 질문은 시스템이 답을 거절해야 정답이다.', 12)

# ================= 2. 답을 두 가지 길로 구함
band(250, 304); badge(2, 274, '같은 질문의 답을 두 가지 길로 구한다', '기준 답은 시스템을 거치지 않고 따로 계산한다')
rect(28, 330, 150, 44, '#fff'); text(103, 350, '질문 500개', 13.5, NAVY, bold=True); text(103, 366, '(1에서 만든 것)', 11)
cyl(40, 400, 126, 92, '#fdf5e2', '센서 자료', '측정값 약 523만 건')
text(103, 512, '데이터베이스에 저장', 11.5)
# 위 길: 시스템
rect(214, 296, 430, 104, '#f4f5f7', '#9aa3b2', 10, 1.5); text(228, 316, '길 A. 제안 시스템이 답함', 13.5, NAVY, 'start', True)
ST = [('질문 해석', '#f3e9f5', 'LLM'), ('자료 조회', '#eef2f8', '조회문 실행'), ('수치 계산', '#eef2f8', '코드'), ('답 작성', '#f3e9f5', 'LLM')]
for k, (t, c, u) in enumerate(ST):
    x = 228 + k * 104; rect(x, 328, 88, 34, c, rx=6); text(x + 44, 350, t, 12.5); text(x + 44, 380, u, 11, '#7a4b8a' if u == 'LLM' else '#44546a')
    if k < 3: arrow(x + 88, 345, x + 102, 345, sw=1.5)
arrow(178, 345, 212, 345); arrow(166, 420, 212, 372)
card(690, 318, 180, 54, '#eef2f8', '시스템의 답', '수치 또는 이상 여부 판정')
arrow(644, 345, 688, 345)
# 아래 길: 기준 답
rect(214, 412, 430, 142, '#f4faf2', '#9aa3b2', 10, 1.5); text(228, 432, '길 B. 연구자가 조회 코드를 직접 짜서 계산함', 13.5, NAVY, 'start', True)
card(228, 442, 150, 46, '#e9f3e6', '조회 코드 ㉮', 'SQL과 Python')
card(228, 498, 150, 46, '#e9f3e6', '조회 코드 ㉯', '따로 다시 짠 SQL')
arrow(378, 465, 416, 482, GRN); arrow(378, 521, 416, 504, GRN)
o.append('<circle cx="450" cy="493" r="32" fill="#fff" stroke="%s" stroke-width="2"/>' % GRN); text(450, 489, '두 결과가', 11, GRN, bold=True); text(450, 504, '같은가', 11, GRN, bold=True)
text(560, 478, '489개는 같음', 12.5, GRN, bold=True); text(560, 496, '다른 11개는', 12); text(560, 512, '사람이 직접 확인', 12)
arrow(150, 374, 226, 456, GRN); arrow(166, 470, 226, 470, GRN)
card(690, 452, 180, 54, '#e9f3e6', '기준 답', '정답으로 삼는 값')
arrow(644, 480, 688, 480, GRN)
person(712, 518, ''); text(736, 536, '현장 담당자가 확인', 11.5, INK, 'start')
# 비교
o.append('<path d="M780,380 l70,32 l-70,32 l-70,-32 z" fill="#fff" stroke="#1f3a5f" stroke-width="2.2"/>'); text(780, 409, '두 답이 같은가', 12, NAVY, bold=True); text(780, 425, '(수치, 판정)', 10.5, '#555')
arrow(780, 372, 780, 379); arrow(780, 452, 780, 445, GRN)
# SQL 설명
text(103, 530, 'SQL: 데이터베이스에서', 10.5, '#555'); text(103, 544, '자료를 꺼내는 조회 언어', 10.5, '#555')

# ================= 3. 결과
band(564, 274); badge(3, 588, '500개를 비교한 결과')
o.append('<rect x="54" y="610" width="%.1f" height="26" rx="4" fill="%s"/><rect x="%.1f" y="610" width="%.1f" height="26" rx="4" fill="%s"/>' % (792 * .99, GRN, 54 + 792 * .99 + 3, 792 * .01 + 14, RED))
text(440, 628, '같음 495개 (정확도 99.0%)', 13.5, '#fff', bold=True); text(820, 656, '다름 5개', 12.5, RED, 'end', True)
# 왼쪽: 다른 방식
rect(28, 668, 400, 158, '#fff', '#9aa3b2', 10, 1.5); text(42, 690, '같은 500개를 다른 방식에도 물어 본 결과', 13, NAVY, 'start', True)
for k, (t, v, hi) in enumerate([('제안 시스템', 99.0, 1), ('수치 계산 단계를 뺌', 86.8, 0), ('LLM이 조회문을 직접 작성', 80.8, 0), ('표에 LLM이 코드 작성', 48.2, 0), ('문서 검색', 37.6, 0)]):
    y = 702 + k * 24
    text(196, y + 13, t, 12, INK, 'end', bool(hi)); o.append('<rect x="204" y="%s" width="%.1f" height="16" rx="3" fill="%s"/>' % (y, v * 1.75, GRN if hi else '#8a94a6')); text(210 + v * 1.75, y + 13, '%.1f' % v, 12, INK, 'start', bool(hi))
# 오른쪽: 틀린 5개
rect(448, 668, 426, 158, '#fff', RED, 10, 1.5); text(462, 690, '다름 5개는 길 A의 어느 단계에서 틀렸는가', 13, NAVY, 'start', True)
o.append('<line x1="852" y1="638" x2="852" y2="664" stroke="%s" stroke-width="2"/><path d="M846,658 l6,9 l6,-9 z" fill="%s"/>' % (RED, RED))
for k, (t, c, u) in enumerate(ST):
    n = [4, 1, 0, 0][k]; x = 462 + k * 102; rect(x, 702, 88, 32, '#f6e9ef' if n else '#f4f5f7', rx=6); text(x + 44, 723, t, 12.5)
    if k < 3: arrow(x + 88, 718, x + 100, 718, sw=1.5)
    for j in range(n): o.append('<circle cx="%s" cy="752" r="7" fill="%s"/>' % (x + 44 - (n - 1) * 9 + j * 18, RED))
    text(x + 44, 780, '%d개' % n, 12.5, RED if n else '#8a94a6', bold=bool(n))
text(661, 806, '수치 계산에서 틀린 답은 없고, 질문을 잘못 해석한 경우가 4개이다', 12, NAVY, bold=True)

flush('m1', W, H)

# ============================================================ m2. Zhai 외(2026): 답의 형태에 따라 채점이 갈린다
W, H = 900, 786
band(8, 206); badge(1, 32, '표준 답이 있는 문항 370개를 만든다')
doc(40, 58); text(57, 116, '분야 문헌', 11.5)
arrow(80, 80, 104, 80); chip(108, 62, 124, 36, 'LLM이 문항을 만듦', '#f3e9f5', 12)
arrow(232, 80, 256, 80); person(290, 66, ''); text(290, 112, '전문가가 거름', 11.5); text(290, 127, '쉽거나 모호한 문항 제외', 10.5, '#555')
arrow(328, 80, 372, 80); card(376, 56, 170, 48, '#fff', '138문항', '객관식 90, 서술형 48')
doc(40, 142, fill='#fdf5e2'); doc(46, 148, fill='#fdf5e2'); text(60, 206, '기존 문제집', 11.5)
text(226, 164, '공학 실무 문제를 그대로 수집', 11.5); arrow(92, 172, 372, 172); card(376, 148, 170, 48, '#fff', '232문항', '객관식 114, 서술형 118')
arrow(546, 80, 588, 92); arrow(546, 172, 588, 160)
text(732, 50, '문항의 형태는 두 가지이다', 12)
rect(592, 58, 282, 66, '#fff'); text(606, 80, '객관식 204문항', 13, NAVY, 'start', True)
for k in range(4):
    o.append('<circle cx="%s" cy="104" r="9" fill="%s" stroke="#44546a" stroke-width="1.5"/>' % (616 + k * 26, GRN if k == 2 else '#fff'))
text(724, 108, '표준 답: 선택지 하나', 11.5, INK, 'start')
rect(592, 132, 282, 66, '#fff'); text(606, 154, '서술형 166문항', 13, NAVY, 'start', True)
for k in range(3): o.append('<line x1="606" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="3"/>' % (168 + k * 9, 700 - k * 22, 168 + k * 9, GRN))
text(724, 181, '표준 답: 글', 11.5, INK, 'start')

band(224, 344); badge(2, 248, '제안 시스템이 답하고, 답의 형태에 따라 채점한다')
rect(28, 272, 846, 142, '#f4f5f7', '#9aa3b2', 10, 1.5); text(42, 292, '제안 시스템: 문헌을 검색하여 답함', 13.5, NAVY, 'start', True)
chip(44, 304, 70, 34, '문항')
ST = [('질의 확장', '#eef2f8', '분야의 동의어를 덧붙임', '#44546a'), ('유사도 검색', '#fdf5e2', None, None), ('재순위화', '#eef2f8', '조각 10개만 남김', '#44546a'), ('답 작성', '#f3e9f5', 'LLM', PUR)]
for k, (t, c, u, uc) in enumerate(ST):
    x = 150 + k * 150; stage(x, 304, 110, t, c, u, uc); arrow(x - 36 if k else 114, 321, x - 2, 321, sw=1.5)
arrow(710, 321, 748, 321, sw=1.5); chip(750, 304, 110, 34, '시스템의 답', '#eef2f8', 12.5, col=NAVY, bold=True)
cyl(285, 350, 140, 62, '#fdf5e2', '문헌 7,648건', '조각 351,554개')
arrow(355, 350, 355, 340, sw=1.5)
text(650, 398, '검색 단계는 찾은 조각의 품질을 네 지표로 따로 평가', 11, '#555')
# 채점
arrow(160, 414, 160, 446); text(170, 434, '객관식의 답', 11.5, NAVY, 'start', True)
arrow(450, 414, 450, 446); text(460, 434, '서술형의 답', 11.5, NAVY, 'start', True)
rect(28, 450, 264, 104, '#fff'); text(42, 470, '객관식: 프로그램이 비교', 13, NAVY, 'start', True)
o.append('<circle cx="84" cy="506" r="15" fill="#eef2f8" stroke="#44546a" stroke-width="1.6"/><circle cx="170" cy="506" r="15" fill="%s" stroke="#44546a" stroke-width="1.6"/>' % '#cfe6cb')
text(84, 511, '③', 14); text(170, 511, '③', 14); text(127, 511, '=', 16, NAVY, bold=True)
text(84, 540, '고른 선택지', 10.5); text(170, 540, '표준 답', 10.5); arrow(192, 506, 214, 506, GRN); text(250, 510, '같으면 통과', 11.5, GRN, bold=True)
rect(304, 450, 318, 104, '#fff'); text(318, 470, '서술형: LLM이 채점', 13, NAVY, 'start', True)
doc(320, 482, 28, 36, '#eef2f8'); doc(360, 482, 28, 36, '#cfe6cb'); text(334, 536, '시스템의 글', 10); text(380, 548, '표준 답', 10)
arrow(392, 500, 410, 500, sw=1.5); chip(412, 484, 44, 32, 'LLM', '#f3e9f5', 11.5, col=PUR); arrow(456, 500, 474, 500, sw=1.5)
o.append('<rect x="478" y="492" width="130" height="14" rx="3" fill="#e3e6ec"/><rect x="543" y="492" width="65" height="14" rx="3" fill="%s"/><line x1="543" y1="486" x2="543" y2="512" stroke="%s" stroke-width="2"/>' % ('#a9d3a3', NAVY))
text(478, 524, '0', 10.5); text(543, 524, '0.5', 10.5); text(608, 524, '1', 10.5); text(543, 544, '점수가 0.5 이상이면 통과', 11.5, GRN, bold=True)
arrow(622, 502, 644, 502, GRN)
rect(646, 450, 228, 104, '#f4faf2', GRN); text(660, 470, 'LLM의 채점이 믿을 만한가', 13, NAVY, 'start', True)
person(676, 488, ''); text(700, 498, '문항의 10%를 뽑아', 11.5, INK, 'start'); text(700, 514, '사람도 채점함', 11.5, INK, 'start')
text(760, 542, '두 채점의 일치도(Kappa) 약 0.8', 11.5, GRN, bold=True)

band(582, 196); badge(3, 606, '결과')
rect(28, 626, 420, 140, '#fff', '#9aa3b2', 10, 1.5); text(42, 648, '답의 통과율(%)', 13, NAVY, 'start', True)
bars(36, 658, [('소형 모델만', 38.8, 0), ('소형 모델 + 제안 시스템', 64.1, 1), ('GPT-4.1만', 64.9, 0), ('GPT-4.1 + 제안 시스템', 80.5, 1)], 2.3, 22, 176)
text(42, 758, '소형 모델은 Llama-3.1-8B이다', 10.5, '#555', 'start')
rect(460, 626, 414, 140, '#fff', RED, 10, 1.5); text(474, 648, '틀린 답의 원인', 13, NAVY, 'start', True)
x = 474
for t, v, c, tc in [('검색 실패 46%', 46, RED, '#fff'), ('자료 없음 38%', 38, '#e08a8a', INK), ('16%', 16, '#c9ced8', INK)]:
    w = 386 * v / 100; o.append('<rect x="%.1f" y="662" width="%.1f" height="24" rx="4" fill="%s"/>' % (x, w - 3, c)); text(x + w / 2, 679, t, 12, tc, bold=True); x += w
text(474, 706, '검색 실패: 답이 든 조각이 저장소에 있으나 찾지 못함', 11, INK, 'start')
text(474, 722, '자료 없음: 저장소에 답이 든 자료가 없음', 11, INK, 'start')
text(474, 738, '16%: 추론을 잘못하거나 지어낸 답', 11, INK, 'start')
text(667, 758, '틀린 답의 84%는 답 작성 이전 단계에서 발생', 12, NAVY, bold=True)
flush('m2', W, H)

# ============================================================ m3. Han 외(2026): 전문가가 답을 읽고 판정한다
W, H = 900, 800
band(8, 176); badge(1, 32, '질문 500개를 모은다', '미리 만든 정답은 논문에 제시되어 있지 않다')
rect(28, 56, 262, 52, '#fff'); person(52, 66, ''); text(80, 78, '실제 질의 200개', 13, NAVY, 'start', True); text(80, 96, '전문가 면담, 시스템 사용 기록', 11, INK, 'start')
rect(28, 116, 262, 52, '#fdf5e2'); o.append('<rect x="40" y="134" width="26" height="14" rx="3" fill="#fff" stroke="#b08a2e" stroke-dasharray="3 2"/>')
text(80, 138, '틀에서 만든 질의 300개', 13, NAVY, 'start', True); text(80, 156, '표현이 자연스러운지 사람이 확인', 11, INK, 'start')
arrow(290, 82, 322, 104); arrow(290, 142, 322, 120)
text(600, 72, '질문 500개는 답하는 경로에 따라 네 묶음이다', 12)
x = 326
for t, n, c in [('KG로 답할 질문', 150, '#fdf5e2'), ('문서로 답할 질문', 150, '#eef2f8'), ('LLM이 답할 질문', 150, '#f3e9f5'), ('혼합, 모호', 50, '#f4f5f7')]:
    w = 152 if n > 60 else 92; rect(x, 84, w - 3, 54, c); text(x + w / 2, 107, t, 12, NAVY, bold=True); text(x + w / 2, 126, '%d개' % n, 12); x += w

band(194, 334); badge(2, 218, '제안 시스템이 답하고, 전문가 3명이 답을 읽고 판정한다')
rect(28, 242, 652, 178, '#f4f5f7', '#9aa3b2', 10, 1.5); text(42, 262, '제안 시스템: 질문의 의도에 따라 세 경로 가운데 하나로 답함', 13.5, NAVY, 'start', True)
chip(40, 304, 50, 34, '질문')
ST = [('개체명 인식', '질문에서 개체를 찾음'), ('개체 연결', 'KG의 개체에 연결'), ('의도 인식', '범주 6개로 분류')]
for k, (t, u) in enumerate(ST):
    x = 106 + k * 116; stage(x, 304, 100, t, '#eef2f8', u); arrow(x - 16, 321, x - 2, 321, sw=1.5)
for k, (t, c) in enumerate([('KG 조회', '#fdf5e2'), ('문서 검색 뒤 LLM이 요약', '#eef2f8'), ('LLM이 직접 답함', '#f3e9f5')]):
    y = 274 + k * 38; chip(462, y, 154, 30, t, c, 11.5); arrow(438, 321, 460, y + 15, sw=1.4); arrow(616, y + 15, 634, 321, sw=1.4)
chip(636, 304, 36, 34, '답', '#fff', 12.5, col=NAVY, bold=True)
text(462, 400, '← 앞의 세 단계는 따로 시험한 값', 11, '#555', 'start')
for k, t in enumerate(['F1 91.5%', '1순위 정확도 85.6%', 'F1 93.8%']):
    x = 106 + k * 116; rect(x - 4, 384, 108, 24, '#fff', GRN, 12, 1.4); text(x + 50, 400, t, 10.5, GRN, bold=True); o.append('<line x1="%s" y1="366" x2="%s" y2="384" stroke="%s" stroke-width="1.3" stroke-dasharray="3 2"/>' % (x + 50, x + 50, GRN))
arrow(680, 321, 704, 321)
for k in range(3): person(732 + k * 50, 286, '')
text(782, 340, '전문가 3명이 답을 읽음', 11.5, NAVY, bold=True)
chip(716, 352, 60, 28, '옳음', '#cfe6cb', 12, GRN, GRN, True); chip(790, 352, 60, 28, '틀림', '#f6d5d5', 12, RED, RED, True)
text(782, 402, '정확도 = 옳다고 판정된', 11); text(782, 417, '답의 비율', 11)
rect(28, 432, 846, 84, '#f4faf2', '#9aa3b2', 10, 1.5); text(42, 452, '앞 단계를 시험하는 자료', 13, NAVY, 'start', True)
rect(42, 466, 110, 36, '#fdf5e2'); text(97, 489, '질문 틀 20개', 12)
arrow(152, 484, 176, 484); text(232, 480, 'KG의 개체를', 11); text(232, 496, '채워 자료 구성', 11); arrow(288, 484, 312, 484)
x = 316
for t, n, c in [('학습 80%', 80, '#eef2f8'), ('검증 10%', 10, '#f4f5f7'), ('시험 10%', 10, '#cfe6cb')]:
    w = 56 + n * 1.2; rect(x, 468, w - 3, 32, c, rx=5); text(x + w / 2, 489, t, 11.5); x += w
text(712, 480, '시험 묶음에는 학습에 쓴', 11.5, NAVY, bold=True); text(712, 497, '틀을 넣지 않는다', 11.5, NAVY, bold=True)

band(536, 256); badge(3, 560, '결과')
rect(28, 580, 424, 200, '#fff', '#9aa3b2', 10, 1.5); text(42, 602, '전문가가 판정한 정확도(%)', 13, NAVY, 'start', True)
bars(36, 612, [('KG 경로', 94.2, 0), ('문서 경로', 87.5, 0), ('LLM 경로', 77.0, 0), ('혼합, 모호', 82.0, 0), ('전체', 86.4, 1)], 2.2, 22, 150)
o.append('<line x1="42" y1="727" x2="438" y2="727" stroke="#c9ced8" stroke-dasharray="4 3"/>')
bars(36, 732, [('실제 질의', 84.5, 0), ('틀에서 만든 질의', 87.7, 0)], 2.2, 22, 150)
rect(464, 580, 410, 200, '#fff', RED, 10, 1.5); text(478, 602, '틀린 답은 어느 단계에서 생기는가', 13, NAVY, 'start', True)
for k, (a_, b_) in enumerate([('개체명 인식', '표기가 다른 이름을 놓침'), ('개체 연결', '이름이 같은 다른 개체에 연결'), ('의도 인식', '다른 경로로 보냄'), ('문서 검색', '맞는 조각을 찾지 못함'), ('LLM이 직접 답함', '지어낸 답')]):
    y = 614 + k * 28; chip(478, y, 124, 23, a_, '#f6e9ef', 11.5); arrow(602, y + 12, 622, y + 12, sw=1.3); text(628, y + 16, b_, 11.5, INK, 'start')
text(669, 770, '유형별 건수는 논문에 제시되어 있지 않다', 11, '#555')
flush('m3', W, H)

# ============================================================ m4. 본 연구: 답과 근거를 각각 비교한다
W, H = 900, 846
band(8, 232); badge(1, 32, '검증 세트를 만든다', '한 건은 질문, 정답, 정답의 근거로 이루어진다')
rect(28, 58, 164, 54, '#fdf5e2'); text(110, 78, '질문 틀', 13, NAVY, bold=True)
o.append('<rect x="42" y="88" width="44" height="14" rx="3" fill="#fff" stroke="#b08a2e" stroke-dasharray="3 2"/><rect x="104" y="88" width="44" height="14" rx="3" fill="#fff" stroke="#b08a2e" stroke-dasharray="3 2"/>')
text(95, 100, '의', 12); text(164, 100, '는?', 12)
for t, x in [('댐', 42), ('시점', 104)]:
    rect(x, 128, 44, 22, '#e9f3e6', rx=11); text(x + 22, 143, t, 12)
arrow(64, 126, 64, 106, GRN, 1.6); arrow(126, 126, 126, 106, GRN, 1.6)
text(110, 170, 'KG와 저장소에', 12); text(110, 186, '실제로 있는 값을 채움', 12)
arrow(194, 112, 216, 112)
rect(220, 58, 350, 122, '#fff'); rect(220, 58, 350, 24, '#eef2f8'); text(395, 75, '검증 세트의 한 건 (예)', 12.5, NAVY, bold=True)
for k, (a_, b_, c) in enumerate([('질문', '충주댐 홍수기 제한수위는 얼마야?', '#fdf5e2'), ('정답', '138.0 EL.m', '#cfe6cb'), ('근거', '운영 규정의 별표, 충주댐 홍수기 제한수위 항목', '#cfe6cb')]):
    y = 90 + k * 29; chip(230, y, 44, 22, a_, c, 11.5, bold=True); text(282, y + 16, b_, 11.5, INK, 'start')
rect(582, 58, 292, 122, '#f4faf2', '#9aa3b2', 8, 1.5); text(596, 78, '정답과 근거를 만드는 방법', 12.5, NAVY, 'start', True)
chip(596, 90, 64, 30, '값, 목록', '#fff', 11.5, bold=True); arrow(660, 105, 676, 105, GRN, 1.5); cyl(680, 88, 48, 34, '#fdf5e2', '', None); text(736, 102, '자료에서 직접 조회', 11, INK, 'start'); text(736, 116, '(시스템을 거치지 않음)', 10, '#555', 'start')
chip(596, 134, 64, 30, '글', '#fff', 11.5, bold=True); arrow(660, 149, 676, 149, GRN, 1.5); chip(680, 136, 78, 26, 'LLM이 초안', '#f3e9f5', 10.5, col=PUR); arrow(758, 149, 772, 149, GRN, 1.5); person(790, 136, ''); text(812, 153, '전문가 확정', 11, INK, 'start')
rect(220, 190, 322, 38, '#f6e9ef', dash='5 3'); text(381, 206, '자료에 없는 것을 묻는 질문을 포함한다', 11.5); text(381, 221, '(정답: 자료에 없음)', 10.5, '#555')
rect(552, 190, 322, 38, '#f6e9ef', dash='5 3'); text(713, 206, '같은 틀의 질문은 학습용과 검증용', 11.5); text(713, 221, '가운데 한쪽에만 넣는다', 11.5)

band(250, 312); badge(2, 274, '시스템이 답하고, 답과 근거를 각각 정답과 비교한다')
rect(28, 298, 846, 100, '#f4f5f7', '#9aa3b2', 10, 1.5); text(42, 318, '본 연구의 시스템', 13.5, NAVY, 'start', True)
chip(44, 352, 60, 34, '질문')
ST = [('질의 해석', '#f3e9f5', 'sLLM', PUR), ('근거 조회', '#fdf5e2', '규칙으로 KG와 저장소를 조회', '#44546a'), ('근거 정리', '#eef2f8', '출처 번호를 붙임', '#44546a'), ('응답', '#f3e9f5', 'sLLM', PUR)]
for k, (t, c, u, uc) in enumerate(ST):
    x = 140 + k * 186; rect(x, 352, 120, 34, c, rx=6); text(x + 60, 374, t, 12.5); text(x + 60, 344, u, 10.5, uc); arrow(x - 64 if k else 104, 369, x - 2, 369, sw=1.5)
o.append('<line x1="386" y1="364" x2="386" y2="372" stroke="#44546a" stroke-width="0"/>')
arrow(386, 386, 386, 420); arrow(758, 386, 758, 420)
card(291, 422, 190, 40, '#fdf5e2', '시스템이 찾은 근거'); card(663, 422, 190, 40, '#eef2f8', '시스템의 답')
for cx, t in [(386, '근거가 같은가'), (758, '답이 같은가')]:
    o.append('<path d="M%s,486 l72,28 l-72,28 l-72,-28 z" fill="#fff" stroke="#1f3a5f" stroke-width="2.2"/>' % cx); text(cx, 519, t, 12, NAVY, bold=True); arrow(cx, 462, cx, 485)
card(60, 494, 190, 40, '#cfe6cb', '정답의 근거'); arrow(250, 514, 312, 514, GRN)
card(530, 494, 110, 40, '#cfe6cb', '정답'); arrow(640, 514, 684, 514, GRN)
text(155, 550, '자료 이름, 대상, 시점, 항목', 10.5, '#555')
text(720, 556, '값, 목록: 프로그램이 비교 / 글: LLM 채점, 일부는 사람과 대조', 10.5, '#555')

band(580, 258); badge(3, 604, '두 비교의 결과로 판정하고, 틀린 답은 발생한 단계를 구분한다')
text(84, 634, '근거', 12, NAVY, bold=True); text(160, 634, '답', 12, NAVY, bold=True); text(330, 634, '판정', 12, NAVY, bold=True); text(668, 634, '오류가 발생한 단계', 12, NAVY, bold=True)
ROWS = [('o', 'o', '정답', GRN, '#cfe6cb', []), ('x', 'x', '질의 해석 또는 근거 조회의 오류', RED, '#f6d5d5', [0, 1]), ('o', 'x', '응답의 오류', RED, '#f6d5d5', [3]), (None, None, '질의 해석의 오류 (범위 확인)', RED, '#f6d5d5', [0])]
for k, (g, a_, v, col, fc, bad) in enumerate(ROWS):
    y = 644 + k * 38; rect(28, y, 846, 32, '#fff', '#c9ced8', 6, 1.2)
    if g: (mo if g == 'o' else mx)(84, y + 16); (mo if a_ == 'o' else mx)(160, y + 16)
    else: text(122, y + 20, '자료에 없는 질문에 답함', 11)
    arrow(196, y + 16, 216, y + 16, sw=1.4); chip(220, y + 4, 222, 24, v, fc, 11.5, col, col, True)
    for j, t in enumerate(['질의 해석', '근거 조회', '근거 정리', '응답']):
        x = 468 + j * 100; chip(x, y + 5, 88, 22, t, '#f6d5d5' if j in bad else '#f4f5f7', 11, RED if j in bad else '#c9ced8', RED if j in bad else '#8a94a6', j in bad)
rect(28, 800, 846, 30, '#f4f5f7', '#9aa3b2', 8, 1.2); text(451, 820, '산출하는 값: 정확도(전체, 질문 범주별, 답의 형태별), 근거 일치율, 오류의 단계별 건수', 12, NAVY, bold=True)
flush('m4', W, H)

# ============================================================ n4. 본 연구: 검증 세트의 구축
W, H = 900, 878
band(8, 158); badge(1, 32, '질문 범주와 답의 형태로 표를 짜고, 칸마다 문항 수를 정한다')
for j, t in enumerate(['값', '목록', '글']): rect(150 + j * 62, 52, 62, 18, '#eef2f8', '#9aa3b2', 0, 1); text(181 + j * 62, 66, t, 11, NAVY, bold=True)
for i, t in enumerate(['현재 상태', '과거 상태', '운영행위', '방류 승인', '운영기준', '근거']):
    y = 70 + i * 14; rect(60, y, 90, 14, '#eef2f8', '#9aa3b2', 0, 1); text(105, y + 11, t, 10)
    for j in range(3): rect(150 + j * 62, y, 62, 14, '#fff', '#9aa3b2', 0, 1)
arrow(346, 104, 372, 104)
for k, (a_, b_) in enumerate([('값', '수위, 방류량, 날짜'), ('목록', '승인 건, 운영 기록'), ('글', '비교, 요약, 판단')]):
    x = 378 + k * 166; rect(x, 60, 158, 52, '#fff'); rect(x, 60, 158, 22, '#eef2f8'); text(x + 79, 76, a_, 12, NAVY, bold=True); text(x + 79, 101, b_, 11)
text(627, 50, '답의 형태에 따라 정답을 만드는 방법과 채점 방법이 달라진다', 11, '#555')
rect(378, 122, 490, 32, '#f6e9ef', dash='5 3'); text(623, 143, '자료에 없는 것을 묻는 질문도 칸마다 넣는다 (정답: 자료에 없음)', 11.5)

band(174, 176); badge(2, 198, '범주마다 질문 틀을 만들고, 빈칸에 실제 값을 채워 질문을 만든다')
rect(28, 226, 290, 42, '#fdf5e2'); o.append('<rect x="40" y="237" width="44" height="20" rx="3" fill="#fff" stroke="#b08a2e" stroke-dasharray="3 2"/>'); text(62, 252, '댐', 11.5, '#b08a2e'); text(90, 252, '의 홍수기 제한수위는 얼마야?', 12, INK, 'start')
text(173, 220, '질문 틀: 빈칸이 있는 질문 문장', 10.5, '#555')
cyl(28, 290, 110, 50, '#fdf5e2', 'KG, 저장소', None)
for k, t in enumerate(['충주댐', '다른 댐', '다른 댐']):
    rect(152 + k * 58, 304, 52, 22, '#e9f3e6' if k == 0 else '#f4f5f7', rx=11); text(178 + k * 58, 319, t, 11, INK if k == 0 else '#8a94a6')
arrow(138, 315, 150, 315, GRN, 1.4); arrow(62, 300, 62, 262, GRN, 1.6)
text(240, 342, '실제로 있는 값만 넣는다', 10.5, '#555')
arrow(320, 247, 352, 247)
for k, t in enumerate(['충주댐의 홍수기 제한수위는 얼마야?', '(다른 댐)의 홍수기 제한수위는 얼마야?', '(다른 댐)의 홍수기 제한수위는 얼마야?']):
    y = 224 + k * 34; rect(356, y, 280, 28, '#fff' if k == 0 else '#f4f5f7', '#44546a' if k == 0 else '#c9ced8', 6); text(496, y + 19, t, 11.5, INK if k == 0 else '#8a94a6')
text(496, 340, '틀 하나에서 댐만 바꾸어 여러 질문이 나온다', 10.5, '#555')
rect(654, 224, 220, 96, '#f6e9ef', dash='5 3'); text(764, 244, '자료에 없는 질문', 12, NAVY, bold=True)
text(764, 266, '빈칸에 KG에 없는 값을', 11); text(764, 282, '넣어 만든다', 11); text(764, 306, '정답: 자료에 없음', 11.5, RED, bold=True)

band(358, 150); badge(3, 382, '질문마다 정답과 근거를 붙인다')
rect(28, 402, 500, 98, '#f4faf2', '#9aa3b2', 8, 1.5); text(42, 422, '값, 목록: 자료에서 직접 조회 (시스템을 거치지 않음)', 12, NAVY, 'start', True)
cyl(42, 428, 130, 68, '#fdf5e2', '자료', '측정, 승인 기록, 규정'); arrow(172, 462, 190, 462, GRN)
rect(194, 432, 322, 60, '#fff')
chip(202, 438, 40, 20, '정답', '#cfe6cb', 10.5, bold=True); text(250, 453, '138.0 EL.m', 11.5, INK, 'start')
chip(202, 465, 40, 20, '근거', '#cfe6cb', 10.5, bold=True); text(250, 480, '운영 규정의 별표, 충주댐 홍수기 제한수위 항목', 10.5, INK, 'start')
rect(540, 402, 334, 98, '#f4faf2', '#9aa3b2', 8, 1.5); text(554, 422, '글: 사람이 확정', 12, NAVY, 'start', True)
chip(554, 444, 96, 32, 'LLM이 초안 작성', '#f3e9f5', 10.5, col=PUR); arrow(650, 460, 672, 460, GRN); person(698, 444, ''); text(698, 492, '전문가가 확정', 10.5); arrow(724, 460, 746, 460, GRN); chip(750, 444, 112, 32, '정답(글)과 근거', '#cfe6cb', 11, bold=True)

band(516, 84); badge(4, 540, '전문가가 검토한다')
person(60, 562, ''); 
chip(100, 558, 370, 30, '질문 전체: 표현이 자연스러운가, 뜻이 모호하지 않은가', '#fff', 11.5)
chip(482, 558, 392, 30, '글로 쓴 정답: 내용이 옳은가', '#fff', 11.5)

band(608, 262); badge(5, 632, '질문 틀 단위로 세 묶음으로 나눈다', '같은 틀에서 나온 질문은 한 묶음에만 넣는다')
COL = ['#eef2f8'] * 5 + ['#fdf5e2'] * 2 + ['#cfe6cb'] * 2
for k in range(9):
    x = 60 + k * 86 + (16 if k >= 5 else 0) + (16 if k >= 7 else 0); rect(x, 654, 78, 26, COL[k], rx=5); text(x + 39, 672, '틀 %s' % 'ABCDEFGHI'[k], 11.5)
for x1, x2, cx in [(60, 482, 271), (506, 670, 588), (694, 858, 776)]:
    o.append('<path d="M%s,686 v8 h%s v-8" fill="none" stroke="#44546a" stroke-width="1.5"/>' % (x1, x2 - x1)); arrow(cx, 694, cx, 712, sw=1.5)
for x, w, c, a_, b_, c_ in [(60, 422, '#eef2f8', '학습용', 'sLLM에게 보여 주는 질문과 정답', '미세조정 자료나 프롬프트의 예시로 쓴다'), (506, 164, '#fdf5e2', '검증용', '고칠 때마다 채점', '틀린 답을 보고 수정한다'), (694, 164, '#cfe6cb', '시험용', '마지막에 한 번 채점', '이 값을 지표로 보고한다')]:
    rect(x, 714, w, 78, c); text(x + w / 2, 736, a_, 13.5, NAVY, bold=True); text(x + w / 2, 758, b_, 11.5); text(x + w / 2, 778, c_, 10.5, '#555')
rect(60, 804, 798, 54, '#fff', '#9aa3b2', 8, 1.2)
text(459, 825, '같은 틀의 질문이 학습용과 시험용에 함께 있으면, 시스템이 문장의 형태만 익혀도 답을 맞출 수 있다.', 11.5)
text(459, 845, '이 경우 정확도가 실제보다 높게 나오므로, 틀을 기준으로 묶음을 나눈다.', 11.5, NAVY, bold=True)
flush('n4', W, H)

# ============================================================ n5. 본 연구: 채점과 판정, 지표
W, H = 900, 646
_i = len(o)
band(250, 312); badge(1, 274, '시스템이 답하고, 답과 근거를 각각 정답과 비교한다')
rect(28, 298, 846, 100, '#f4f5f7', '#9aa3b2', 10, 1.5); text(42, 318, '본 연구의 시스템', 13.5, NAVY, 'start', True)
chip(44, 352, 60, 34, '질문')
ST = [('질의 해석', '#f3e9f5', 'sLLM', PUR), ('근거 조회', '#fdf5e2', '규칙으로 KG와 저장소를 조회', '#44546a'), ('근거 정리', '#eef2f8', '출처 번호를 붙임', '#44546a'), ('응답', '#f3e9f5', 'sLLM', PUR)]
for k, (t, c, u, uc) in enumerate(ST):
    x = 140 + k * 186; rect(x, 352, 120, 34, c, rx=6); text(x + 60, 374, t, 12.5); text(x + 60, 344, u, 10.5, uc); arrow(x - 64 if k else 104, 369, x - 2, 369, sw=1.5)
o.append('<line x1="386" y1="364" x2="386" y2="372" stroke="#44546a" stroke-width="0"/>')
arrow(386, 386, 386, 420); arrow(758, 386, 758, 420)
card(291, 422, 190, 40, '#fdf5e2', '시스템이 찾은 근거'); card(663, 422, 190, 40, '#eef2f8', '시스템의 답')
for cx, t in [(386, '근거가 같은가'), (758, '답이 같은가')]:
    o.append('<path d="M%s,486 l72,28 l-72,28 l-72,-28 z" fill="#fff" stroke="#1f3a5f" stroke-width="2.2"/>' % cx); text(cx, 519, t, 12, NAVY, bold=True); arrow(cx, 462, cx, 485)
card(60, 494, 190, 40, '#cfe6cb', '정답의 근거'); arrow(250, 514, 312, 514, GRN)
card(530, 494, 110, 40, '#cfe6cb', '정답'); arrow(640, 514, 684, 514, GRN)
text(155, 550, '자료 이름, 대상, 시점, 항목', 10.5, '#555')
text(720, 556, '값, 목록: 프로그램이 비교 / 글: LLM 채점, 일부는 사람과 대조', 10.5, '#555')

band(580, 300); badge(2, 604, '두 비교의 결과로 판정하고, 틀린 답은 발생한 단계를 구분한다')
text(84, 634, '근거', 12, NAVY, bold=True); text(160, 634, '답', 12, NAVY, bold=True); text(330, 634, '판정', 12, NAVY, bold=True); text(668, 634, '오류가 발생한 단계', 12, NAVY, bold=True)
ROWS = [('o', 'o', '정답', GRN, '#cfe6cb', []), ('x', 'x', '질의 해석 또는 근거 조회의 오류', RED, '#f6d5d5', [0, 1]), ('o', 'x', '응답의 오류', RED, '#f6d5d5', [3]), (None, None, '질의 해석의 오류 (범위 확인)', RED, '#f6d5d5', [0])]
for k, (g, a_, v, col, fc, bad) in enumerate(ROWS):
    y = 644 + k * 38; rect(28, y, 846, 32, '#fff', '#c9ced8', 6, 1.2)
    if g: (mo if g == 'o' else mx)(84, y + 16); (mo if a_ == 'o' else mx)(160, y + 16)
    else: text(122, y + 20, '자료에 없는 질문에 답함', 11)
    arrow(196, y + 16, 216, y + 16, sw=1.4); chip(220, y + 4, 222, 24, v, fc, 11.5, col, col, True)
    for j, t in enumerate(['질의 해석', '근거 조회', '근거 정리', '응답']):
        x = 468 + j * 100; chip(x, y + 5, 88, 22, t, '#f6d5d5' if j in bad else '#f4f5f7', 11, RED if j in bad else '#c9ced8', RED if j in bad else '#8a94a6', j in bad)
text(451, 812, '산출하는 지표', 12, NAVY, bold=True)
for k, (a_, b_) in enumerate([('정확도', '정답과 같은 답의 비율'), ('거절 정확도', '자료에 없는 질문을 거절한 비율'), ('근거 일치율', '정답의 근거를 찾은 비율'), ('오류의 단계별 건수', '틀린 답을 단계별로 센 수')]):
    x = 28 + k * 213; rect(x, 822, 207, 46, '#f4faf2', GRN, 8, 1.4); text(x + 103, 841, a_, 12.5, GRN, bold=True); text(x + 103, 859, b_, 10.5)
o[_i:] = ['<g transform="translate(0,-242)">'] + o[_i:] + ['</g>']
flush('n5', W, H)

# ============================================================ n6. 본 연구: 검증 결과의 환류
W, H = 900, 520
band(8, 504)
text(451, 34, '검증 결과에서 틀린 답을 단계별로 나누고, 해당 단계를 고친 뒤 같은 질문으로 다시 채점한다', 13.5, NAVY, bold=True)
chip(28, 78, 100, 40, '검증용 질문', '#fdf5e2', 12, bold=True)
rect(150, 52, 560, 92, '#f4f5f7', '#9aa3b2', 10, 1.5); text(164, 72, '본 연구의 시스템', 12.5, NAVY, 'start', True)
for k, (t, c) in enumerate([('질의 해석', '#f3e9f5'), ('근거 조회', '#fdf5e2'), ('근거 정리', '#eef2f8'), ('응답', '#f3e9f5')]):
    x = 164 + k * 136; rect(x, 82, 118, 34, c, rx=6); text(x + 59, 104, t, 12.5); arrow(x - 18 if k else 128, 99, x - 2, 99, sw=1.5)
arrow(690, 99, 732, 99, sw=1.5)
card(736, 72, 138, 54, '#eef2f8', '채점', '답과 근거를 비교')
arrow(805, 126, 805, 186)
rect(722, 188, 152, 96, '#fff', RED, 8, 1.6); text(798, 208, '채점 결과', 12.5, NAVY, bold=True); text(798, 230, '지표', 11.5); text(798, 248, '오류의 단계별 건수', 11.5); text(798, 272, '그림 5의 판정', 10, '#555')
FX = [(223, '질의 해석의 오류', ['프롬프트와 예시를', '수정한다']), (359, '근거 조회의 오류', ['조회 규칙을 수정하고,', '빠진 자료를 보충한다']), (631, '응답의 오류', ['프롬프트를', '수정한다'])]
for cx, a_, bl in FX:
    x = cx - 64; rect(x, 196, 128, 80, '#fff', RED, 8, 1.4); rect(x, 196, 128, 24, '#f6d5d5', RED, 8, 1.4); text(cx, 213, a_, 11.5, RED, bold=True)
    for j, t in enumerate(bl): text(cx, 242 + j * 16, t, 11)
    o.append('<line x1="%s" y1="196" x2="%s" y2="124" stroke="%s" stroke-width="2" stroke-dasharray="5 3"/><path d="M%s,126 l6,-10 l6,10 z" fill="%s"/>' % (cx, cx, RED, cx - 6, RED))
    text(cx + 8, 166, '고침', 10.5, RED, 'start')
o.append('<line x1="722" y1="236" x2="699" y2="236" stroke="%s" stroke-width="2"/><path d="M701,230 l-10,6 l10,6 z" fill="%s"/>' % (RED, RED))
for x1, x2 in [(567, 427), (295, 291)]:
    o.append('<line x1="%s" y1="236" x2="%s" y2="236" stroke="%s" stroke-width="1.6" stroke-dasharray="4 3"/>' % (x1, x2, RED))
o.append('<path d="M159,236 H78 V124" fill="none" stroke="%s" stroke-width="2.2"/><path d="M72,126 l6,-10 l6,10 z" fill="%s"/>' % (NAVY, NAVY))
text(84, 262, '고친 뒤 같은', 11, NAVY, bold=True); text(84, 278, '질문으로 다시 채점', 11, NAVY, bold=True)
rect(28, 312, 846, 184, '#fbfbfc', '#9aa3b2', 10, 1.2)
text(42, 334, '수정할 때마다 지표를 비교한다', 12.5, NAVY, 'start', True)
for k, h in enumerate([34, 52, 62, 64]):
    x = 70 + k * 74; o.append('<rect x="%s" y="%s" width="44" height="%s" rx="3" fill="%s"/>' % (x, 440 - h, h, '#8a94a6' if k < 3 else GRN)); text(x + 22, 458, ['처음', '수정 1', '수정 2', '수정 3'][k], 10.5)
o.append('<line x1="56" y1="440" x2="370" y2="440" stroke="#44546a" stroke-width="1.5"/>')
text(210, 480, '막대의 높이는 설명을 위한 모양이며 실제 값이 아니다', 10, '#555')
arrow(372, 410, 420, 410)
rect(424, 352, 190, 116, '#fff'); text(519, 376, '지표가 더 오르지 않으면', 12, NAVY, bold=True); text(519, 400, '수정을 멈춘다', 11.5)
o.append('<line x1="440" y1="414" x2="598" y2="414" stroke="#c9ced8"/>'); text(519, 436, '검증용 질문은 여기까지만', 10.5, '#555'); text(519, 452, '쓴다', 10.5, '#555')
arrow(614, 410, 650, 410)
chip(654, 372, 96, 36, '시험용 질문', '#cfe6cb', 12, bold=True); text(702, 428, '한 번만 채점', 11); arrow(750, 390, 772, 390, GRN)
rect(776, 356, 86, 68, '#f4faf2', GRN, 8, 1.6); text(819, 384, '보고하는', 12, GRN, bold=True); text(819, 402, '지표', 12, GRN, bold=True)
text(758, 458, '시험용 질문의 결과로는', 10.5, '#555'); text(758, 474, '시스템을 고치지 않는다', 10.5, '#555')
flush('n6', W, H)

open(os.path.join(OUT, 'sysval_v9.html'), 'w', encoding='utf-8').write(
    "<!doctype html><html><head><meta charset='utf-8'><style>body{margin:0;background:#fff}div{margin-bottom:30px}svg text{font-family:'WenQuanYi Zen Hei','Noto Sans CJK KR',sans-serif}</style></head><body>%s</body></html>" % ''.join(DIVS))
