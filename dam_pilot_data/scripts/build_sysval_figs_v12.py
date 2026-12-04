#!/usr/bin/env python3
"""랩미팅 12판 그림: 본 연구의 검증 방법 세 장(p4 검증 세트의 구축 예, p5 채점과 판정, p6 전체 시스템과 환류).
- 예시는 KG(kgv3)에 실제로 있는 값이다: 댐 4개(충주댐, 소양강댐, 횡성댐, 광동댐), 홍수기 제한수위 138.0, 190.3, 178.2 EL.m, 광동댐은 운영기준 없음, 소양강댐의 2017년 방류 승인 2건.
- 단계 이름은 연구의 질의응답 여섯 단계(질문 해석, 값 검증, KG 조회, 외부 저장소 조회, 비교 값 계산, 근거 묶음과 답변 생성)를 따른다.
사용: python3 build_sysval_figs_v12.py <출력 폴더>  →  <폴더>/sysval_v12.html"""
import os, sys
_d = os.path.dirname(os.path.abspath(__file__))
_s = open(os.path.join(_d, 'build_sysval_figs_v9.py'), encoding='utf-8').read()
exec(compile(_s[:_s.index("\nopen(os.path.join(OUT, 'sysval_v9.html')")], 'v9', 'exec'))
del DIVS[:]; del o[:]
QS = ['질문 해석', '값 검증', 'KG 조회', '저장소 조회', '비교 값 계산', '답변 생성']
QC = ['#f3e9f5', '#eef2f8', '#fdf5e2', '#fdf5e2', '#eef2f8', '#f3e9f5']
QU = ['LLM', '코드', 'Cypher 질의 틀', '측정자료, 문서', '코드', 'LLM']
DAMS = [('충주댐', '138.0 EL.m'), ('소양강댐', '190.3 EL.m'), ('횡성댐', '178.2 EL.m'), ('광동댐', None)]
def blank(x, y, w, t): o.append('<rect x="%s" y="%s" width="%s" height="20" rx="3" fill="#fff" stroke="#b08a2e" stroke-dasharray="3 2"/>' % (x, y, w)); text(x + w / 2, y + 15, t, 11.5, '#b08a2e')
def dash(x, y): o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#b0b6c2" stroke-width="2.5"/>' % (x - 7, y, x + 7, y))
def rarrow(x1, y1, x2, y2, dashed=True):
    import math
    o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="2"%s/>' % (x1, y1, x2, y2, RED, ' stroke-dasharray="5 3"' if dashed else ''))
    a = math.atan2(y2 - y1, x2 - x1); p = [(x2, y2), (x2 - 11 * math.cos(a - .5), y2 - 11 * math.sin(a - .5)), (x2 - 11 * math.cos(a + .5), y2 - 11 * math.sin(a + .5))]
    o.append('<path d="M%.1f,%.1f L%.1f,%.1f L%.1f,%.1f z" fill="%s"/>' % (p[0] + p[1] + p[2] + (RED,)))

# ============================================================ p4. 검증 세트의 구축 (예로 따라가기)
W, H = 900, 884
band(8, 122); badge(1, 32, '질문을 만들 칸을 하나 고른다', '예: 운영기준 범주에서 값으로 답하는 질문')
for j, t in enumerate(['값', '목록', '글']): rect(190 + j * 56, 50, 56, 16, '#eef2f8', '#9aa3b2', 0, 1); text(218 + j * 56, 62, t, 10.5, NAVY, bold=True)
for i, t in enumerate(['현재 상태 (CQ1)', '과거 상태 (CQ2)', '과거 운영행위 (CQ3)', '과거 방류 승인 (CQ4)', '현재 운영기준 (CQ5)', '공식 근거 (CQ6)']):
    y = 66 + i * 10; rect(60, y, 130, 10, '#eef2f8', '#9aa3b2', 0, 1); text(125, y + 8.5, t, 8.5)
    for j in range(3): rect(190 + j * 56, y, 56, 10, '#f5a623' if (i, j) == (4, 0) else '#fff', '#9aa3b2', 0, 1)
