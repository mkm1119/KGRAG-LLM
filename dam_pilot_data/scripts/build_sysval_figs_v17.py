#!/usr/bin/env python3
"""랩미팅 17판 그림: 네 축의 도출(a1), HERMES(h1), GRADES(g1), 본 연구 시스템의 조건(c1), 추론(i1), 적용(p1), 수식(e6 근거 충실도, e7 F1).
Kong 외, Zhai 외 그림(u1, u2)과 환류 그림(u5), 수식 e1, e4, e5, x2는 build_sysval_figs_v16.py의 것을 그대로 쓴다.
사용: python3 build_sysval_figs_v17.py <출력 폴더>  →  <폴더>/sysval_v17.html"""
import os, sys
_d = os.path.dirname(os.path.abspath(__file__))
_s9 = open(os.path.join(_d, 'build_sysval_figs_v9.py'), encoding='utf-8').read()
exec(compile(_s9[:_s9.index("\nopen(os.path.join(OUT, 'sysval_v9.html')")], 'v9', 'exec'))
_s14 = open(os.path.join(_d, 'build_sysval_figs_v14.py'), encoding='utf-8').read()
exec(_s14[_s14.index("QS = ['질문 해석'"):_s14.index("# ============================================================ t4.")])
del DIVS[:]; del o[:]
def src(x, y, t, w=None): w = w or (len(t) * 9.6 + 14); chip(x, y, w, 18, t, '#f4faf2', 9.5, GRN, GRN); return w
def srcs(x, y, ts):
    for t in ts: x += src(x, y, t) + 4
def hd(x, y, w, h, t, fill='#fff', st='#44546a'): rect(x, y, w, h, fill, st); rect(x, y, w, 24, '#eef2f8', st); text(x + w / 2, y + 17, t, 11.5, NAVY, bold=True)
def ex(x, y, t): chip(x, y, 30, 18, '예', '#f5a623', 10, '#b07a12', '#fff', True); text(x + 38, y + 13, t, 10.5, '#555', 'start')
def lines(x, y, ls, sz=10.5, col=INK, anchor='start', step=16, bold=False):
    for j, t in enumerate(ls): text(x, y + j * step, t, sz, col, anchor, bold)
def fracs(cx, y, num, den, sz=11.5):
    w = max(len(num), len(den)) * sz * 0.92 + 14
    text(cx, y, num, sz); o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#222" stroke-width="1.4"/>' % (cx - w / 2, y + 6, cx + w / 2, y + 6)); text(cx, y + 21, den, sz); return w

# ============================================================ a1. 네 축
W, H = 900, 500
band(8, 484); text(451, 34, '문헌 11편의 검증 방법은 네 가지에서 서로 다르다', 13.5, NAVY, bold=True)
AX = [('A', '무엇을 평가하는가', [('① 마지막 답이 맞는가', ['Kong', 'Zhai', 'Han', 'Kommineni', 'OntoDSMS']), ('② 답이 찾아온 근거를 따르는가', ['HERMES', 'GraphAide', 'Huaman']), ('③ 단계별 출력이 맞는가', ['GRADES', 'Han', 'Zhai'])]),
      ('B', '무엇에 비추어 판정하는가', [('미리 만든 정답', ['Kong', 'Zhai', 'Kommineni', 'OntoDSMS']), ('정답 없이, 검색된 근거', ['HERMES', 'GraphAide']), ('정답 없이, 사람의 판단', ['Han', 'GRADES'])]),
      ('C', '누가 채점하는가', [('프로그램', ['Kong', 'Zhai', 'OntoDSMS']), ('LLM', ['Zhai', 'HERMES', 'Kommineni']), ('사람', ['Han', 'GRADES', 'Kommineni'])]),
      ('D', '평가 자료를 어떻게 만드는가', [('전문가가 작성한 질문', ['HERMES', 'GRADES']), ('질문 틀에 값을 채움', ['Kong', 'Han']), ('LLM 생성 뒤 전문가 선별', ['Zhai', 'Kommineni']), ('실제 질의', ['Kong', 'Han'])])]
