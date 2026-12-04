#!/usr/bin/env python3
"""랩미팅 14판 그림: 본 연구의 검증 방법 세 장(t4 평가 자료의 구성 예, t5 전체 시스템의 실행과 채점, t6 오류의 분류와 환류)과 수식(e1~e5).
- 예시는 KG(kgv3)에 실제로 있는 값이다: 댐 4개(충주댐, 소양강댐, 횡성댐, 광동댐), 홍수기 제한수위 138.0, 190.3, 178.2 EL.m, 광동댐은 운영기준 없음, 소양강댐의 2017년 방류 승인 2건.
- 단계 이름은 연구의 질의응답 여섯 단계(질문 해석, 값 검증, KG 조회, 외부 저장소 조회, 비교 값 계산, 근거 묶음과 답변 생성)를 따른다.
사용: python3 build_sysval_figs_v14.py <출력 폴더>  →  <폴더>/sysval_v14.html"""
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

# ============================================================ t4. 평가 자료의 구성 (예로 따라가기)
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

band(548, 84); badge(4, 572, '목록으로 답하는 질문도 틀로 만든다', '예: 방류 승인 범주에서 목록으로 답하는 질문')
rect(28, 592, 250, 30, '#fdf5e2'); blank(36, 597, 34, '댐'); text(78, 612, '의', 11); blank(92, 597, 40, '연도'); text(138, 612, '방류 승인을 알려줘', 11, INK, 'start')
arrow(278, 607, 296, 607); rect(300, 592, 250, 30, '#fff'); text(425, 612, '소양강댐의 2017년 방류 승인을 알려줘', 11)
arrow(550, 607, 568, 607); rect(572, 592, 302, 30, '#fff'); chip(578, 597, 36, 20, '정답', '#cfe6cb', 10, bold=True); text(620, 612, '2건: 2017-08-24, 2017-08-27 승인', 10.5, INK, 'start')

band(640, 118); badge(5, 664, '글로 답하는 질문은 LLM으로 만들고 전문가가 거른다', 'Zhai 외의 방법')
doc(40, 684); text(57, 742, '규정, 기록 원문', 10.5)
arrow(82, 706, 112, 706); chip(116, 688, 190, 36, 'LLM이 질문과 표준 답을 생성', '#f3e9f5', 11, col=PUR)
arrow(306, 706, 336, 706); person(364, 692, ''); text(390, 704, '전문가가 선별', 11.5, INK, 'start'); text(390, 720, '쉽거나 모호한 문항을 제외', 10, '#555', 'start')
arrow(540, 706, 570, 706); card(574, 684, 220, 44, '#cfe6cb', '질문과 표준 답', '평가 자료에 추가')
text(600, 748, 'Zhai 외는 370문항 가운데 138문항을 이 방법으로 만들었다', 10.5, '#555')

band(766, 180); badge(6, 790, '문헌의 절차에 따라 평가 자료를 확정한다')
for k, (a_, bl, src) in enumerate([('기준 답의 확인', ['서로 다른 코드로 두 번 구하여 대조하고,', '담당자가 확인한다'], 'Kong 외'), ('예시와 겹치는 질문의 제외', ['프롬프트의 예시에 쓴 질문은', '평가 자료에 넣지 않는다'], 'Kong 외'), ('실제 질의의 추가', ['실무자의 실제 질의를 따로 모아', '틀로 만든 질문과 나누어 채점한다'], 'Kong 외 80개, Han 외 200개')]):
    x = 28 + k * 286; rect(x, 808, 274, 106, '#fff'); rect(x, 808, 274, 26, '#eef2f8'); text(x + 137, 826, a_, 12.5, NAVY, bold=True)
    for j, t in enumerate(bl): text(x + 137, 854 + j * 17, t, 11)
    chip(x + 62, 884, 150, 22, src, '#f4faf2', 10.5, GRN, GRN)
