#!/usr/bin/env python3
"""랩미팅 18판 그림: 검증 방법 네 가지(w1 Kong 외, w2 Zhai 외, w3 Han 외, w4 HERMES)와 본 연구(w5)를
같은 다섯 칸(① 평가 자료 → ② 시스템 → ③ 검증 → ④ 평가지표 → ⑤ 비교)으로 가로로 그린다.
사용: python3 build_sysval_figs_v18.py <출력 폴더>  →  <폴더>/sysval_v18.html"""
import os, sys
_d = os.path.dirname(os.path.abspath(__file__))
_s9 = open(os.path.join(_d, 'build_sysval_figs_v9.py'), encoding='utf-8').read()
exec(compile(_s9[:_s9.index("\nopen(os.path.join(OUT, 'sysval_v9.html')")], 'v9', 'exec'))
del DIVS[:]; del o[:]
PX = [(20, 214), (246, 104), (362, 232), (606, 136), (754, 126)]
HD = ['① 평가 자료', '② 시스템', '③ 검증', '④ 평가지표', '⑤ 비교']
def L(x, y, ls, sz=12, col=INK, anchor='middle', step=18, bold=False):
    for j, t in enumerate(ls): text(x, y + j * step, t, sz, col, anchor, bold)
def frame(h, sysname):
    for k, ((x, w), t) in enumerate(zip(PX, HD)):
        rect(x, 12, w, 30, NAVY, NAVY, 6); text(x + w / 2, 33, t, 13.5, '#fff', bold=True)
        rect(x, 48, w, h, '#fbfbfc', '#9aa3b2', 8, 1.5)
        if k < 4: arrow(x + w + 1, 48 + h / 2, PX[k + 1][0] - 2, 48 + h / 2, sw=2.4)
    x, w = PX[1]; rect(x + 10, 48 + h / 2 - 34, w - 20, 68, '#eef2f8', rx=8); L(x + w / 2, 48 + h / 2 - 4, sysname, 12.5, NAVY, bold=True)
    text(x + w / 2, 48 + h / 2 - 50, '질문을 넣음', 11, '#555'); text(x + w / 2, 48 + h / 2 + 56, '답이 나옴', 11, '#555')
def big(x, w, y, t, col=GRN, sz=22): text(x + w / 2, y, t, sz, col, bold=True)
def fr(cx, y, num, den, sz=12):
    w = max(len(num), len(den)) * sz * 0.95 + 10
    text(cx, y, num, sz); o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#222" stroke-width="1.5"/>' % (cx - w / 2, y + 7, cx + w / 2, y + 7)); text(cx, y + 24, den, sz)
def vb(x, w, y0, items, hmax=92):
    n = len(items); bw = min(34, (w - 16) / n - 8); gap = (w - n * bw) / (n + 1)
    for k, (t, v, hi) in enumerate(items):
        bx = x + gap + k * (bw + gap); hh = v / 100 * hmax
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="3" fill="%s"/>' % (bx, y0 - hh, bw, hh, GRN if hi else '#8a94a6'))
        text(bx + bw / 2, y0 - hh - 6, ('%.1f' % v) if v else '?', 12, INK, bold=bool(hi))
        for j, s in enumerate(t): text(bx + bw / 2, y0 + 16 + j * 14, s, 10.5, INK, bold=bool(hi))
    o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#44546a" stroke-width="1.4"/>' % (x + 6, y0, x + w - 6, y0))
def cmp2(x, w, y, a, b, ok, rule):
    chip(x + 12, y, w - 24, 26, a, '#eef2f8', 11.5); text(x + w / 2, y + 44, '비교', 11, '#555'); chip(x + 12, y + 52, w - 24, 26, b, '#cfe6cb', 11.5)
    chip(x + 40, y + 90, w - 80, 26, '정답' if ok else '오답', '#cfe6cb' if ok else '#f6d5d5', 12.5, GRN if ok else RED, GRN if ok else RED, True); text(x + w / 2, y + 136, rule, 11, '#555')

