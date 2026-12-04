#!/usr/bin/env python3
"""랩미팅 그림 견본: Kong 외(2026)의 검증 방식을 글 대신 그림(자료, 두 갈래의 계산, 비교, 오류 위치)으로 그린다.
사용: python3 build_sysval_fig_sample.py <출력 폴더>  →  <폴더>/sysval_sample.html"""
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
rect(214, 296, 430, 104, '#f4f5f7', '#9aa3b2', 10, 1.5); text(228, 316, '길 A. 검증하려는 시스템이 답함', 13.5, NAVY, 'start', True)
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
for k, (t, v, hi) in enumerate([('이 시스템', 99.0, 1), ('수치 계산 단계를 뺌', 86.8, 0), ('LLM이 조회문을 직접 작성', 80.8, 0), ('표에 LLM이 코드 작성', 48.2, 0), ('문서 검색', 37.6, 0)]):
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

svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d"><defs>'
       '<marker id="ar" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#44546a"/></marker>'
       '<marker id="ag" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#2e7d32"/></marker></defs>'
       '<rect width="%d" height="%d" fill="#fff"/>%s</svg>') % (W, H, W, H, W, H, ''.join(o))
open(os.path.join(OUT, 'sysval_sample.html'), 'w', encoding='utf-8').write(
    "<!doctype html><html><head><meta charset='utf-8'><style>body{margin:0;background:#fff}svg text{font-family:'WenQuanYi Zen Hei','Noto Sans CJK KR',sans-serif}</style></head><body><div id='s2' style='width:900px'>%s</div></body></html>" % svg)