arrow(362, 111, 398, 100)
rect(402, 60, 472, 62, '#fff'); text(638, 82, '질문의 범주 6개는 온톨로지의 질문(CQ1~CQ6)이고,', 11.5); text(638, 100, '답의 형태는 값, 목록, 글의 세 가지이다.', 11.5); text(638, 116, '색칠한 칸의 질문을 만드는 과정을 2~3에서 따라간다.', 10.5, '#555')

band(138, 168); badge(2, 162, '질문 틀을 쓰고, KG에 있는 댐을 빈칸에 넣는다')
text(168, 188, '질문 틀: 빈칸이 있는 질문 문장', 10.5, '#555')
rect(28, 194, 290, 40, '#fdf5e2'); blank(40, 204, 44, '댐'); text(90, 219, '의 홍수기 제한수위는 얼마야?', 12, INK, 'start')
cyl(28, 250, 76, 44, '#fdf5e2', 'KG', None)
for k, (d, v) in enumerate(DAMS): rect(112 + k * 62, 262, 58, 22, '#e9f3e6', rx=11); text(141 + k * 62, 277, d, 10.5)
arrow(62, 250, 62, 228, GRN, 1.6); text(236, 300, 'KG에 들어 있는 댐 4개', 10.5, '#555')
arrow(366, 236, 408, 236)
for k, (d, v) in enumerate(DAMS): rect(412, 176 + k * 28, 462, 24, '#fff', rx=5); text(426, 193 + k * 28, '%s의 홍수기 제한수위는 얼마야?' % d, 11.5, INK, 'start')
text(643, 301, '틀 하나에서 질문 4개가 만들어진다', 10.5, '#555')

band(314, 226); badge(3, 338, '질문마다 정답과 근거를 자료에서 직접 찾아 붙인다', '시스템에 묻지 않고 KG와 원자료를 직접 조회한다')
X = [28, 330, 470, 874]
for j, t in enumerate(['질문', '정답', '정답의 근거']): rect(X[j], 358, X[j + 1] - X[j], 22, '#eef2f8', '#9aa3b2', 0, 1); text((X[j] + X[j + 1]) / 2, 374, t, 11.5, NAVY, bold=True)
for k, (d, v) in enumerate(DAMS):
    y = 380 + k * 26; f = '#fff' if v else '#f6e9ef'
    for j in range(3): rect(X[j], y, X[j + 1] - X[j], 26, f, '#9aa3b2', 0, 1)
    text(38, y + 18, '%s의 홍수기 제한수위는 얼마야?' % d, 11, INK, 'start')
    text(400, y + 18, v or '자료에 없음', 11.5, INK if v else RED, bold=True)
    text(480, y + 18, ('댐과 보 등의 연계운영규정 별표3, %s 항목' % d) if v else '별표3에 광동댐 항목이 없어 KG에 운영기준이 없음', 10.5, INK, 'start')
rect(28, 494, 846, 36, '#f6e9ef', dash='5 3'); text(451, 516, '광동댐의 질문은 자료에 없는 것을 묻는 질문이다. 시스템이 "자료에 없다"고 답해야 정답이다.', 11.5)

band(548, 106); badge(4, 572, '다른 칸도 같은 방법으로 만든다', '예: 방류 승인 범주에서 목록으로 답하는 질문')
rect(28, 592, 250, 30, '#fdf5e2'); blank(36, 597, 34, '댐'); text(78, 612, '의', 11); blank(92, 597, 40, '연도'); text(138, 612, '방류 승인을 알려줘', 11, INK, 'start')
arrow(278, 607, 296, 607); rect(300, 592, 250, 30, '#fff'); text(425, 612, '소양강댐의 2017년 방류 승인을 알려줘', 11)
arrow(550, 607, 568, 607); rect(572, 592, 302, 30, '#fff'); chip(578, 597, 36, 20, '정답', '#cfe6cb', 10, bold=True); text(620, 612, '2건: 2017-08-24, 2017-08-27 승인', 10.5, INK, 'start')
text(451, 642, '글로 답하는 질문은 LLM이 정답의 초안을 쓰고 전문가가 확정한다. 전문가는 질문의 표현도 함께 검토한다.', 11, '#555')