# ---------------------------------------------------------------- w1. 방법 1: 정답과 프로그램이 비교 (Kong 외)
H0 = 250; frame(H0, ['제안', '시스템'])
x, w = PX[0]; rect(x + 12, 60, w - 24, 46, '#fdf5e2'); text(x + w / 2, 79, '질문 틀 52개', 12, NAVY, bold=True); text(x + w / 2, 97, '"[현장]의 [센서] 평균은?"', 10.5)
arrow(x + w / 2, 108, x + w / 2, 124, sw=1.6); text(x + w / 2, 140, '빈칸에 이름을 넣어', 11); big(x, w, 168, '질문 500개', NAVY, 17)
rect(x + 12, 184, w - 24, 100, '#f4faf2', GRN, 6, 1.3); L(x + w / 2, 204, ['정답', '시스템을 쓰지 않고', '원자료에서 따로 계산', '(두 번 계산하여 대조)'], 11.5)
x, w = PX[2]; text(x + w / 2, 70, '프로그램이 수치를 비교', 12, NAVY, bold=True); cmp2(x, w, 84, '시스템의 답: 평균 55.2%', '정답: 57.1%', 0, '수치가 같아야 정답')
text(x + w / 2, 250, '자료에 없는 질문은', 11); text(x + w / 2, 266, '거절해야 정답', 11); text(x + w / 2, 288, '(예는 논문의 오답 사례)', 10, '#555')
x, w = PX[3]; text(x + w / 2, 76, '정확도', 13, NAVY, bold=True); fr(x + w / 2, 112, '정답인 질문 수', '전체 질문 수'); text(x + w / 2, 176, '495 ÷ 500', 12); big(x, w, 214, '99.0%'); L(x + w / 2, 250, ['실제 사용자 질문', '80개에서는 78.8%'], 10.5, '#555', step=15)
x, w = PX[4]; text(x + w / 2, 70, '다른 방식의 정확도', 11.5, NAVY, bold=True); vb(x, w, 236, [(['제안'], 99.0, 1), (['LLM이', '질의'], 80.8, 0), (['문서', '검색'], 37.6, 0)], 120)
flush('w1', 900, 310)

# ---------------------------------------------------------------- w2. 방법 2: 정답과 LLM이 비교 (Zhai 외)
frame(H0, ['제안', '시스템'])
x, w = PX[0]; chip(x + 12, 60, w - 24, 28, 'LLM이 문헌을 읽고 문항 생성', '#f3e9f5', 11, col=PUR); arrow(x + w / 2, 90, x + w / 2, 104, sw=1.6)
person(x + 40, 112, ''); L(x + 64, 122, ['전문가가 선별', '138문항'], 11.5, anchor='start', step=16)
text(x + w / 2, 166, '+ 기존 문제집 232문항', 11.5); big(x, w, 196, '370문항', NAVY, 17)
rect(x + 12, 212, w - 24, 72, '#f4faf2', GRN, 6, 1.3); L(x + w / 2, 234, ['정답', '문항마다 표준 답', '(객관식 204, 서술형 166)'], 11.5)
x, w = PX[2]; text(x + w / 2, 70, 'LLM이 답과 표준 답을 비교', 12, NAVY, bold=True)
chip(x + 12, 82, w - 24, 24, '시스템의 답 (글)', '#eef2f8', 11); chip(x + 12, 110, w - 24, 24, '표준 답 (글)', '#cfe6cb', 11); arrow(x + w / 2, 136, x + w / 2, 150, sw=1.6)
chip(x + 66, 152, w - 132, 26, 'LLM이 채점', '#f3e9f5', 11.5, col=PUR)
o.append('<rect x="%s" y="196" width="%s" height="14" rx="3" fill="#e3e6ec"/><rect x="%s" y="196" width="%s" height="14" rx="3" fill="#a9d3a3"/><line x1="%s" y1="190" x2="%s" y2="216" stroke="%s" stroke-width="2"/>' % (x + 30, w - 60, x + w / 2, (w - 60) / 2, x + w / 2, x + w / 2, NAVY))
text(x + 30, 228, '0', 10.5); text(x + w / 2, 228, '0.5', 10.5); text(x + w - 30, 228, '1', 10.5); text(x + w / 2, 248, '점수 0.5 이상이면 통과', 11.5, GRN, bold=True)
L(x + w / 2, 270, ['객관식은 프로그램이 비교', '문항의 10%는 사람도 채점 (일치도 κ 0.8)'], 10.5, '#555', step=15)
x, w = PX[3]; text(x + w / 2, 76, '통과율', 13, NAVY, bold=True); fr(x + w / 2, 112, '통과한 답의 수', '전체 문항 수'); big(x, w, 204, '80.5%')
x, w = PX[4]; text(x + w / 2, 70, 'LLM만 쓴 경우와', 11.5, NAVY, bold=True); vb(x, w, 236, [(['LLM만', '사용'], 64.9, 0), (['제안', '시스템'], 80.5, 1)], 120)
flush('w2', 900, 310)