text(451, 934, '실제 질의에서는 정확도가 낮아진다: Kong 외 99.0% → 78.8%, Han 외 87.7% → 84.5%', 11.5, NAVY, bold=True)
flush('t4', W, 954)

# ============================================================ t5. 전체 시스템의 실행과 채점
W, H = 900, 520
band(8, 504)
text(451, 34, '평가 자료의 질문을 전체 시스템에 넣고, 마지막에 나온 답을 정답과 비교한다', 13.5, NAVY, bold=True)
rect(28, 56, 276, 22, '#eef2f8', '#9aa3b2', 0, 1); text(40, 72, '평가 자료', 11.5, NAVY, 'start', True); text(196, 72, '질문', 10, '#555'); text(274, 72, '정답', 10, '#555')
for k, (d, v) in enumerate(DAMS):
    y = 78 + k * 30; rect(28, y, 216, 30, '#fff', '#9aa3b2', 0, 1); rect(244, y, 60, 30, '#cfe6cb' if v else '#f6e9ef', '#9aa3b2', 0, 1)
    text(36, y + 19, '%s의 홍수기 제한수위는 얼마야?' % d, 9.5, INK, 'start'); text(274, y + 19, (v.split()[0] if v else '없음'), 10.5, INK if v else RED, bold=True)
text(166, 216, '⋮  (나머지 질문)', 10.5, '#555')
arrow(304, 110, 336, 140); text(322, 104, '질문', 10.5, NAVY, bold=True)
rect(338, 56, 300, 178, '#f4f5f7', '#9aa3b2', 10, 1.5); text(352, 76, '전체 시스템', 12.5, NAVY, 'start', True)
cyl(356, 88, 110, 48, '#fdf5e2', 'KG', None); cyl(486, 88, 136, 48, '#fdf5e2', '측정자료, 문서', None)
rect(352, 156, 272, 62, '#fff', '#9aa3b2', 8, 1.2); text(364, 174, '질의응답 6단계', 10.5, '#555', 'start')
for k in range(6):
    x = 362 + k * 43; rect(x, 182, 36, 26, QC[k], rx=5); text(x + 18, 200, str(k + 1), 12)
    if k < 5: arrow(x + 36, 195, x + 42, 195, sw=1.1)
arrow(411, 138, 467, 180, sw=1.2); arrow(554, 138, 510, 180, sw=1.2)
arrow(638, 150, 676, 150); card(680, 122, 194, 56, '#eef2f8', '최종 답', '시스템이 마지막에 낸 답')
o.append('<path d="M777,196 l84,30 l-84,30 l-84,-30 z" fill="#fff" stroke="#1f3a5f" stroke-width="2.2"/>'); text(777, 231, '정답과 같은가', 12, NAVY, bold=True); arrow(777, 178, 777, 195)
o.append('<path d="M304,168 H320 V262 H760 V256" fill="none" stroke="%s" stroke-width="2"/><path d="M754,258 l6,-10 l6,10 z" fill="%s"/>' % (GRN, GRN)); text(540, 278, '정답', 10.5, GRN, bold=True)
text(451, 312, '같은지를 판정하는 규칙은 답의 형태에 따라 다르다', 12, NAVY, bold=True)
for k, (a_, bl, src) in enumerate([('값, 목록으로 답하는 질문', ['프로그램이 비교한다', '기준 답과 같으면 정답'], 'Kong 외'), ('자료에 없는 질문', ['답을 거절하면 정답', '값을 지어내면 오답'], 'Kong 외'), ('글로 답하는 질문', ['LLM이 표준 답과 비교하여 채점한다', '점수가 0.5 이상이면 통과', '10%는 사람도 채점하여 일치도를 확인'], 'Zhai 외')]):
    x = 28 + k * 286; rect(x, 324, 274, 124, '#fff'); rect(x, 324, 274, 26, '#eef2f8'); text(x + 137, 342, a_, 12, NAVY, bold=True)
    for j, t in enumerate(bl): text(x + 137, 370 + j * 17, t, 11)
    chip(x + 92, 420, 90, 20, src, '#f4faf2', 10, GRN, GRN)