band(662, 214); badge(5, 686, '질문 틀 단위로 묶음을 나눈다', '같은 틀에서 나온 질문은 한 묶음에만 넣는다')
for k, (c, a_, tm, b_, c_) in enumerate([('#eef2f8', '학습용', '그 밖의 틀', '프롬프트에 예시로 넣는 질문', '(미세조정을 하면 그 학습 자료)'), ('#fdf5e2', '검증용', '예: 제한수위 틀의 질문 4개', '고칠 때마다 채점', '틀린 답을 보고 시스템을 수정'), ('#cfe6cb', '시험용', '예: 방류 승인 틀의 질문', '마지막에 한 번 채점', '이 값을 지표로 제시')]):
    x = 28 + k * 286; rect(x, 706, 274, 104, c); text(x + 137, 728, a_, 13.5, NAVY, bold=True); chip(x + 30, 738, 214, 22, tm, '#fff', 10.5); text(x + 137, 780, b_, 11.5); text(x + 137, 798, c_, 10.5, '#555')
rect(28, 820, 846, 44, '#fff', '#9aa3b2', 8, 1.2)
text(451, 838, '제한수위 틀의 질문 4개가 학습용과 시험용에 나뉘어 들어가면, 문장의 형태만 익혀도 답을 맞출 수 있어', 11); text(451, 855, '정확도가 실제보다 높게 나온다. 어느 틀을 어느 묶음에 넣을지는 예이다.', 11, NAVY, bold=True)
flush('p4', W, H)

# ============================================================ p5. 채점과 판정
W, H = 900, 734
band(8, 350); badge(1, 32, '시스템이 답하는 동안 세 곳의 출력을 정답과 비교한다')
rect(28, 52, 846, 84, '#f4f5f7', '#9aa3b2', 10, 1.5); text(42, 70, '질의응답 6단계', 12, NAVY, 'start', True)
chip(38, 90, 52, 34, '질문', '#fff', 11.5)
for k in range(6):
    x = 104 + k * 128; rect(x, 90, 114, 34, QC[k], rx=6); text(x + 57, 112, '%d. %s' % (k + 1, QS[k]), 11.5); text(x + 57, 84, QU[k], 9.5, PUR if QU[k] == 'LLM' else '#44546a'); arrow(x - 14, 107, x - 2, 107, sw=1.4)
TAP = [(161, 161, '해석 결과', '의도와 댐', '해석이 같은가', '틀의 범주와 넣은 댐'), (481, 481, '찾은 근거', '단계 3, 4의 결과', '근거가 같은가', '정답의 근거'), (801, 789, '시스템의 답', '단계 6의 결과', '답이 같은가', '정답')]
o.append('<path d="M417,124 v10 h128 v-10" fill="none" stroke="#44546a" stroke-width="1.5"/>')
for sx, cx, a_, b_, q, g in TAP:
    arrow(sx, 134 if sx == 481 else 124, cx, 160); card(cx - 85, 162, 170, 44, '#fff', a_, b_); arrow(cx, 206, cx, 224)
    o.append('<path d="M%s,226 l76,27 l-76,27 l-76,-27 z" fill="#fff" stroke="#1f3a5f" stroke-width="2.2"/>' % cx); text(cx, 258, q, 12, NAVY, bold=True)
    card(cx - 85, 304, 170, 36, '#cfe6cb', g); arrow(cx, 304, cx, 282, GRN)
text(322, 322, '← 검증 세트에', 10.5, '#555'); text(322, 336, '들어 있는 값', 10.5, '#555')
text(640, 252, '값, 목록: 프로그램', 10, '#555'); text(640, 266, '글: LLM 채점', 10, '#555')