# ---------------------------------------------------------------- w3. 방법 3: 전문가가 판정 (Han 외)
frame(H0, ['제안', '시스템'])
x, w = PX[0]; person(x + 36, 66, ''); L(x + 60, 78, ['실제 질의 200개', '(면담, 사용 기록)'], 11.5, anchor='start', step=16)
rect(x + 12, 118, w - 24, 34, '#fdf5e2'); text(x + w / 2, 140, '질문 틀로 만든 300개', 11.5); big(x, w, 184, '질문 500개', NAVY, 17)
rect(x + 12, 204, w - 24, 80, '#f6e9ef', '#8a3b5c', 6, 1.3); L(x + w / 2, 228, ['정답', '미리 만든 정답은', '논문에 제시되지 않음'], 11.5)
x, w = PX[2]; text(x + w / 2, 70, '전문가가 답을 읽고 판정', 12, NAVY, bold=True)
for k in range(3): person(x + 66 + k * 50, 92, '')
text(x + w / 2, 150, '전문가 3명', 12, NAVY, bold=True)
chip(x + 30, 166, 76, 28, '옳음', '#cfe6cb', 12.5, GRN, GRN, True); chip(x + w - 106, 166, 76, 28, '틀림', '#f6d5d5', 12.5, RED, RED, True)
L(x + w / 2, 222, ['정답과 비교하지 않고', '답의 내용을 직접 판단'], 11.5); L(x + w / 2, 268, ['시스템을 고칠 때마다', '전문가가 다시 읽어야 함'], 10.5, '#555', step=15)
x, w = PX[3]; text(x + w / 2, 76, '정확도', 13, NAVY, bold=True); fr(x + w / 2, 112, '옳다고 판정된 답', '전체 질문 수'); big(x, w, 204, '86.4%'); L(x + w / 2, 244, ['실제 질의 84.5%', '틀 질의 87.7%'], 10.5, '#555', step=15)
x, w = PX[4]; text(x + w / 2, 70, '일부만 쓴 경우와', 11.5, NAVY, bold=True); vb(x, w, 236, [(['KG만'], 48.4, 0), (['LLM만'], 73.5, 0), (['제안', '시스템'], 86.4, 1)], 120)
flush('w3', 900, 310)