rect(28, 460, 846, 38, '#f4faf2', GRN, 8, 1.6); text(451, 484, '정확도 = 정답으로 판정된 질문 수 ÷ 전체 질문 수', 13.5, GRN, bold=True)
flush('t5', W, H)

# ============================================================ t6. 오류의 분류와 환류
W, H = 900, 590
band(8, 574)
text(451, 34, '틀린 답을 원인별로 분류하여 해당 부분을 수정하고, 같은 평가 자료로 다시 채점한다', 13.5, NAVY, bold=True)
chip(28, 72, 70, 36, '원자료', '#fff', 11.5); arrow(98, 90, 118, 90)
rect(122, 56, 124, 68, '#eef2f8', rx=8); text(184, 78, 'KG 구축', 12.5, NAVY, bold=True); text(184, 96, '온톨로지에 맞춰', 10.5); text(184, 110, '추출하고 적재', 10.5)
arrow(246, 90, 296, 90)
cyl(300, 58, 120, 64, '#fdf5e2', 'KG', 'Neo4j'); cyl(440, 58, 150, 64, '#fdf5e2', '저장소', '측정자료, 문서')
rect(626, 50, 248, 82, '#fff', RED, 8, 1.4); rect(626, 50, 248, 24, '#f6d5d5', RED, 8, 1.4); text(750, 67, '자료 없음', 11.5, RED, bold=True)
text(750, 94, '답이 든 자료가 KG와 저장소에 없음', 10.5); text(750, 112, '→ 자료를 넣고 KG 검증으로 확인한다', 10.5, NAVY, bold=True)
rarrow(626, 91, 594, 91)
rect(28, 152, 760, 84, '#f4f5f7', '#9aa3b2', 10, 1.5); text(42, 170, '질의응답 6단계', 12, NAVY, 'start', True)
chip(38, 186, 86, 34, '평가 자료', '#fdf5e2', 11, bold=True)
SX = [138 + k * 108 for k in range(6)]
for k in range(6):
    rect(SX[k], 186, 98, 34, QC[k], rx=6); text(SX[k] + 49, 208, '%d. %s' % (k + 1, QS[k]), 10.5); arrow(SX[k] - 12, 203, SX[k] - 2, 203, sw=1.3)
arrow(360, 124, SX[2] + 49, 184, sw=1.5); arrow(515, 124, SX[3] + 49, 184, sw=1.5)
arrow(776, 203, 798, 203, sw=1.5); card(800, 174, 74, 58, '#eef2f8', '채점', '그림 5')
rarrow(837, 174, 837, 134)
o.append('<line x1="837" y1="232" x2="837" y2="327" stroke="%s" stroke-width="2"/>' % RED); rarrow(837, 327, 778, 327, False)
for x, w, a_, bl, st in [(137, 423, '검색 실패', ['답이 든 자료가 있으나 찾지 못함', '→ 질문 해석의 프롬프트, 검증 규칙, 질의 틀, 조회 코드를 수정한다'], [0, 1, 2, 3]), (570, 206, '추론 오류, 지어낸 답', ['근거는 찾았으나 답이 틀림', '→ 계산식, 답변 프롬프트를 수정한다'], [4, 5])]:
    rect(x, 290, w, 74, '#fff', RED, 8, 1.4); rect(x, 290, w, 22, '#f6d5d5', RED, 8, 1.4); text(x + w / 2, 306, a_, 11, RED, bold=True)
    text(x + w / 2, 332, bl[0], 10.5); text(x + w / 2, 350, bl[1], 10 if w < 300 else 10.5, NAVY, bold=True)
    for k in st: rarrow(SX[k] + 49, 290, SX[k] + 49, 222)
