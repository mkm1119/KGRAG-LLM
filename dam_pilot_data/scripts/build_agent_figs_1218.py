#!/usr/bin/env python3
"""랩미팅 자료(2026.12.18) 그림. SVG를 HTML 한 장에 그리고 shot_figs.js로 PNG로 찍는다.
수치는 qa/records/20261218_eval180/README.md(평가 세트 180개를 한 번씩 돌린 결과, 다시 읽어 고친 판정)에서 가져왔다.
사용: python3 build_agent_figs_1218.py <출력 폴더>  →  <폴더>/agent_1218.html
     node shot_figs.js <폴더>/agent_1218.html <폴더> "" g1 g2 g3 g4 g5 g6 g7 g8
"""
import os, sys
OUT = sys.argv[1]
NAVY, INK, GRY, RED, GRN, ORG, PUR = '#1F4E79', '#222', '#666', '#b3261e', '#2e7d32', '#b07a12', '#6a3d8a'
F_BASE, F_NEW, F_KG, F_LLM, F_CODE = '#eef2f8', '#e6f2e4', '#fdf5e2', '#f3e9f5', '#f4f5f7'
o = []; DIVS = []
esc = lambda s: str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def rect(x, y, w, h, fill='#fff', stroke='#9aa3b2', rx=8, sw=1.3, dash=None):
    o.append('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s" stroke="%s" stroke-width="%s"%s/>' % (x, y, w, h, rx, fill, stroke, sw, ' stroke-dasharray="%s"' % dash if dash else ''))


def text(x, y, s, sz=12, col=INK, anchor='middle', bold=False):
    o.append('<text x="%s" y="%s" font-size="%s" fill="%s" text-anchor="%s"%s>%s</text>' % (x, y, sz, col, anchor, ' font-weight="700"' if bold else '', esc(s)))


def lines(x, y, ss, sz=11, col=INK, anchor='start', lh=None, bold=False):
    for k, s in enumerate(ss):
        text(x, y + k * (lh or sz + 5), s, sz, col, anchor, bold)