# ---------------------------------------------------------------- w4. 방법 4: 정답 없이 근거와 대조 (HERMES)
frame(H0, ['KG에서', '근거를 찾아', '답하는 시스템'])
x, w = PX[0]; person(x + 36, 70, ''); L(x + 60, 82, ['분야 전문가가', '질문을 작성'], 11.5, anchor='start', step=16); big(x, w, 150, '질문 10개', NAVY, 17)
rect(x + 12, 172, w - 24, 112, '#f6e9ef', '#8a3b5c', 6, 1.3); L(x + w / 2, 196, ['정답', '만들지 않음', '', '답과 함께 시스템이', '찾아온 근거를 기록'], 11.5)
x, w = PX[2]; text(x + w / 2, 70, 'LLM이 답을 근거와 대조', 12, NAVY, bold=True)
chip(x + 12, 82, w - 24, 24, '답을 낱개 주장으로 나눔', '#f3e9f5', 11, col=PUR); arrow(x + w / 2, 108, x + w / 2, 120, sw=1.6)
rect(x + 12, 122, w - 24, 44, '#fff', '#9aa3b2', 6, 1.2); L(x + w / 2, 140, ['주장: "두 종은 아르헨티나', '해안에서 연구되었다"'], 10.5, step=14)
rect(x + 12, 170, w - 24, 44, '#fdf5e2', '#b08a2e', 6, 1.2); L(x + w / 2, 188, ['찾아온 근거: 두 종이', '연구되었다 (장소는 없음)'], 10.5, step=14)
chip(x + 30, 222, w - 60, 26, '부분만 뒷받침됨', '#fdf5e2', 12, '#b07a12', '#b07a12', True); L(x + w / 2, 270, ['답이 맞는지가 아니라', '근거에서 나왔는지를 확인'], 10.5, '#555', step=15)
x, w = PX[3]; text(x + w / 2, 76, '근거 충실도', 13, NAVY, bold=True); fr(x + w / 2, 112, '뒷받침된 주장 수', '전체 주장 수', 11.5); text(x + w / 2, 176, '평균', 12); big(x, w, 212, '0.50')
x, w = PX[4]; text(x + w / 2, 70, '답을 만드는 LLM끼리', 11, NAVY, bold=True); vb(x, w, 236, [(['가장', '낮은 LLM'], 17, 0), (['가장', '좋은 조합'], 95, 1)], 120)
o[-1] = o[-1]
text(x + w / 2, 290, '(값은 0.17, 0.95)', 10, '#555')
flush('w4', 900, 310)

