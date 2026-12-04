#!/usr/bin/env python3
"""랩미팅 13판 그림: 본 연구의 검증 방법 두 장(r4 평가 자료의 구축 예, r5 지표와 채점). 지표, 채점 규칙, 절차는 문헌 세 편에 있는 것만 쓴다.
- 예시는 KG(kgv3)에 실제로 있는 값이다: 댐 4개(충주댐, 소양강댐, 횡성댐, 광동댐), 홍수기 제한수위 138.0, 190.3, 178.2 EL.m, 광동댐은 운영기준 없음, 소양강댐의 2017년 방류 승인 2건.
- 단계 이름은 연구의 질의응답 여섯 단계(질문 해석, 값 검증, KG 조회, 외부 저장소 조회, 비교 값 계산, 근거 묶음과 답변 생성)를 따른다.
사용: python3 build_sysval_figs_v13.py <출력 폴더>  →  <폴더>/sysval_v13.html"""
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

band(314, 226); badge(3, 338, '질문마다 정답과 근거를 자료에서 직접 찾아 붙인다', '시스템에 묻지 않고 원자료에서 직접 찾는다 (Kong 외)')
X = [28, 330, 470, 874]
for j, t in enumerate(['질문', '정답', '정답의 근거']): rect(X[j], 358, X[j + 1] - X[j], 22, '#eef2f8', '#9aa3b2', 0, 1); text((X[j] + X[j + 1]) / 2, 374, t, 11.5, NAVY, bold=True)
for k, (d, v) in enumerate(DAMS):
    y = 380 + k * 26; f = '#fff' if v else '#f6e9ef'
    for j in range(3): rect(X[j], y, X[j + 1] - X[j], 26, f, '#9aa3b2', 0, 1)
    text(38, y + 18, '%s의 홍수기 제한수위는 얼마야?' % d, 11, INK, 'start')
    text(400, y + 18, v or '자료에 없음', 11.5, INK if v else RED, bold=True)
    text(480, y + 18, ('댐과 보 등의 연계운영규정 별표3, %s 항목' % d) if v else '별표3에 광동댐 항목이 없음', 10.5, INK, 'start')
rect(28, 494, 846, 36, '#f6e9ef', dash='5 3'); text(451, 516, '광동댐의 질문은 자료에 없는 것을 묻는 질문이다. 시스템이 답을 거절해야 정답이다 (Kong 외).', 11.5)

band(548, 106); badge(4, 572, '다른 칸도 같은 방법으로 만든다', '예: 방류 승인 범주에서 목록으로 답하는 질문')
rect(28, 592, 250, 30, '#fdf5e2'); blank(36, 597, 34, '댐'); text(78, 612, '의', 11); blank(92, 597, 40, '연도'); text(138, 612, '방류 승인을 알려줘', 11, INK, 'start')
arrow(278, 607, 296, 607); rect(300, 592, 250, 30, '#fff'); text(425, 612, '소양강댐의 2017년 방류 승인을 알려줘', 11)
arrow(550, 607, 568, 607); rect(572, 592, 302, 30, '#fff'); chip(578, 597, 36, 20, '정답', '#cfe6cb', 10, bold=True); text(620, 612, '2건: 2017-08-24, 2017-08-27 승인', 10.5, INK, 'start')
text(451, 642, '글로 답하는 질문은 LLM이 정답의 초안을 쓰고 전문가가 확정한다. 전문가는 질문의 표현도 함께 검토한다.', 11, '#555')

band(662, 214); badge(5, 686, '문헌의 절차에 따라 평가 자료를 확정한다')
for k, (a_, bl, src) in enumerate([('기준 답의 확인', ['서로 다른 코드로 두 번 구하여 대조하고,', '담당자가 확인한다'], 'Kong 외'), ('예시와 겹치는 질문의 제외', ['프롬프트의 예시에 쓴 틀의 질문은', '평가 자료에 넣지 않는다'], 'Kong 외, Han 외'), ('실제 질의의 추가', ['실무자의 실제 질의를 따로 모아', '틀로 만든 질문과 나누어 채점한다'], 'Kong 외 80개, Han 외 200개')]):
    x = 28 + k * 286; rect(x, 706, 274, 110, '#fff'); rect(x, 706, 274, 26, '#eef2f8'); text(x + 137, 724, a_, 12.5, NAVY, bold=True)
    for j, t in enumerate(bl): text(x + 137, 754 + j * 17, t, 11)
    chip(x + 62, 786, 150, 22, src, '#f4faf2', 10.5, GRN, GRN)
text(451, 846, '실제 질의에서는 정확도가 낮아진다: Kong 외 99.0% → 78.8%, Han 외 87.7% → 84.5%', 11.5, NAVY, bold=True)
flush('r4', W, H)

# ============================================================ r5. 지표와 채점 (문헌의 지표를 단계에 대응)
W, H = 900, 790
def src(x, y, t, w=96): chip(x, y, w, 20, t, '#f4faf2', 10, GRN, GRN)
band(8, 500); badge(1, 32, '세 문헌이 평가한 지점을 본 연구의 시스템에 대응시킨다')
chip(28, 62, 70, 36, '원자료', '#fff', 11.5); arrow(98, 80, 118, 80)
rect(122, 54, 110, 52, '#eef2f8', rx=8); text(177, 76, 'KG 구축', 12, NAVY, bold=True); text(177, 94, '온톨로지 기준', 10)
arrow(232, 80, 258, 80); cyl(262, 54, 110, 54, '#fdf5e2', 'KG', None); cyl(392, 54, 150, 54, '#fdf5e2', '측정자료, 문서', None)
rect(28, 128, 846, 78, '#f4f5f7', '#9aa3b2', 10, 1.5); text(42, 146, '질의응답 6단계', 12, NAVY, 'start', True)
chip(38, 158, 52, 34, '질문', '#fff', 11.5)
SX = [104 + k * 128 for k in range(6)]
for k in range(6):
    rect(SX[k], 158, 114, 34, QC[k], rx=6); text(SX[k] + 57, 180, '%d. %s' % (k + 1, QS[k]), 11.5); arrow(SX[k] - 14, 175, SX[k] - 2, 175, sw=1.4)