for i, (k, nm, ops) in enumerate(AX):
    y = 52 + i * 108; rect(28, y, 150, 96, '#eef2f8', rx=8); o.append('<circle cx="52" cy="%s" r="13" fill="%s"/>' % (y + 24, NAVY)); text(52, y + 29, k, 13, '#fff', bold=True)
    for j, t in enumerate(nm.split(' ', 1) if len(nm) > 9 else [nm]): text(103, y + 58 + j * 17 - (8 if len(nm) > 9 else 0), t, 12, NAVY, bold=True)
    cw = (874 - 190) / len(ops)
    for j, (t, ps) in enumerate(ops):
        x = 190 + j * cw; rect(x, y, cw - 8, 96, '#fff'); text(x + (cw - 8) / 2, y + 26, t, 11.5 if len(ops) < 4 else 10.5, NAVY, bold=True)
        xx = x + 8; yy = y + 42
        for p_ in ps:
            w_ = len(p_) * 6.6 + 14
            if xx + w_ > x + cw - 14: xx = x + 8; yy += 22
            chip(xx, yy, w_, 18, p_, '#f4faf2', 9.5, GRN, GRN); xx += w_ + 4
flush('a1', W, H)

# ============================================================ h1. HERMES
W, H = 900, 640
band(8, 96); badge(1, 32, '평가 자료: 분야 전문가가 만든 질문(CQ) 10개', '정답은 만들지 않는다')
for k, (t, n) in enumerate([('질문 10개', '#fdf5e2'), ('KG 6개', '#fdf5e2'), ('답을 만드는 LLM 4개', '#f3e9f5')]):
    chip(60 + k * 200, 56, 160, 34, t, n, 11.5, bold=True)
    if k < 2: text(240 + k * 200, 78, '×', 16, NAVY, bold=True)
text(680, 78, '=  240번 실행하여 답을 얻음', 12, NAVY, 'start', True)
band(116, 300); badge(2, 140, '채점: 답을 낱개 주장으로 나누고, 주장마다 검색된 근거와 대조한다')
chip(28, 166, 110, 40, '시스템의 답', '#eef2f8', 11.5, col=NAVY, bold=True); arrow(138, 186, 166, 186)
chip(170, 166, 150, 40, 'LLM이 낱개 주장으로 나눔', '#f3e9f5', 10.5, col=PUR); arrow(320, 186, 348, 186)
for k in range(3): chip(352, 160 + k * 18, 110, 16, '주장 %d' % (k + 1), '#fff', 9.5)
arrow(462, 186, 490, 186)
chip(494, 166, 170, 40, '검색된 트리플과 대조 (LLM)', '#f3e9f5', 10.5, col=PUR); arrow(664, 186, 692, 186)
for k, (t, c, f) in enumerate([('뒷받침됨', GRN, '#cfe6cb'), ('부분', '#b07a12', '#fdf5e2'), ('뒷받침 안 됨', RED, '#f6d5d5')]): chip(696, 158 + k * 21, 150, 18, t, f, 10, c, c, True)
ex(28, 232, '논문에 실린 예')
X = [28, 300, 610, 874]
for j, t in enumerate(['검색된 트리플', '답에 들어 있는 주장', '판정']): rect(X[j], 256, X[j + 1] - X[j], 18, '#eef2f8', '#9aa3b2', 0, 1); text((X[j] + X[j + 1]) / 2, 269, t, 10, NAVY, bold=True)
for j in range(3): rect(X[j], 274, X[j + 1] - X[j], 62, '#fff' if j < 2 else '#fdf5e2', '#9aa3b2', 0, 1)
lines(36, 292, ['분변 관찰 —(연구됨)→', 'LOBOS MARINOS DE UN PELO (바다사자의 한 종)', '분변 관찰 —(연구됨)→', 'LOBOS MARINOS DE DOS PELOS (다른 한 종)'], 9.5, step=13)
lines(308, 298, ['"두 종은 아르헨티나 해안과 인근 섬에서', '연구되었다"'], 10.5)
lines(618, 292, ['부분: 연구되었다는 것은 트리플에 있으나', '"아르헨티나 해안과 인근 섬"은 없음', '→ 엄격한 지표에는 0, 가중 지표에는 0.5'], 9.5, step=14)
lines(28, 362, ['정답이 없어도 채점할 수 있다. 재는 것은 답이 맞는지가 아니라, 답이 찾아온 근거에서 나왔는지이다.', '근거의 단위가 글 조각이 아니라 KG의 트리플이라는 점이 RAGAS의 충실성 지표와 다르다(저자 설명).'], 10.5, '#555')
band(428, 100); badge(3, 452, '평가지표: 근거 충실도 (Grounding Fidelity)')
rect(30, 468, 420, 52, '#fff', '#9aa3b2', 8, 1.3); w = fracs(270, 492, '뒷받침된 주장의 수', '답에 들어 있는 주장의 수'); text(270 - w / 2 - 12, 502, '=', 13); text(44, 500, 'GF(엄격)', 12, NAVY, 'start', True)
rect(458, 468, 414, 52, '#fff', '#9aa3b2', 8, 1.3); lines(472, 488, ['전체 평균 0.50 (가중 지표)', '가장 좋은 조합 0.95, 가장 낮은 LLM의 평균 0.17'], 11, GRN, bold=True, step=18)
band(540, 92); badge(4, 564, '저자가 밝힌 한계')
for k, t in enumerate(['답을 만든 LLM이 판정도 한다. 자기 답에 후하게 판정할 수 있다', '판정 결과를 사람의 판단과 대조하지 않았다']): chip(28 + k * 428, 582, 418, 34, t, '#f6e9ef', 10.5)
flush('h1', W, H)