# ---------------------------------------------------------------- w5. 본 연구
H1 = 250; frame(H1, ['본 연구의', '시스템'])
text(PX[1][0] + PX[1][1] / 2, 262, 'KG, 저장소,', 10, '#555'); text(PX[1][0] + PX[1][1] / 2, 276, '질의응답 6단계', 10, '#555')
x, w = PX[0]; cyl(x + 14, 56, 74, 50, '#fdf5e2', '원자료', None); L(x + 96, 76, ['별표3, 승인 기록,', '측정자료'], 10.5, anchor='start', step=15)
arrow(x + w / 2, 104, x + w / 2, 116, sw=1.6); chip(x + 12, 118, w - 24, 26, 'LLM이 질문과 정답을 생성', '#f3e9f5', 11, col=PUR)
arrow(x + w / 2, 146, x + w / 2, 158, sw=1.6); person(x + 40, 166, ''); L(x + 64, 176, ['전문가가 검토', '틀리거나 모호한 것 제외'], 11, anchor='start', step=16)
rect(x + 12, 216, w - 24, 68, '#f4faf2', GRN, 6, 1.3); L(x + w / 2, 238, ['평가 자료', '질문과 정답의 묶음', '(자료에 없는 질문 포함)'], 11.5)
x, w = PX[2]; text(x + w / 2, 70, 'LLM이 답과 정답을 비교', 12, NAVY, bold=True)
chip(x + 12, 82, w - 24, 24, '시스템의 답', '#eef2f8', 11); chip(x + 12, 110, w - 24, 24, '평가 자료의 정답', '#cfe6cb', 11); arrow(x + w / 2, 136, x + w / 2, 150, sw=1.6)
chip(x + 56, 152, w - 112, 26, 'LLM이 판정', '#f3e9f5', 11.5, col=PUR)
chip(x + 30, 190, 76, 28, '정답', '#cfe6cb', 12.5, GRN, GRN, True); chip(x + w - 106, 190, 76, 28, '오답', '#f6d5d5', 12.5, RED, RED, True)
L(x + w / 2, 242, ['자료에 없는 질문은 거절하면 정답', '일부 문항은 사람도 채점하여', 'LLM의 판정을 확인'], 10.5, '#555', step=15)
x, w = PX[3]; text(x + w / 2, 76, '정확도', 13, NAVY, bold=True); fr(x + w / 2, 112, '정답인 질문 수', '전체 질문 수'); L(x + w / 2, 190, ['전체와', '질문 범주별로', '산출'], 11.5)
x, w = PX[4]; text(x + w / 2, 70, 'LLM만 쓴 경우와', 11.5, NAVY, bold=True); vb(x, w, 236, [(['LLM만', '사용'], 0, 0), (['본 연구의', '시스템'], 0, 1)], 120)
for k in range(2): o.append('<rect x="%s" y="%s" width="34" height="%s" rx="3" fill="none" stroke="%s" stroke-width="1.6" stroke-dasharray="5 3"/>' % (PX[4][0] + 19.3 + k * 53.3, 236 - [60, 100][k], [60, 100][k], '#8a94a6' if k == 0 else GRN))
text(x + w / 2, 290, '(같은 평가 자료로 비교)', 10, '#555')
# 예
chip(20, 316, 30, 18, '예', '#f5a623', 10, '#b07a12', '#fff', True); text(58, 329, '시스템이 실제로 낸 답과 판정 (2026-11-13 실행 기록의 질문, 당시에는 사람이 읽고 판정)', 11, '#555', 'start')
X = [20, 320, 610, 780, 880]
for j, t in enumerate(['질문', '시스템의 답 (요약)', '정답', '판정']): rect(X[j], 338, X[j + 1] - X[j], 22, '#eef2f8', '#9aa3b2', 0, 1); text((X[j] + X[j + 1]) / 2, 354, t, 11, NAVY, bold=True)
for k, (q, a_, g, v, ok) in enumerate([('충주댐 제한수위 근거 규정이 뭐야?', '"홍수기 제한수위는 138.0 EL.m이다"', '138.0 EL.m, 별표3', '정답', 1), ('광동댐 홍수기 제한수위 알려줘', '"자료는 시스템에 존재하지 않습니다"', '자료에 없음', '정답 (거절)', 1), ('충주댐 2020년이랑 2011년 홍수 운영 비교해줘', '"2020년의 운영 기록이 없어 비교 불가"', '2020년 기록은 있음', '오답', 0)]):
    yy = 360 + k * 30
    for j in range(4): rect(X[j], yy, X[j + 1] - X[j], 30, ('#fff' if j < 3 else ('#cfe6cb' if ok else '#f6d5d5')), '#9aa3b2', 0, 1)
    text(X[0] + 8, yy + 20, q, 11, INK, 'start'); text(X[1] + 8, yy + 20, a_, 11, INK, 'start'); text(X[2] + 8, yy + 20, g, 11, INK, 'start'); text((X[3] + X[4]) / 2, yy + 20, v, 11.5, GRN if ok else RED, bold=True)
text(450, 470, '세 질문으로 계산하면 정확도 = 2 ÷ 3 = 67%', 12.5, NAVY, bold=True)
flush('w5', 900, 484)