band(374, 352); badge(2, 398, '세 비교의 결과로 판정하고, 틀린 답이 발생한 곳을 구분한다')
for x, t in [(62, '해석'), (118, '근거'), (174, '답'), (372, '판정'), (718, '틀린 곳')]: text(x, 428, t, 12, NAVY, bold=True)
ROWS = [('ooo', '정답', None), ('x--', '질문 해석의 오류', '단계 1. 질문 해석'), ('ox-', '조회의 오류 (KG에 정답의 근거가 있음)', '단계 3. KG 조회, 단계 4. 저장소 조회'), ('ox-', 'KG, 저장소의 오류 (정답의 근거가 없거나 다름)', 'KG 구축, 저장소'), ('oox', '계산 또는 답변의 오류', '단계 5. 비교 값 계산, 단계 6. 답변 생성'), (None, '거절하지 못한 오류', '단계 2. 값 검증, 단계 6. 답변 생성')]
for k, (m, v, w_) in enumerate(ROWS):
    y = 438 + k * 37; rect(28, y, 846, 31, '#fff', '#c9ced8', 6, 1.2)
    if m:
        for j, ch in enumerate(m): (mo if ch == 'o' else mx if ch == 'x' else dash)(62 + j * 56, y + 15.5, *([8] if ch == 'o' else [7] if ch == 'x' else []))
    else: text(118, y + 20, '자료에 없는 질문에 답함', 10.5)
    col, fc = (GRN, '#cfe6cb') if not w_ else (RED, '#f6d5d5')
    chip(212, y + 4, 320, 23, v, fc, 11, col, col, True)
    if w_: arrow(534, y + 15.5, 552, y + 15.5, sw=1.3); chip(556, y + 4, 312, 23, w_, '#fff', 10.5, RED)
text(451, 678, '산출하는 지표', 12, NAVY, bold=True)
for k, (a_, b_) in enumerate([('정확도', '답이 정답과 같은 질문의 비율'), ('거절 정확도', '자료에 없는 질문을 거절한 비율'), ('근거 일치율', '정답의 근거를 찾은 질문의 비율'), ('틀린 곳별 건수', '틀린 답을 발생한 곳별로 센 수')]):
    x = 28 + k * 213; rect(x, 686, 207, 34, '#f4faf2', GRN, 8, 1.4); text(x + 103, 700, a_, 11.5, GRN, bold=True); text(x + 103, 714, b_, 9.5)
flush('p5', W, H)

# ============================================================ p6. 전체 시스템과 환류
W, H = 900, 606
band(8, 590)
text(451, 34, '검증용 질문으로 전체 시스템의 답을 채점하고, 틀린 답이 발생한 곳을 고친 뒤 다시 채점한다', 13.5, NAVY, bold=True)
chip(28, 72, 70, 36, '원자료', '#fff', 11.5); arrow(98, 90, 118, 90)
rect(122, 56, 124, 68, '#eef2f8', rx=8); text(184, 78, 'KG 구축', 12.5, NAVY, bold=True); text(184, 96, '온톨로지에 맞춰', 10.5); text(184, 110, '추출하고 적재', 10.5)
arrow(246, 90, 296, 90)
cyl(300, 58, 120, 64, '#fdf5e2', 'KG', 'Neo4j'); cyl(440, 58, 150, 64, '#fdf5e2', '저장소', '측정자료, 문서')
rect(626, 50, 248, 82, '#fff', RED, 8, 1.4); rect(626, 50, 248, 24, '#f6d5d5', RED, 8, 1.4); text(750, 67, 'KG, 저장소의 오류', 11.5, RED, bold=True)
text(750, 94, '빠진 자료를 넣고 틀린 값을 고친다', 10.5); text(750, 110, '필요한 개념이 없으면 온톨로지를 확장한다', 10.5); text(750, 126, '(KG 검증으로 다시 확인)', 9.5, '#555')
rarrow(626, 91, 594, 91)
rect(28, 152, 760, 84, '#f4f5f7', '#9aa3b2', 10, 1.5); text(42, 170, '질의응답 6단계', 12, NAVY, 'start', True)
chip(38, 186, 86, 34, '검증용 질문', '#fdf5e2', 11, bold=True)
SX = [138 + k * 108 for k in range(6)]
for k in range(6):
    rect(SX[k], 186, 98, 34, QC[k], rx=6); text(SX[k] + 49, 208, '%d. %s' % (k + 1, QS[k]), 10.5); arrow(SX[k] - 12, 203, SX[k] - 2, 203, sw=1.3)