arrow(317, 108, SX[2] + 57, 156, sw=1.4); arrow(467, 108, SX[3] + 57, 156, sw=1.4)
o.append('<path d="M%s,192 v10 h128 v-10" fill="none" stroke="#44546a" stroke-width="1.5"/>' % (SX[2] + 57))
# 세 지점
PAN = [(28, 262, SX[0] + 57, 192, '단계 1의 출력: 의도와 댐', [('의도 인식', 'F1', 'Han 외 93.8%'), ('개체명 인식', 'F1', 'Han 외 91.5%')], 'Han 외', '시험 자료에 정답 의도와 개체를 붙여 채점'),
       (302, 270, SX[2] + 121, 202, '단계 3, 4의 출력: 찾은 근거', [('context precision', '', ''), ('context recall', '', ''), ('context relevancy', '', ''), ('faithfulness', '', '')], 'Zhai 외', '찾은 근거의 품질을 네 지표로 평가'),
       (584, 290, SX[5] + 57, 192, '단계 6의 출력: 최종 답', [('값, 목록', '기준 답과 일치하면 정답', 'Kong 외'), ('글', 'LLM 채점 0.5 이상이면 통과', 'Zhai 외'), ('글의 채점 확인', '10%를 사람과 대조(Kappa)', 'Zhai 외')], None, None)]
for x, w, sx, sy, ttl, rows, sr, note in PAN:
    cx = x + w / 2; arrow(sx, sy, cx if abs(cx - sx) < 90 else sx, 232)
    rect(x, 234, w, 250, '#fff'); rect(x, 234, w, 26, '#eef2f8'); text(cx, 252, ttl, 12, NAVY, bold=True)
    if sr:
        text(cx, 282, note, 10.5, '#555')
        for j, (a_, b_, c_) in enumerate(rows):
            y = 296 + j * (44 if len(rows) == 2 else 34); rect(x + 14, y, w - 28, 28 if len(rows) == 4 else 36, '#f4faf2', GRN, 6, 1.3)
            if len(rows) == 4: text(cx, y + 19, a_, 11.5, GRN, bold=True)
            else: text(x + 24, y + 23, '%s  %s' % (a_, b_), 12, GRN, 'start', True); text(x + w - 24, y + 23, c_, 10.5, INK, 'end')
        src(cx - 48, 452, sr)
    else:
        for j, (a_, b_, c_) in enumerate(rows):
            y = 272 + j * 52; rect(x + 12, y, w - 24, 44, '#f4faf2', GRN, 6, 1.3); text(x + 22, y + 18, a_, 11.5, GRN, 'start', True); text(x + 22, y + 35, b_, 10.5, INK, 'start'); text(x + w - 22, y + 18, c_, 10, '#555', 'end')
        text(cx, 444, '정확도 = 정답인 질문 수 ÷ 전체 질문 수', 11.5, NAVY, bold=True); text(cx, 464, '자료에 없는 질문은 거절하면 정답 (Kong 외)', 10.5, '#555')
text(165, 400, '', 1)

band(524, 258); badge(2, 548, '문헌과 같은 방식으로 견주고, 틀린 답을 분류한다')
rect(28, 568, 416, 200, '#fff', '#9aa3b2', 10, 1.5); text(42, 590, '비교 대상', 12.5, NAVY, 'start', True)
for k, (a_, b_, c_) in enumerate([('LLM만 사용', 'KG와 저장소 없이 LLM이 직접 답함', 'Zhai 외, Han 외'), ('KG만 사용', 'KG 조회만으로 답함', 'Han 외'), ('구성요소를 하나씩 뺌', '계산 단계나 오류 보정 단계를 뺀 경우', 'Kong 외')]):
    y = 602 + k * 54; rect(42, y, 388, 46, '#f4f5f7', '#c9ced8', 6, 1.2); text(54, y + 19, a_, 12, NAVY, 'start', True); text(54, y + 37, b_, 10.5, INK, 'start'); src(326, y + 6, c_)
rect(456, 568, 418, 200, '#fff', RED, 10, 1.5); text(470, 590, '틀린 답의 분류 (Zhai 외의 세 원인)', 12.5, NAVY, 'start', True)
for k, (a_, b_, c_) in enumerate([('검색 실패', '답이 든 자료가 있으나 찾지 못함', '단계 1~4'), ('자료 없음', '답이 든 자료가 KG와 저장소에 없음', 'KG, 저장소'), ('추론 오류, 지어낸 답', '근거는 찾았으나 답이 틀림', '단계 5, 6')]):
    y = 602 + k * 54; rect(470, y, 390, 46, '#fbf3f3', '#e0b4b4', 6, 1.2); text(482, y + 19, a_, 12, RED, 'start', True); text(482, y + 37, b_, 10.5, INK, 'start'); chip(766, y + 12, 86, 22, c_, '#fff', 10, RED)
flush('r5', W, H)

open(os.path.join(OUT, 'sysval_v13.html'), 'w', encoding='utf-8').write(
    "<!doctype html><html><head><meta charset='utf-8'><style>body{margin:0;background:#fff}div{margin-bottom:30px}svg text{font-family:'WenQuanYi Zen Hei','Noto Sans CJK KR',sans-serif}</style></head><body>%s</body></html>" % ''.join(DIVS))