# ============================================================ g1. GRADES
W, H = 900, 560
band(8, 96); badge(1, 32, '평가 자료: 연구팀이 만든 질문 15개', '분야 학자 2명이 검토')
lines(60, 70, ['시스템이 잘 모르는 드문 대상을 묻는 질문 위주로 구성', '단계마다 채점에 쓸 정답이나 판단을 전문가가 만든다'], 11, step=17)
band(116, 260); badge(2, 140, '채점: 파이프라인의 단계마다 따로 평가한다')
ST = [('단계 1. 정보 추출', '질문에서 대상과 유형을 뽑음', ['전문가가 만든 정답과 비교'], ['정밀도 0.47', '재현율 0.69', 'F1 0.56']), ('단계 2. 엔티티 연결', '뽑은 대상을 KG의 개체와 연결', ['전문가가 상위 10개의', '관련성을 판단'], ['평균 정밀도', '0.326, 0.32']), ('단계 3. 문장화', '찾은 트리플을 문장으로 바꿈', ['50문장씩 뽑아', '사람이 오류를 분류'], ['틀린 문장의 비율', '0.25~0.32']), ('마지막 답', '질문에 맞는 답인가', ['전문가 2명이 판단'], ['전문가 간 일치도', 'κ 0.315, 0.154'])]
for k, (a_, b_, how, res) in enumerate(ST):
    x = 28 + k * 214; hd(x, 162, 204, 210, a_, '#fff'); text(x + 102, 204, b_, 10.5, '#555')
    if k < 3: arrow(x + 204, 174, x + 212, 174, sw=1.4)
    rect(x + 10, 216, 184, 56, '#f4f5f7', '#c9ced8', 6, 1); text(x + 20, 232, '채점', 10, NAVY, 'start', True); lines(x + 102, 246, how, 10.5, anchor='middle', step=15)
    rect(x + 10, 280, 184, 82, '#f4faf2', GRN, 6, 1.2); text(x + 20, 296, '결과', 10, GRN, 'start', True); lines(x + 102, 316, res, 11, GRN, 'middle', 17, True)