# ---------------------------------------------------------------- w6. 본 연구: 검증 결과를 시스템의 수정에 쓰는 순환
rect(20, 12, 860, 30, NAVY, NAVY, 6); text(450, 33, '틀린 답을 원인별로 나누어 해당 부분을 고치고, 같은 평가 자료로 다시 검증한다', 13.5, '#fff', bold=True)
chip(20, 78, 100, 52, '평가 자료', '#f4faf2', 12.5, GRN, NAVY, True); arrow(121, 104, 148, 104, sw=2.4)
rect(150, 56, 380, 96, '#fbfbfc', '#9aa3b2', 8, 1.5); text(164, 76, '본 연구의 시스템', 12, NAVY, 'start', True)
rect(164, 86, 110, 54, '#fdf5e2', rx=8); L(219, 108, ['KG, 저장소'], 12, NAVY, bold=True); text(219, 128, '(KG 구축의 결과)', 9.5, '#555')
rect(286, 86, 110, 54, '#eef2f8', rx=8); L(341, 108, ['질문 해석,', '조회'], 12, NAVY, bold=True, step=17)
rect(408, 86, 110, 54, '#f3e9f5', rx=8); L(463, 108, ['계산,', '답변 생성'], 12, NAVY, bold=True, step=17)
arrow(274, 113, 284, 113, sw=1.6); arrow(396, 113, 406, 113, sw=1.6)
arrow(531, 104, 558, 104, sw=2.4); chip(560, 78, 110, 52, 'LLM이 판정', '#f3e9f5', 12.5, PUR, NAVY, True); arrow(671, 104, 698, 104, sw=2.4)
rect(700, 62, 180, 84, '#fbfbfc', '#9aa3b2', 8, 1.5); text(790, 90, '정확도', 14, GRN, bold=True); text(790, 114, '틀린 답의 목록', 12.5, RED, bold=True); text(790, 134, '(그림 4의 검증)', 10, '#555')
o.append('<line x1="790" y1="146" x2="790" y2="198" stroke="%s" stroke-width="2.4"/><path d="M783,196 l7,12 l7,-12 z" fill="%s"/>' % (RED, RED)); text(800, 178, '원인별로 나눔', 11, RED, 'start', True)
CA = [(164, '자료 없음', ['답이 든 자료가', 'KG와 저장소에 없음'], 'KG와 저장소에 자료를 넣는다', 219), (350, '찾지 못함', ['자료는 있으나', '시스템이 가져오지 못함'], '질문 해석과 조회를 고친다', 341), (536, '답을 잘못 씀', ['근거는 가져왔으나', '답이 틀림'], '계산과 답변 생성을 고친다', 463)]
for x, a_, bl, fix, tx in CA:
    rect(x, 210, 174, 104, '#fff', RED, 8, 1.6); rect(x, 210, 174, 26, '#f6d5d5', RED, 8, 1.6); text(x + 87, 228, a_, 12.5, RED, bold=True); L(x + 87, 256, bl, 11, step=16); text(x + 87, 302, fix, 11, NAVY, bold=True)
    o.append('<line x1="%s" y1="210" x2="%s" y2="144" stroke="%s" stroke-width="2" stroke-dasharray="6 3"/><path d="M%s,146 l6,-11 l6,11 z" fill="%s"/>' % (x + 87, tx, RED, tx - 6, RED))
o.append('<path d="M700,262 H716" stroke="%s" stroke-width="2" fill="none"/>' % RED)
o.append('<path d="M790,210 V262 H712" fill="none" stroke="%s" stroke-width="2"/><path d="M714,256 l-11,6 l11,6 z" fill="%s"/>' % (RED, RED))
o.append('<path d="M164,262 H70 V132" fill="none" stroke="%s" stroke-width="2.4"/><path d="M63,134 l7,-12 l7,12 z" fill="%s"/>' % (NAVY, NAVY))
L(28, 284, ['고친 뒤 같은 평가 자료로', '다시 검증하여', '정확도를 비교'], 11, NAVY, 'start', 16, True)
rect(20, 334, 860, 44, '#fdf5e2', '#b08a2e', 8, 1.2); chip(30, 347, 30, 18, '예', '#f5a623', 10, '#b07a12', '#fff', True)
text(70, 352, '그림 4의 셋째 질문: 2020년의 운영 기록이 자료에 있는데 "없다"고 답함 → 찾지 못함 → 질문 해석과 조회를 고친 뒤 다시 검증', 11.5, INK, 'start')
text(70, 369, '세 원인의 구분은 Zhai 외(2026)의 오류 분류를 따른 것이다 (검색 실패 46%, 자료 없음 38%, 추론 오류와 지어낸 답 16%)', 10.5, '#555', 'start')
flush('w6', 900, 390)

open(os.path.join(OUT, 'sysval_v18.html'), 'w', encoding='utf-8').write(
    "<!doctype html><html><head><meta charset='utf-8'><style>body{margin:0;background:#fff}div{margin-bottom:30px}svg text{font-family:'WenQuanYi Zen Hei','Noto Sans CJK KR',sans-serif}</style></head><body>%s</body></html>" % ''.join(DIVS))