arrow(360, 124, SX[2] + 49, 184, sw=1.5); arrow(515, 124, SX[3] + 49, 184, sw=1.5)
arrow(776, 203, 798, 203, sw=1.5); card(800, 174, 74, 58, '#eef2f8', '채점', '그림 5')
rarrow(837, 174, 837, 134)
o.append('<line x1="837" y1="232" x2="837" y2="327" stroke="%s" stroke-width="2"/>' % RED); rarrow(837, 327, 778, 327, False)
FX = [(137, 100, '질문 해석', ['프롬프트(의도 목록,', '분류 규칙) 수정'], [0]), (245, 100, '값 검증', ['검증 규칙', '수정'], [1]), (354, 206, 'KG 조회, 저장소 조회', ['Cypher 질의 틀과', '조회 코드 수정'], [2, 3]), (570, 206, '비교 값 계산, 답변 생성', ['계산식과', '답변 프롬프트 수정'], [4, 5])]
for x, w, a_, bl, st in FX:
    rect(x, 290, w, 74, '#fff', RED, 8, 1.4); rect(x, 290, w, 22, '#f6d5d5', RED, 8, 1.4); text(x + w / 2, 306, a_, 10.5, RED, bold=True)
    for j, t in enumerate(bl): text(x + w / 2, 332 + j * 16, t, 10.5)
    for k in st: rarrow(SX[k] + 49, 290, SX[k] + 49, 222)
o.append('<path d="M137,327 H81 V222" fill="none" stroke="%s" stroke-width="2.2"/><path d="M75,224 l6,-10 l6,10 z" fill="%s"/>' % (NAVY, NAVY))
text(28, 386, '고친 뒤 같은 검증용 질문으로 다시 채점한다', 11, NAVY, 'start', True); text(874, 386, '틀린 답이 발생한 곳을 고친다', 11, RED, 'end', True)
_i = len(o)
rect(28, 312, 846, 176, '#fbfbfc', '#9aa3b2', 10, 1.2)
text(42, 334, '수정할 때마다 지표를 비교한다', 12.5, NAVY, 'start', True)
for k, h in enumerate([34, 52, 62, 64]):
    x = 70 + k * 74; o.append('<rect x="%s" y="%s" width="44" height="%s" rx="3" fill="%s"/>' % (x, 440 - h, h, '#8a94a6' if k < 3 else GRN)); text(x + 22, 458, ['처음', '수정 1', '수정 2', '수정 3'][k], 10.5)
o.append('<line x1="56" y1="440" x2="370" y2="440" stroke="#44546a" stroke-width="1.5"/>')
text(210, 478, '막대의 높이는 설명을 위한 모양이며 실제 값이 아니다', 10, '#555')
arrow(372, 410, 420, 410)
rect(424, 352, 190, 116, '#fff'); text(519, 376, '지표가 더 오르지 않으면', 12, NAVY, bold=True); text(519, 400, '수정을 멈춘다', 11.5)
o.append('<line x1="440" y1="414" x2="598" y2="414" stroke="#c9ced8"/>'); text(519, 436, '검증용 질문은 여기까지만', 10.5, '#555'); text(519, 452, '쓴다', 10.5, '#555')
arrow(614, 410, 650, 410)
chip(654, 372, 96, 36, '시험용 질문', '#cfe6cb', 12, bold=True); text(702, 428, '한 번만 채점', 11); arrow(750, 390, 772, 390, GRN)
rect(776, 356, 86, 68, '#f4faf2', GRN, 8, 1.6); text(819, 384, '보고하는', 12, GRN, bold=True); text(819, 402, '지표', 12, GRN, bold=True)
text(758, 458, '시험용 질문의 결과로는', 10.5, '#555'); text(758, 474, '시스템을 고치지 않는다', 10.5, '#555')
o[_i:] = ['<g transform="translate(0,92)">'] + o[_i:] + ['</g>']
flush('p6', W, H)

open(os.path.join(OUT, 'sysval_v12.html'), 'w', encoding='utf-8').write(
    "<!doctype html><html><head><meta charset='utf-8'><style>body{margin:0;background:#fff}div{margin-bottom:30px}svg text{font-family:'WenQuanYi Zen Hei','Noto Sans CJK KR',sans-serif}</style></head><body>%s</body></html>" % ''.join(DIVS))