band(392, 152); badge(3, 414, '저자의 결론')
for k, (t, u) in enumerate([('마지막 답만 평가하면 부족하다', '여러 단계로 된 파이프라인이라, 앞 단계가 틀리면 뒤 단계도 틀린다. 단계 1의 결과가 좋았던 질문에서 단계 2도 잘 되었다'), ('LLM으로만 평가하면 위험하다', 'LLM의 한계를 보완하려는 시스템을 LLM으로만 평가하면 같은 약점이 평가에도 들어간다'), ('사람의 판단도 일치하지 않을 수 있다', '마지막 답에 대한 전문가 두 명의 판단이 달라 세 번째 전문가가 판정하였다')]):
    y = 430 + k * 36; chip(28, y, 250, 30, t, '#fdf5e2', 11, bold=True); text(288, y + 19, u, 10, INK, 'start')
flush('g1', W, H)

# ============================================================ c1. 본 연구 시스템의 조건
W, H = 900, 560
band(8, 544); text(451, 34, '본 연구의 시스템과, 검증 방법을 정하는 데 관계되는 성질', 13.5, NAVY, bold=True)
chip(28, 64, 70, 36, '원자료', '#fff', 11.5); arrow(98, 82, 118, 82)
rect(122, 54, 124, 56, '#eef2f8', rx=8); text(184, 76, 'KG 구축', 12.5, NAVY, bold=True); text(184, 94, '온톨로지 기준', 10.5); arrow(246, 82, 276, 82)
cyl(280, 52, 120, 60, '#fdf5e2', 'KG', 'Neo4j'); cyl(420, 52, 150, 60, '#fdf5e2', '저장소', '측정자료, 문서')
rect(28, 132, 846, 76, '#f4f5f7', '#9aa3b2', 10, 1.5); text(42, 150, '질의응답 6단계', 12, NAVY, 'start', True)
chip(38, 162, 52, 34, '질문', '#fff', 11.5)
SX = [104 + k * 128 for k in range(6)]
for k in range(6): rect(SX[k], 162, 114, 34, QC[k], rx=6); text(SX[k] + 57, 184, '%d. %s' % (k + 1, QS[k]), 11.5); arrow(SX[k] - 14, 179, SX[k] - 2, 179, sw=1.4)
arrow(340, 114, SX[2] + 57, 160, sw=1.4); arrow(495, 114, SX[3] + 57, 160, sw=1.4)
ex(28, 222, '시스템이 실제로 낸 답 (2026-11-13 실행 기록)')
rect(28, 246, 846, 86, '#fff'); text(40, 266, '질문: 충주댐 제한수위 근거 규정이 뭐야?', 11, NAVY, 'start', True)
lines(40, 286, ['답: 충주댐의 홍수기 제한수위는 138.0 EL.m이다 [CRI:CR-02]. 이 수위는 기후에너지환경부 훈령 제42호, 시행 2026-07-08에 따른', '    댐과 보 등의 연계운영규정 별표 3에 명시되어 있다 [EVI:LAW:별표3].'], 10.5, step=17)
text(40, 324, '질문: 광동댐 홍수기 제한수위 알려줘  →  답: 광동댐의 홍수기 제한수위에 대한 자료는 현재 시스템에 존재하지 않습니다.', 10.5, INK, 'start')
PR = [('가', '답의 형태가 세 가지이다', '값(138.0 EL.m), 목록(승인 2건), 글(비교, 요약)'), ('나', '답에 출처를 붙인다', '[CRI:CR-02], [EVI:LAW:별표3]처럼 근거의 번호를 답에 적는다'), ('다', '자료에 없으면 거절한다', '광동댐의 예처럼 "자료에 없음"이라고 답한다'), ('라', '여섯 단계를 차례로 거친다', '단계마다 출력(의도, 조회 결과, 근거 묶음, 답)이 기록된다'), ('마', '원자료를 가지고 있다', '별표3, 방류 승인 기록, 측정자료에서 정답을 직접 찾을 수 있다'), ('바', '전문가의 시간이 제한된다', '답을 매번 읽고 판정할 전문가를 두기 어렵다')]
for k, (c, a_, b_) in enumerate(PR):
    x = 28 + (k % 2) * 428; y = 346 + (k // 2) * 64; rect(x, y, 418, 56, '#fff', '#9aa3b2', 8, 1.3); o.append('<circle cx="%s" cy="%s" r="13" fill="%s"/>' % (x + 24, y + 28, '#f5a623')); text(x + 24, y + 33, c, 12, '#fff', bold=True)
    text(x + 46, y + 23, a_, 12, NAVY, 'start', True); text(x + 46, y + 43, b_, 10, INK, 'start')
flush('c1', W, H)

# ============================================================ i1. 추론
W, H = 900, 520
band(8, 504); text(451, 34, '시스템의 성질에서 축마다 선택을 정한다', 13.5, NAVY, bold=True)
for x, w, t in [(28, 250, '시스템의 성질 (그림 5)'), (300, 330, '선택'), (652, 222, '근거가 되는 문헌')]: rect(x, 50, w, 22, '#eef2f8', '#9aa3b2', 6, 1); text(x + w / 2, 66, t, 11, NAVY, bold=True)
RW = [('가, 마', '답이 값·목록·글이고 원자료가 있다', 'A① 마지막 답을 정답과 비교한다', '정답은 원자료에서 만든다 (축 B)', ['Kong', 'OntoDSMS']),
      ('나', '답에 출처를 붙인다', 'A② 답이 근거를 따르는지 평가한다', '정답 없이 근거 묶음과 대조한다 (축 B)', ['HERMES', 'Huaman']),
      ('라', '여섯 단계를 거치고 출력이 남는다', 'A③ 단계 1의 출력을 따로 평가한다', '틀린 답이 어느 단계에서 났는지 알기 위함', ['GRADES', 'Han']),
      ('가, 바', '글은 프로그램으로 비교할 수 없다', 'C. 값·목록은 프로그램, 글은 LLM이 채점', 'LLM 채점은 일부를 사람과 대조한다', ['Kong', 'Zhai', 'Kommineni']),
      ('바', '전문가가 매번 판정할 수 없다', 'C. 사람은 채점하지 않고 대조에만 참여', '시스템을 고칠 때마다 다시 채점하여야 함', ['Han', 'GRADES']),
      ('다, 마', '자료의 범위가 정해져 있다', 'D. LLM이 원자료로 질문을 만들고 사람이 선별', '자료에 없는 질문과 실제 질의를 함께 넣는다', ['Zhai', 'Kommineni', 'Kong'])]
for k, (c, a_, s1, s2, ps) in enumerate(RW):
    y = 82 + k * 68; rect(28, y, 250, 58, '#fff', '#9aa3b2', 8, 1.3); chip(36, y + 8, 42, 18, c, '#f5a623', 10, '#b07a12', '#fff', True); text(40, y + 44, a_, 10.5, INK, 'start')
    arrow(278, y + 29, 298, y + 29); rect(300, y, 330, 58, '#f4faf2', GRN, 8, 1.4); text(312, y + 24, s1, 11.5, GRN, 'start', True); text(312, y + 44, s2, 10, INK, 'start')
    rect(652, y, 222, 58, '#fff', '#9aa3b2', 8, 1.3); xx = 660
    for p_ in ps: w_ = len(p_) * 6.6 + 14; chip(xx, y + 20, w_, 18, p_, '#f4faf2', 9.5, GRN, GRN); xx += w_ + 4
flush('i1', W, H)

# ============================================================ p1. 적용
W, H = 900, 690
band(8, 150); badge(1, 32, '평가 자료를 만든다', '한 건은 질문, 정답, 그리고 질문의 의도와 댐')
cyl(28, 58, 100, 60, '#fdf5e2', '원자료', None); arrow(128, 88, 150, 88)
chip(154, 70, 170, 36, 'LLM이 원자료로 질문을 생성', '#f3e9f5', 10.5, col=PUR); arrow(324, 88, 346, 88)
chip(350, 70, 150, 36, '원자료의 값을 정답으로', '#cfe6cb', 10.5); arrow(500, 88, 522, 88)
person(546, 74, ''); text(570, 84, '전문가가 선별', 11, INK, 'start'); text(570, 100, '모호한 문항 제외', 9.5, '#555', 'start'); arrow(668, 88, 690, 88)
chip(694, 70, 180, 36, '평가 자료', '#fdf5e2', 12, bold=True)
text(451, 136, '자료에 없는 것을 묻는 질문과 실무자의 실제 질의를 함께 넣는다', 10.5, '#555')
band(170, 196); badge(2, 194, '질문을 전체 시스템에 넣고, 세 가지를 채점한다')
rect(28, 214, 846, 50, '#f4f5f7', '#9aa3b2', 10, 1.5)
chip(38, 222, 52, 34, '질문', '#fff', 11.5)
for k in range(6): rect(SX[k], 222, 114, 34, QC[k], rx=6); text(SX[k] + 57, 244, '%d. %s' % (k + 1, QS[k]), 11.5); arrow(SX[k] - 14, 239, SX[k] - 2, 239, sw=1.4)
CP = [(SX[0] + 57, 28, 'A③ 해석이 맞는가', '단계 1이 낸 의도와 댐을', '평가 자료의 의도와 댐과 비교', '프로그램'), (SX[2] + 121, 314, 'A② 답이 근거를 따르는가', '답의 주장마다 근거 묶음에', '뒷받침하는 내용이 있는지 판정', 'LLM'), (SX[5] + 57, 600, 'A① 마지막 답이 맞는가', '값·목록은 정답과 비교,', '글은 LLM이 정답과 비교하여 채점', '프로그램, LLM')]
o.append('<path d="M%s,256 v8 h256 v-8" fill="none" stroke="#44546a" stroke-width="1.4"/>' % (SX[2] + 57))
for sx, x, a_, b1, b2, who in CP:
    arrow(sx, 264 if sx == SX[2] + 121 else 256, x + 137, 284); rect(x, 286, 274, 72, '#fff'); rect(x, 286, 274, 22, '#eef2f8'); text(x + 12, 302, a_, 11.5, NAVY, 'start', True); text(x + 137, 324, b1, 10.5); text(x + 137, 340, b2, 10.5)
    f, c = ('#f3e9f5', PUR) if 'LLM' in who else ('#eef2f8', '#44546a'); chip(x + 204, 289, 64, 16, who.split(',')[-1].strip() if x != 600 else 'LLM 포함', f, 9, c, c)
band(378, 196); ex(28, 392, '세 질문에 시스템이 실제로 낸 답을 세 가지로 채점한 예 (2026-11-13 실행 기록, 판정은 사람이 읽고 내린 것)')
X = [28, 300, 440, 620, 874]
for j, t in enumerate(['질문과 시스템의 답 (요약)', 'A③ 해석', 'A② 근거', 'A① 답']): rect(X[j], 416, X[j + 1] - X[j], 18, '#eef2f8', '#9aa3b2', 0, 1); text((X[j] + X[j + 1]) / 2, 429, t, 10, NAVY, bold=True)
EXR = [(['충주댐 제한수위 근거 규정이 뭐야?', '→ "138.0 EL.m이다 [CRI:CR-02]"'], ('맞음', 1), ('출처 4개 모두 근거 묶음에 있음', 1), ('정답 (138.0 EL.m)', 1)),
       (['광동댐 홍수기 제한수위 알려줘', '→ "자료가 없음 [CRI:CR-02]"'], ('맞음', 1), ('붙인 출처는 충주댐의 기준', 0), ('정답 (자료에 없음, 거절)', 1)),
       (['충주댐 2020년이랑 2011년 홍수 운영 비교', '→ "2020년 기록이 없어 비교 불가"'], ('두 해를 모두 읽음', 1), ('2011년 근거만 조회됨', 0), ('오답 (2020년 기록은 있음)', 0))]
for k, (q, *cs) in enumerate(EXR):
    y = 434 + k * 40; rect(X[0], y, X[1] - X[0], 40, '#fff', '#9aa3b2', 0, 1); lines(36, y + 16, q, 10, step=15)
    for j, (t, ok) in enumerate(cs): rect(X[j + 1], y, X[j + 2] - X[j + 1], 40, '#cfe6cb' if ok else '#f6d5d5', '#9aa3b2', 0, 1); text((X[j + 1] + X[j + 2]) / 2, y + 24, t, 10, GRN if ok else RED, bold=True)
text(451, 566, '둘째 질문은 답은 맞으나 근거 표시가 틀렸다. 답의 정확성만 채점하면 드러나지 않는다.', 10.5, NAVY, bold=True)
band(586, 96); badge(3, 610, '평가지표')
for k, (a_, b_, c_) in enumerate([('A① 정확도', '정답인 질문 수 ÷ 전체 질문 수', '문헌: Kong, Zhai, Han'), ('A② 근거 충실도', '뒷받침된 주장 수 ÷ 전체 주장 수', '문헌: HERMES'), ('A③ 해석의 F1', '정밀도와 재현율의 조화평균', '문헌: GRADES, Han'), ('채점의 점검 κ', 'LLM의 채점과 사람의 채점의 일치도', '문헌: Zhai')]):
    x = 28 + k * 213; rect(x, 628, 207, 46, '#f4faf2', GRN, 8, 1.4); text(x + 103, 644, a_, 11.5, GRN, bold=True); text(x + 103, 658, b_, 9.5); text(x + 103, 670, c_, 8.5, '#555')
flush('p1', W, H)

# ============================================================ u6. 환류 (v14의 t6, 채점 카드의 그림 번호만 바꿈)
def cut(src, a, b): i = src.index(a); return src[i:src.index(b, i)]
exec(cut(_s14, "# ============================================================ t6.", "# ============================================================ 수식").replace("card(800, 174, 74, 58, '#eef2f8', '채점', '그림 5')", "card(800, 174, 74, 58, '#eef2f8', '채점', '그림 7')").replace("flush('t6', W, H)", "flush('u6', W, H)"))

# ============================================================ 수식
def frac(a_, b_): return '<span class="fr"><span>%s</span><span>%s</span></span>' % (a_, b_)
EQ = {'e6': '근거 충실도 = ' + frac('근거로 뒷받침된 주장의 수', '답에 들어 있는 주장의 수'),
      'e7': '정밀도 = ' + frac('맞게 뽑은 항목 수', '시스템이 뽑은 항목 수') + ' ,&nbsp;&nbsp; 재현율 = ' + frac('맞게 뽑은 항목 수', '정답의 항목 수') + ' ,&nbsp;&nbsp; F1 = ' + frac('2 × 정밀도 × 재현율', '정밀도 + 재현율')}
for k, v in EQ.items(): DIVS.append("<div><span id='%s' class='eq'>%s</span></div>" % (k, v))
open(os.path.join(OUT, 'sysval_v17.html'), 'w', encoding='utf-8').write(
    "<!doctype html><html><head><meta charset='utf-8'><style>body{margin:0;background:#fff}div{margin-bottom:30px}svg text{font-family:'WenQuanYi Zen Hei','Noto Sans CJK KR',sans-serif}.eq{display:inline-block;padding:8px 14px;font-size:17px;color:#222;font-family:'WenQuanYi Zen Hei','Noto Sans CJK KR',sans-serif;white-space:nowrap}.fr{display:inline-flex;flex-direction:column;vertical-align:middle;text-align:center;margin:0 4px}.fr span:first-child{border-bottom:1.5px solid #222;padding:0 8px 4px}.fr span:last-child{padding:4px 8px 0}</style></head><body>%s</body></html>" % ''.join(DIVS))