def arrow(x1, y1, x2, y2, col='#44546a', sw=1.6, dash=None):
    o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s" marker-end="url(#ah%s)"%s/>' % (x1, y1, x2, y2, col, sw, col[1:], ' stroke-dasharray="%s"' % dash if dash else ''))


def box(x, y, w, h, title, sub=(), fill=F_BASE, stroke='#9aa3b2', tcol=NAVY, tsz=12.5, ssz=10.5, sw=1.3):
    rect(x, y, w, h, fill, stroke, 8, sw)
    ty = y + (h / 2 + 4 if not sub else 20)
    text(x + w / 2, ty, title, tsz, tcol, bold=True)
    for k, s in enumerate(sub):
        text(x + w / 2, y + 38 + k * (ssz + 4.5), s, ssz, INK)


def chip(x, y, w, h, s, fill, col=INK, sz=10.5, bold=False, stroke=None):
    rect(x, y, w, h, fill, stroke or fill, h / 2, 1); text(x + w / 2, y + h / 2 + sz * 0.36, s, sz, col, bold=bold)


def flush(fid, w, h):
    cols = [NAVY, '#44546a', RED, GRN, '#9aa3b2', PUR, ORG]
    defs = ''.join('<marker id="ah%s" markerWidth="9" markerHeight="8" refX="8" refY="4" orient="auto"><path d="M0,0 L9,4 L0,8 z" fill="%s"/></marker>' % (c[1:], c) for c in cols)
    DIVS.append('<div id="%s" style="width:%spx;background:#fff"><svg xmlns="http://www.w3.org/2000/svg" width="%s" height="%s" viewBox="0 0 %s %s" font-family="\'Noto Sans CJK KR\',\'NanumGothic\',sans-serif"><defs>%s</defs>%s</svg></div>' % (fid, w, w, h, w, h, defs, ''.join(o)))
    del o[:]


W = 900
# ================================================================== g1. 이번 주에 한 일의 흐름
steps = [('① 평가 세트', ['질문 180개와 정답', '9개 파트 × 20개']), ('② 기존 구조 검증', ['160개 중 96개 정답', '(실시간 20개 제외)']), ('③ 한계 도출', ['틀린 64개를', '원인별로 분류']),
         ('④ 개선 방향과 방법', ['도구 호출', '행위 KG, 자료원 연결']), ('⑤ 개선한 구조', ['기존 구조 + 행위', '호출 단계']), ('⑥ 다시 검증·비교', ['160개 중 140개 정답', '맞던 것은 모두 유지'])]
bw, gap = 132, 18; x0 = (W - (6 * bw + 5 * gap)) / 2
for k, (t, sub) in enumerate(steps):
    x = x0 + k * (bw + gap); box(x, 16, bw, 82, t, sub, F_NEW if k >= 3 else F_BASE, tsz=12)
    if k < 5:
        arrow(x + bw + 2, 57, x + bw + gap - 2, 57)
o.append('<path d="M %s 100 C %s 140, %s 140, %s 100" fill="none" stroke="%s" stroke-width="1.4" stroke-dasharray="5 4" marker-end="url(#ah%s)"/>' % (x0 + 5 * (bw + gap) + bw / 2, x0 + 5 * (bw + gap) + bw / 2, x0 + 2 * (bw + gap) + bw / 2, x0 + 2 * (bw + gap) + bw / 2, '#9aa3b2', '9aa3b2'))
text(W / 2 + 75, 145, '남은 오답을 다시 원인별로 나누어 고친다(다음 주)', 10.5, GRY)
flush('g1', W, 158)

# ================================================================== g2. 평가 세트를 만든 방법
text(20, 22, '원자료', 12, NAVY, 'start', True)
for k, (t, s) in enumerate([('측정자료', '4개 댐, 시간 자료 6개 변수'), ('방류 승인 기록', '4개 댐 80건'), ('규정·법령 원문', '연계운영규정 등 12건')]):
    box(20, 32 + k * 58, 200, 48, t, [s], F_CODE, tsz=11.5, ssz=10)
arrow(222, 80, 262, 62); arrow(222, 114, 262, 146)
box(264, 32, 250, 58, '질문 작성 (LLM)', ['답하는 모델과 다른 LLM이 작성', '댐과 날짜는 난수로 뽑음'], F_LLM, PUR, PUR, 11.5, 10)
box(264, 118, 250, 58, '정답 계산 (코드)', ['시스템을 쓰지 않고 원자료에서 계산', '규정 문항은 조항 원문을 인용'], F_CODE, tsz=11.5, ssz=10)
arrow(516, 61, 556, 92); arrow(516, 147, 556, 116)
box(558, 60, 150, 88, '자체 점검', ['다른 코드로 다시 계산', '141항목 불일치 0건', '답이 갈리는 문항 정리'], '#fff', GRN, GRN, 11.5, 10)
arrow(710, 104, 742, 104)
box(744, 60, 136, 88, '평가 세트', ['질문 180개', '정답, 구한 방법', '판정 방법'], F_KG, ORG, ORG, 12, 10.5)
text(20, 222, '9개 파트 (파트마다 20개)', 12, NAVY, 'start', True)
parts = ['현재 상태', '특정 시각의 값', '기간 집계', '변화와 차이', '세기와 찾기', '방류 승인', '규정과 운영기준', '자료의 결합', '자료에 없는 것']
x = 20
for p in parts:
    w = 18 + len(p) * 10.2; chip(x, 232, w, 24, p, F_BASE, NAVY, 10.5, True); x += w + 5
flush('g2', W, 268)

# ================================================================== g3. 기존 구조와 한계가 생기는 자리
st = [('1. 의도·값 추출', 'LLM', ['의도 목록(CQ1~CQ6)과', '댐, 기간을 JSON으로']), ('2. 입력 확인', '코드', ['의도, 댐, 기간이', '허용 범위인지 확인']), ('3. KG 검색·저장소 조회', '코드', ['의도마다 정해 둔', '경로로만 조회']),
      ('4. 근거 묶음', '코드', ['조회한 값을 출처 번호와', '함께 글로 묶음']), ('5. 답변', 'LLM', ['근거 묶음만 보고', '답을 씀'])]
bw, gap = 160, 14; x0 = (W - (5 * bw + 4 * gap)) / 2
for k, (t, who, sub) in enumerate(st):
    x = x0 + k * (bw + gap); box(x, 14, bw, 84, t, sub, F_LLM if who == 'LLM' else F_CODE, PUR if who == 'LLM' else '#9aa3b2', PUR if who == 'LLM' else NAVY, 11.5, 10.2)
    chip(x + bw - 44, 76, 38, 16, who, '#fff', PUR if who == 'LLM' else '#44546a', 9.5, True, PUR if who == 'LLM' else '#9aa3b2')
    if k < 4:
        arrow(x + bw + 1, 56, x + bw + gap - 1, 56)
lim = [(0, ['질문을 잘못 읽음', '기간을 하루로 읽음 5문항,', '강우 질문을 거절 4문항']), (2, ['정해 둔 경로에 없는 조회', '떨어진 두 시각, 승인 시각의 상태,', '규정 조문, 지금의 값']), (3, ['긴 기간은 원값을 다 싣지 못함', '(입력 한도) 처음·마지막·최대·', '최소 행만 실음']), (4, ['LLM이 직접 계산', '수십 개 값을 더하다 틀림'])]
for k, ss in lim:
    x = x0 + k * (bw + gap); arrow(x + bw / 2, 118, x + bw / 2, 100, RED)
    rect(x - 4, 120, bw + 8, 62, '#fdecea', RED, 8, 1.2); text(x + bw / 2, 137, ss[0], 10.8, RED, bold=True)
    for j, s in enumerate(ss[1:]):
        text(x + bw / 2, 153 + j * 14, s, 9.8, INK)
text(x0, 204, '붉은 상자: 평가에서 드러난 한계가 생기는 자리', 10.5, GRY, 'start')
flush('g3', W, 214)

# ================================================================== g4. 한계의 예 (실제 기록)
X = [16, 300, 640, 884]; rows = [
    ('2012년 8월 한 달 동안 충주댐에 비가', '총 얼마나 왔어?', ['모든 시간대의 강우량을 합산해야 하지만', '제공된 근거는 이를 포함하지 않습니다.', '→ "자료에 없음"'], ['합계 325.1868 mm', '(시간값 744개의 합)'], '긴 기간의 계산'),
    ('충주댐 2012년 8월 24일 승인된 방류의', '시작 시각에 수위와 유입량은?', ['방류의 시작 시각은 15:00이다. 그러나 해당', '시각의 수위와 유입량에 대한 자료는 근거에', '포함되어 있지 않다.'], ['수위 134.17 EL.m', '유입량 1107.905 CMS'], '승인 시각의 상태'),
    ('연계운영 실적 평가는 누가 얼마나', '자주 해야 해?', ['정해진 의도 목록(CQ1~CQ6)에 해당하지', '않습니다. 답변은 제공되지 않습니다.'], ['홍수통제소장이 연 1회', '(연계운영규정 제13조)'], '규정 조문')]
for j, t in enumerate(['질문', '기존 구조의 답', '정답']):
    rect(X[j], 10, X[j + 1] - X[j], 24, F_BASE, '#9aa3b2', 0, 1); text((X[j] + X[j + 1]) / 2, 27, t, 11.5, NAVY, bold=True)
y = 34
for q1, q2, a, g, tag in rows:
    for j in range(3):
        rect(X[j], y, X[j + 1] - X[j], 66, '#fff' if j != 1 else '#fdecea', '#9aa3b2', 0, 1)
    chip(X[0] + 8, y + 7, 18 + len(tag) * 10.5, 18, tag, '#fdecea', RED, 9.8, True)
    lines(X[0] + 10, y + 42, [q1, q2], 10.8, INK, 'start', 15)
    lines(X[1] + 10, y + 20, a, 10.3, INK, 'start', 15)
    lines(X[2] + 10, y + 26, g, 10.8, GRN, 'start', 16, True)
    y += 66
flush('g4', W, y + 8)

# ================================================================== g5. 한계에서 개선 방향으로
L = [('긴 기간의 계산을 못 함', 0), ('LLM이 직접 계산하면 틀림', 0), ('떨어진 두 시각을 읽지 못함', 1), ('승인 시각의 상태를 잇지 못함', 1), ('규정 조문에 답하지 못함', 2), ('지금의 값을 주지 못함', 2), ('기간을 잘못 읽음(질문 해석)', 3)]
Rr = [('계산을 LLM 밖에서 한다', ['묶어서 집계, 조건에 맞는 날 세기,', '차이·비율을 코드가 계산'], 'Kong 외, Gao 외'), ('LLM이 필요한 조회를 고른다(도구 호출)', ['근거 묶음을 본 LLM이 도구를 부르고', '코드가 실행해 결과를 근거에 더함'], 'Yao 외'),
      ('자료원을 도구로 붙인다', ['규정 조문 검색, 실시간 조회를', '기존 과정을 바꾸지 않고 연결'], 'Vickneswaran 외'), ('이번 범위 밖', ['과정 1의 문제. 한계로 남김'], '')]
text(16, 20, '평가에서 드러난 한계', 12, NAVY, 'start', True); text(470, 20, '개선 방향', 12, NAVY, 'start', True); text(884, 20, '근거 문헌', 11, GRY, 'end')
ry = {}
for k, (t, sub, ref) in enumerate(Rr):
    y = 30 + k * 62; ry[k] = y + 26; g = k == 3
    rect(470, y, 414, 52, '#f4f5f7' if g else F_NEW, '#9aa3b2' if g else GRN, 8, 1.3, '5 4' if g else None)
    text(482, y + 19, t, 11.8, GRY if g else GRN, 'start', True); lines(482, y + 35, [' '.join(sub)], 10.2, INK, 'start')
    text(874, y + 19, ref, 10, GRY, 'end')
for k, (t, r) in enumerate(L):
    y = 30 + k * 35; g = r == 3
    rect(16, y, 300, 28, '#f4f5f7' if g else '#fdecea', '#9aa3b2' if g else RED, 8, 1.2); text(28, y + 18.5, t, 11, GRY if g else INK, 'start')
    arrow(318, y + 14, 466, ry[r], '#9aa3b2' if g else '#44546a', 1.3, '5 4' if g else None)
rect(470, 282, 414, 34, F_KG, ORG, 8, 1.4); text(482, 303, '행위 KG: 부를 수 있는 도구와 그 제약을 KG에 정의하고, 호출을 실행 전에 대조', 10.8, ORG, 'start', True)
text(874, 328, 'Ding 외, Davletiyarov 외', 10, GRY, 'end')
o.append('<path d="M 462 56 L 452 56 L 452 299 L 468 299" fill="none" stroke="%s" stroke-width="1.3" marker-end="url(#ah%s)"/>' % (ORG, ORG[1:]))
o.append('<line x1="452" y1="118" x2="466" y2="118" stroke="%s" stroke-width="1.3"/><line x1="452" y1="180" x2="466" y2="180" stroke="%s" stroke-width="1.3"/>' % (ORG, ORG))
flush('g5', W, 336)

# ================================================================== g6. 행위 KG
text(16, 20, '기존 KG (개체와 관계는 바꾸지 않음)', 12, NAVY, 'start', True); text(530, 20, '더한 행위 층', 12, ORG, 'start', True)
rect(10, 28, 440, 268, '#fafbfc', '#c9d1dc', 10, 1.2); rect(520, 28, 370, 268, '#fffaf0', ORG, 10, 1.2)
rect(30, 128, 90, 36, F_BASE, '#9aa3b2', 8, 1.3); text(75, 151, '댐 (4)', 11.5, NAVY, bold=True)
rect(30, 232, 120, 32, F_BASE, '#9aa3b2', 8, 1.3); text(90, 253, '운영기준 (3)', 11.3, NAVY, bold=True)
colB = [('측정 변수 (24)', 44, 50, '+ 단위, 제공 기간, 허용 계산'), ('방류 승인 (80)', 112, 50, '+ 방류 시작 시각, 접수방류량'), ('운영행위 (68)', 180, 32, ''), ('근거 출처', 236, 50, '+ 규정·법령 출처 11건')]
cy = {}
for t, y, h, plus in colB:
    rect(240, y, 192, h, F_BASE, '#9aa3b2', 8, 1.3); text(336, y + (20 if plus and h > 40 else 21), t, 11.3, NAVY, bold=True); cy[t] = y + h / 2
    if plus:
        if h > 40:
            text(336, y + 38, plus, 9.5, ORG)
        else:
            text(336 + 58, y + 21, plus, 9.3, ORG)
for t in ('측정 변수 (24)', '방류 승인 (80)', '운영행위 (68)'):
    arrow(121, 146, 238, cy[t], '#9aa3b2', 1.2)
arrow(75, 166, 85, 230, '#9aa3b2', 1.2); arrow(152, 250, 238, 260, '#9aa3b2', 1.2); arrow(300, 163, 300, 178, '#9aa3b2', 1.2); arrow(300, 213, 300, 234, '#9aa3b2', 1.2)
text(300, 229, '', 9)
acts = [('A1 저장 측정값 읽기', '조회'), ('A2 실시간 측정값 읽기', '조회'), ('A3 기간 집계', '계산'), ('A4 묶음 세기와 찾기', '계산'), ('A5 값의 계산', '계산'), ('A6 규정 조문 검색', '조회')]
ay = {}
for k, (t, typ) in enumerate(acts):
    y = 40 + k * 42; ay[k] = y + 15
    rect(538, y, 236, 30, '#fff', ORG, 8, 1.3); text(550, y + 19.5, t, 11.3, INK, 'start', True); chip(724, y + 6, 42, 18, typ, F_KG, ORG, 9.5, True)
for k in (0, 1, 2, 3):
    arrow(536, ay[k] - 3, 434, 58 + k * 7, ORG, 1.2)
text(485, 44, '읽는 변수', 9.8, ORG)
arrow(536, ay[0] + 8, 434, 137, PUR, 1.2, '4 3'); arrow(536, ay[2] + 8, 434, 196, PUR, 1.2, '4 3'); text(486, 222, '시각을 받는', 9.8, PUR); text(486, 235, '개체', 9.8, PUR)
arrow(536, ay[5], 434, 262, GRN, 1.2); text(486, 288, '찾는 문서', 9.8, GRN)
o.append('<path d="M 776 %s C 806 %s, 806 %s, 778 %s" fill="none" stroke="#44546a" stroke-width="1.2" marker-end="url(#ah44546a)"/>' % (ay[4], ay[4], ay[2] + 4, ay[2] + 4)); lines(812, ay[3] - 2, ['앞선 행위의', '출력을', '입력으로'], 9.5, '#44546a', 'start', 13)
lines(790, 50, ['행위마다', '적은 것', '· 출력', '· 필수 입력', '· 선행조건', '· 실행 도구'], 9.6, GRY, 'start', 13)
flush('g6', W, 306)

# ================================================================== g7. 개선한 구조와 한 질문의 처리
st = [('1~3. 의도 추출,', '입력 확인, 조회', '기존 구조와 같음', F_CODE, '#9aa3b2', NAVY), ('4. 근거 묶음', '', '기존 구조와 같음', F_CODE, '#9aa3b2', NAVY), ('4-1. 행위 호출', '(LLM이 고름)', '더한 단계', F_NEW, GRN, GRN), ('5. 답변', '', '같은 지시문', F_LLM, PUR, PUR)]
xs = [16, 196, 376, 736]; ws = [164, 164, 344, 148]
for k, (t1, t2, s, f, sc, tc) in enumerate(st):
    rect(xs[k], 14, ws[k], 96 if k == 2 else 62, f, sc, 8, 1.6 if k == 2 else 1.3); text(xs[k] + ws[k] / 2, 34, t1, 11.8, tc, bold=True)
    if t2:
        text(xs[k] + ws[k] / 2, 50, t2, 11.8 if k == 0 else 10.5, tc, bold=k == 0)
    if k != 2:
        text(xs[k] + ws[k] / 2, 68, s, 9.8, GRY)
    if k < 3:
        arrow(xs[k] + ws[k] + 1, 45, xs[k + 1] - 1, 45)
rect(388, 60, 150, 42, '#fff', GRN, 6, 1.1); lines(463, 76, ['LLM: 행위와 입력을', 'JSON으로 요청'], 9.8, INK, 'middle', 14)
rect(558, 60, 150, 42, F_KG, ORG, 6, 1.3); lines(633, 76, ['코드: 행위 KG와 대조', '→ 통과하면 실행'], 9.8, INK, 'middle', 14)
arrow(540, 74, 556, 74, GRN, 1.3); arrow(556, 90, 540, 90, ORG, 1.3)
text(548, 122, '결과(또는 거부 이유)를 돌려주고 반복. 행위를 부르지 않으면 근거 묶음은 기존 구조와 같다', 9.8, GRY)
rect(16, 136, 868, 158, '#fbfcfe', '#c9d1dc', 10, 1.2); chip(26, 146, 34, 18, '예', '#f5a623', '#fff', 10, True, '#b07a12')
text(68, 160, '질문: 충주댐 2012년 8월 24일 승인된 방류의 시작 시각에 수위와 유입량은 얼마였어?  (실제 실행 기록)', 10.8, INK, 'start', True)
ex = [('근거 묶음 (기존 구조와 같음)', ['[APR:1368] 승인일 2012-08-24', '방류시작 2012-08-24 15:00', '접수방류량 2000㎥/s'], F_CODE, '#9aa3b2'),
      ('LLM의 행위 호출', ['A1 저장 측정값 읽기', 'var: 수위, 유입량', 'at_entity: APR:1368'], '#fff', GRN),
      ('KG 대조 후 실행', ['APR:1368은 충주댐의 승인 → 통과', '방류 시작 시각 15:00의 값을 읽음', '수위 134.17, 유입량 1107.905'], F_KG, ORG),
      ('답변', ['수위 134.17 EL.m', '유입량 1107.905 CMS', '[MEA:1003110:2012082415]'], F_LLM, PUR)]
for k, (t, ss, f, sc) in enumerate(ex):
    x = 28 + k * 214; rect(x, 172, 202, 82, f, sc, 8, 1.3); text(x + 101, 190, t, 10.8, NAVY, bold=True); lines(x + 101, 208, ss, 9.9, INK, 'middle', 14.5)
    if k < 3:
        arrow(x + 203, 213, x + 213, 213)
text(28, 278, '기존 구조의 답: "해당 시각의 수위와 유입량에 대한 자료는 근거에 포함되어 있지 않다" (오답)', 10.3, RED, 'start')
flush('g7', W, 304)

# ================================================================== g8. 결과 비교
P = [('특정 시각의 값', 20, 20), ('기간 집계', 11, 19), ('변화와 차이', 10, 19), ('세기와 찾기', 10, 15), ('방류 승인', 14, 14), ('자료의 결합', 7, 18), ('자료에 없는 것', 19, 19), ('규정과 운영기준', 5, 16)]
x0, y0, hh, bw = 60, 206, 160, 30
text(16, 22, '파트별 정답 수 (파트마다 20문항, 한 번씩 실행)', 12, NAVY, 'start', True)
chip(560, 10, 14, 14, '', '#9fb3cc'); text(580, 22, '기존 구조', 10.5, INK, 'start'); chip(650, 10, 14, 14, '', GRN); text(670, 22, '개선한 구조', 10.5, INK, 'start')
for v in (0, 5, 10, 15, 20):
    y = y0 - v / 20 * hh; o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#e3e7ee" stroke-width="1"/>' % (x0 - 6, y, 870, y)); text(x0 - 12, y + 4, v, 10, GRY, 'end')
for k, (t, a, b) in enumerate(P):
    cx = x0 + 50 + k * 100
    if k == 7:
        rect(cx - 46, 34, 92, y0 - 34 + 40, '#fffaf0', ORG, 6, 1, '4 3')
    for j, (v, c) in enumerate(((a, '#9fb3cc'), (b, GRN))):
        x = cx - bw - 2 + j * (bw + 4); h = v / 20 * hh; rect(x, y0 - h, bw, h, c, c, 2, 0); text(x + bw / 2, y0 - h - 5, v, 11, INK, bold=True)
    text(cx, y0 + 17, t, 10.3, INK)
text(x0 + 50 + 7 * 100, y0 + 32, '(조문을 더함)', 9.5, ORG)
text(x0 + 50 + 3 * 100, y0 + 32, '← 두 구조가 같은 자료를 읽는 7개 파트: 91 → 124 (140문항) →', 9.8, GRY)
flush('g8', W, 250)

open(os.path.join(OUT, 'agent_1218.html'), 'w', encoding='utf-8').write('<html><body style="margin:0;background:#ddd">' + '<br>'.join(DIVS) + '</body></html>')
print('figs', len(DIVS))
