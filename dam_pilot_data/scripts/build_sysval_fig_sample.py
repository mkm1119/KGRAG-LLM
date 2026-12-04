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

W, H = 900, 590
# ---- 왼쪽: 질문 만들기
text(105, 24, '질문 만들기', 15, NAVY, bold=True)
rect(20, 40, 170, 56, '#fdf5e2'); text(105, 62, '질문 틀 52개', 13, NAVY, bold=True)
o.append('<rect x="38" y="72" width="44" height="14" rx="3" fill="#fff" stroke="#b08a2e" stroke-dasharray="3 2"/><rect x="100" y="72" width="44" height="14" rx="3" fill="#fff" stroke="#b08a2e" stroke-dasharray="3 2"/>')
text(91, 84, '의', 12); text(160, 84, '는?', 12)
for k, (t, x) in enumerate([('현장', 30), ('센서', 84), ('기간', 138)]):
    rect(x, 112, 46, 22, '#e9f3e6', rx=11); text(x + 23, 127, t, 12)
arrow(60, 110, 60, 90, GRN, 1.6); arrow(122, 110, 122, 90, GRN, 1.6)
text(105, 152, '자료에 있는 개체를 채움', 12)
arrow(105, 158, 105, 180)
for k in range(4):
    rect(34 + k * 5, 200 - k * 5, 140, 58, '#fff')
text(104, 215, '질문 500개', 15, NAVY, bold=True); text(104, 234, '유형 5종 × 100개', 12)
rect(20, 262, 170, 46, '#f6e9ef', dash='5 3'); text(105, 281, '답하면 안 되는 질문 7개', 12.5, NAVY, bold=True); text(105, 298, '거절해야 정답', 12)
# ---- 가운데: 같은 자료에서 두 갈래로 계산
cyl(232, 150, 110, 96, '#fdf5e2', '센서 자료', '측정값 약 523만 건')
arrow(190, 205, 230, 205)
# 위 갈래: 시스템
rect(380, 40, 300, 118, '#f4f5f7', '#9aa3b2', 10, 1.5); text(396, 60, '시스템', 14, NAVY, 'start', True)
for k, (t, c) in enumerate([('① 해석', '#f3e9f5'), ('② 질의', '#eef2f8'), ('③ 계산', '#eef2f8'), ('④ 작성', '#f3e9f5')]):
    x = 392 + k * 72; rect(x, 76, 60, 34, c, rx=6); text(x + 30, 98, t, 12.5)
    if k < 3: arrow(x + 60, 93, x + 70, 93, sw=1.5)
text(422, 128, 'LLM', 11.5, '#7a4b8a'); text(638, 128, 'LLM', 11.5, '#7a4b8a'); text(530, 128, '질의 엔진과 코드', 11.5, '#44546a')
text(530, 148, '수치는 ②③이 계산하고 LLM은 계산하지 않음', 11.5)
arrow(342, 180, 380, 120)
card(716, 62, 150, 60, '#eef2f8', '시스템의 답', '수치, 판정')
arrow(680, 93, 714, 93)
# 아래 갈래: 기준 답
rect(380, 196, 300, 150, '#f4faf2', '#9aa3b2', 10, 1.5); text(396, 216, '기준 답 (시스템과 별도)', 14, NAVY, 'start', True)
card(392, 228, 130, 46, '#e9f3e6', '별도의 코드', 'SQL, Python')
card(392, 286, 130, 46, '#e9f3e6', '두 번째 구현', '다른 SQL')
arrow(522, 251, 560, 262, GRN); arrow(522, 309, 560, 296, GRN)
o.append('<circle cx="585" cy="279" r="24" fill="#fff" stroke="%s" stroke-width="2"/>' % GRN); text(585, 285, '같은가', 12, GRN, bold=True)
text(640, 258, '489개 일치', 12.5, GRN, bold=True); text(640, 276, '11개는', 12); text(640, 292, '사람이 판정', 12)
arrow(342, 215, 390, 251, GRN); arrow(330, 240, 390, 305, GRN)
card(716, 240, 150, 60, '#e9f3e6', '기준 답', '미리 계산해 둠')
arrow(680, 270, 714, 270, GRN)
person(791, 318, '현장 담당자가 전부 확인')
# ---- 오른쪽: 비교
o.append('<path d="M791,150 l44,36 l-44,36 l-44,-36 z" fill="#fff" stroke="#1f3a5f" stroke-width="2.2"/>'); text(791, 183, '수치가', 12.5, NAVY, bold=True); text(791, 199, '같은가', 12.5, NAVY, bold=True)
arrow(791, 122, 791, 148); arrow(791, 240, 791, 224, GRN)
# ---- 아래: 결과와 오류 위치
rect(20, 384, 420, 190, '#fff', '#9aa3b2', 10, 1.5); text(36, 406, '결과: 정확도(%)', 14, NAVY, 'start', True)
for k, (t, v, hi) in enumerate([('문서 검색', 37.6, 0), ('표에 코드 생성', 48.2, 0), ('LLM이 질의 작성', 80.8, 0), ('이 시스템', 99.0, 1), ('③ 계산을 뺌', 86.8, 0)]):
    y = 422 + k * 29
    text(150, y + 14, t, 12.5, INK, 'end'); o.append('<rect x="160" y="%s" width="%.1f" height="18" rx="3" fill="%s"/>' % (y, v * 2.2, GRN if hi else '#8a94a6')); text(166 + v * 2.2, y + 14, '%.1f' % v, 12.5, INK, 'start', bool(hi))
rect(460, 384, 420, 190, '#fff', '#9aa3b2', 10, 1.5); text(476, 406, '틀린 5건은 어느 단계에서 났는가', 14, NAVY, 'start', True)
for k, (t, n) in enumerate([('① 해석', 4), ('② 질의', 1), ('③ 계산', 0), ('④ 작성', 0)]):
    x = 480 + k * 98; rect(x, 426, 84, 38, '#f6e9ef' if n else '#f4f5f7', rx=6); text(x + 42, 450, t, 13)
    if k < 3: arrow(x + 84, 445, x + 96, 445, sw=1.5)
    for j in range(n): o.append('<circle cx="%s" cy="486" r="8" fill="%s"/>' % (x + 42 - (n - 1) * 11 + j * 22, RED))
    text(x + 42, 516, '%d건' % n, 13, RED if n else '#8a94a6', bold=bool(n))
text(670, 546, '오류는 계산이 아니라 질문 해석에서 발생', 13, NAVY, bold=True)
text(670, 564, '실제 사용자 질문 80개에서는 정확도 78.8%', 12)

svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d"><defs>'
       '<marker id="ar" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#44546a"/></marker>'
       '<marker id="ag" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#2e7d32"/></marker></defs>'
       '<rect width="%d" height="%d" fill="#fff"/>%s</svg>') % (W, H, W, H, W, H, ''.join(o))
open(os.path.join(OUT, 'sysval_sample.html'), 'w', encoding='utf-8').write(
    "<!doctype html><html><head><meta charset='utf-8'><style>body{margin:0;background:#fff}svg text{font-family:'WenQuanYi Zen Hei','Noto Sans CJK KR',sans-serif}</style></head><body><div id='s1' style='width:900px'>%s</div></body></html>" % svg)