o.append('<path d="M137,327 H81 V222" fill="none" stroke="%s" stroke-width="2.2"/><path d="M75,224 l6,-10 l6,10 z" fill="%s"/>' % (NAVY, NAVY))
text(28, 386, '고친 뒤 같은 평가 자료로 다시 채점한다', 11, NAVY, 'start', True); text(874, 386, '틀린 답의 세 원인은 Zhai 외의 분류이다', 11, RED, 'end', True)
rect(28, 404, 846, 160, '#fbfbfc', '#9aa3b2', 10, 1.2)
text(42, 426, '수정할 때마다 정확도를 비교한다', 12.5, NAVY, 'start', True)
for k, h in enumerate([34, 52, 62, 64]):
    x = 70 + k * 74; o.append('<rect x="%s" y="%s" width="44" height="%s" rx="3" fill="%s"/>' % (x, 520 - h, h, '#8a94a6' if k < 3 else GRN)); text(x + 22, 538, ['처음', '수정 1', '수정 2', '수정 3'][k], 10.5)
o.append('<line x1="56" y1="520" x2="370" y2="520" stroke="#44546a" stroke-width="1.5"/>')
text(210, 556, '막대의 높이는 설명을 위한 모양이며 실제 값이 아니다', 10, '#555')
rect(400, 420, 460, 60, '#fff'); text(630, 444, 'Kong 외: 틀린 5개를 단계별로 나누어', 11); text(630, 462, '오류가 질문 해석(4개)에 몰려 있음을 확인하였다', 11)
rect(400, 490, 460, 60, '#fff'); text(630, 514, 'Zhai 외: 틀린 답의 84%가 검색 실패와 자료 없음에서', 11); text(630, 532, '발생함을 확인하였다', 11)
flush('t6', W, H)

# ============================================================ 수식
def frac(a_, b_): return '<span class="fr"><span>%s</span><span>%s</span></span>' % (a_, b_)
EQ = {'e1': '정확도(%) = ' + frac('정답으로 판정된 질문 수', '전체 질문 수') + ' × 100',
      'e2': '범주 <i>c</i>의 정확도(%) = ' + frac('범주 <i>c</i>에서 정답으로 판정된 질문 수', '범주 <i>c</i>의 질문 수') + ' × 100',
      'e3': '통과율(%) = ' + frac('채점 점수가 기준값 이상인 답의 수', '글로 답하는 질문 수') + ' × 100',
      'e4': '<i>κ</i> = ' + frac('<i>p</i><sub>o</sub> − <i>p</i><sub>e</sub>', '1 − <i>p</i><sub>e</sub>'),
      'e5': '<i>p</i><sub>o</sub> = ' + frac('두 채점이 같은 문항 수', '함께 채점한 문항 수') + ' ,&nbsp;&nbsp;&nbsp; <i>p</i><sub>e</sub> = <i>a</i><sub>통과</sub> × <i>b</i><sub>통과</sub> + <i>a</i><sub>불통과</sub> × <i>b</i><sub>불통과</sub>'}
for k, v in EQ.items(): DIVS.append("<div><span id='%s' class='eq'>%s</span></div>" % (k, v))

open(os.path.join(OUT, 'sysval_v14.html'), 'w', encoding='utf-8').write(
    "<!doctype html><html><head><meta charset='utf-8'><style>body{margin:0;background:#fff}div{margin-bottom:30px}.eq{display:inline-block;padding:8px 14px;font-size:17px;color:#222;font-family:'WenQuanYi Zen Hei','Noto Sans CJK KR',sans-serif;white-space:nowrap}.fr{display:inline-flex;flex-direction:column;vertical-align:middle;text-align:center;margin:0 4px}.fr span:first-child{border-bottom:1.5px solid #222;padding:0 8px 4px}.fr span:last-child{padding:4px 8px 0}.eq i{font-family:'DejaVu Serif',serif}svg text{font-family:'WenQuanYi Zen Hei','Noto Sans CJK KR',sans-serif}</style></head><body>%s</body></html>" % ''.join(DIVS))
